"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the LangGraph."""
    conversation: list[types.Content]  # Gemini's conversation history
    steps: list[dict]  # "What I did" entries in order
    ai_calls: int  # Number of AI calls made
    input_tokens: int  # Sum of input tokens
    output_tokens: int  # Sum of output tokens
    total_tokens: int  # Sum of total tokens
    tool_results: list[dict]  # Tool results: [{"name": ..., "data": ...}]
    reply: str  # Final text reply from the model


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model step as a nested async function to access session
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model with available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Update state
        state["ai_calls"] += 1
        state["steps"].append(ai_step(state["ai_calls"], result))
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append model's reply to conversation
        state["conversation"].append(result["content"])
        
        # Store text reply if present
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Define the tools execution step as a nested async function
    async def execute_tools(state: AgentState) -> AgentState:
        """Execute the tools the model requested."""
        # Get tool calls from the last message in conversation (the model's reply)
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, result))
                state["steps"].append(tool_step(call.name, result, seconds))
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as error:
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, error))
                state["steps"].append(tool_step(call.name, error, seconds))
                state["tool_results"].append({"name": call.name, "data": error})
        
        # Add tool results to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to continue to tools or end."""
        # Get the last content (model's reply)
        last_content = state["conversation"][-1]
        
        # Check if model requested tools
        has_tool_calls = any(part.function_call for part in last_content.parts if part.function_call)
        
        # Continue to tools if requested and under the limit
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        else:
            return END
    
    # Build the StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", execute_tools)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
