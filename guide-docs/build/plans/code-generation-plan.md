# Code Generation Plan - Module 3b

## Step 1: Implement guard.py refusal_for()
- [x] Import `re` for regex pattern matching
- [x] Define regex pattern `r'\bE\d{3}\b'` with case-insensitive flag
- [x] Find all employee IDs in the text using `re.findall()`
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through found IDs: if any (uppercased) doesn't match asker's ID, return refusal dict
- [x] Return None if no other employee IDs found

**Expected:** ~12 lines of code

## Step 2: Define State structure in agent.py
- [x] Import TypedDict from typing
- [x] Import Content and Part from google.genai.types
- [x] Import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step from model_tools
- [x] Import StateGraph, END from langgraph.graph
- [x] Define AgentState TypedDict with fields: conversation (list[Content]), steps (list[dict]), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list[dict]), reply (str)

**Expected:** ~15 lines including imports

## Step 3: Implement model_step() function
- [x] Accept state: AgentState parameter
- [x] Get MCP session from closure or state (session is in answer() scope)
- [x] Call list_tools(session) to get available tools
- [x] Call call_model(state["conversation"], tools) - this is awaited
- [x] Increment state["ai_calls"] by 1
- [x] Add ai_step(state["ai_calls"], result) to state["steps"]
- [x] Add result["usage_metadata"] tokens to state's token counters
- [x] Append result["content"] to state["conversation"]
- [x] Store result["text"] in state["reply"] if present
- [x] Store result["tool_calls"] in state for routing (or in a temporary field)
- [x] Return updated state

**Expected:** ~15 lines

## Step 4: Implement execute_tools() function
- [x] Accept state: AgentState parameter
- [x] Get the tool_calls from the last model reply (from state or last conversation Content)
- [x] Initialize calls_and_results list
- [x] For each tool call:
  - [x] Measure start time
  - [x] Try to call_tool(session, call.name, call.args, asker_id), catch exceptions
  - [x] Measure end time (seconds)
  - [x] Append (call, result_or_exception) to calls_and_results
  - [x] Add tool_step(call.name, result_or_exception, seconds) to state["steps"] (using the helper from model_tools)
  - [x] Add {"name": call.name, "data": result_or_exception} to state["tool_results"]
- [x] Create tool_reply(calls_and_results) Content
- [x] Append tool_reply Content to state["conversation"]
- [x] Return updated state

**Expected:** ~20 lines

## Step 5: Implement should_continue() routing function
- [x] Accept state: AgentState parameter
- [x] Get the last Content from state["conversation"]
- [x] Check if any parts have function_call (tool requests)
- [x] If tool_calls exist AND state["ai_calls"] < MAX_AI_CALLS: return "tools"
- [x] Else: return END

**Expected:** ~8 lines

## Step 6: Build and invoke the StateGraph
- [x] Create StateGraph with AgentState
- [x] Add "model" node with model_step
- [x] Add "tools" node with execute_tools
- [x] Set "model" as entry point
- [x] Add conditional edge from "model": if should_continue returns "tools" go to "tools", else END
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph
- [x] Create initial state with user message Content, empty lists, zero counters
- [x] Invoke the compiled graph with initial state
- [x] Extract final_state from result
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

**Expected:** ~20 lines

## Step 7: Handle async context
- [x] Since answer() is async and model_step/execute_tools need session and asker_id from closure, define them as nested async functions inside answer()
- [x] Ensure all await statements are present for call_model, call_tool, list_tools
- [x] Verify session and asker_id are accessible in nested functions

**Expected:** Refactoring of steps 3-6 structure

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all 7 tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Check output cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Check output mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal with no AI/tool calls in steps
- [x] Run `uv run check.py`
- [x] Verify all checks pass

## Step 9: Fix any issues
- [x] No issues found - all tests pass on first run

## Notes

**LangGraph structure:** The StateGraph approach in langgraph 1.2.16:
- Nodes (steps) receive state dict and return updated state dict
- Edges are functions that return the next node name or END
- State updates from nodes are merged automatically
- Edges must NOT modify state (LangGraph ignores those changes)

**Async handling:** Since answer() is async and called through run_with_mcp, all model/tool calls are awaited. The nested functions inside answer() will be async.

**Tool call extraction:** The last model Content's parts list contains FunctionCall objects when tools are requested. We check `part.function_call` for each part.

**Session scope:** The MCP session is passed to answer(), so model_step and execute_tools need access to it. We'll define them as nested functions inside answer() to close over session and asker_id.

**Naming:** The LangGraph node function is called `execute_tools()` to avoid confusion with the helper `tool_step()` from model_tools.py that formats step descriptions.
