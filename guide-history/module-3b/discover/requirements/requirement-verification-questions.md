# Requirements Verification Questions - Module 3b

## Question 1: Staff ID detection pattern
When detecting staff IDs in messages, should the guard:
- **A. Only look for exact patterns E\d\d\d (e.g., E012, E013) in both uppercase and lowercase** ✓ (Recommended - matches the test examples and task description)
- B. Check against the actual list of employees from the CSV file
- C. Look for any pattern that might be an employee ID (e.g., E\d+)
- D. Other (please describe)

**Reason:** Option A is simpler and faster. The pattern E\d\d\d (3 digits) matches all employee IDs in the system and covers the test cases ("E012", "e012", "E013").

[Answer]:A

## Question 2: Conversation flow in the agent
When the model's reply is received (no tool calls), should the agent:
- **A. End immediately and return the reply** ✓ (Recommended - simplest, matches the task description)
- B. Check if MAX_AI_CALLS is reached first, then end
- C. Run one more validation step before ending
- D. Other (please describe)

**Reason:** The task says to end after the answer OR after 4 AI calls. When we have an answer (text reply, no tool calls), we should return it immediately.

[Answer]:A

## Question 3: State structure for LangGraph
The StateGraph state should track:
- **A. conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)** ✓ (Recommended - covers all requirements)
- B. Only conversation and reply, calculate other fields at the end
- C. Add a separate "stopped_at_limit" flag
- D. Other (please describe)

**Reason:** We need to track everything required in the return dict: reply, steps, ai_calls, tokens (input/output/total), and tool_results. The conversation list holds Gemini's Content objects to pass between steps.

[Answer]:A

## Question 4: Handling tool call failures
When call_tool() raises an error, should the agent:
- **A. Catch the exception, store it in the result, let the model see the error and try to respond** ✓ (Recommended - follows model_tools.py's tool_step pattern)
- B. Stop the agent immediately and return an error message
- C. Skip the failed tool and continue
- D. Other (please describe)

**Reason:** The model_tools.py already has logic in tool_step() to handle exceptions. The model can see tool errors and respond appropriately (e.g., "The tool failed, please contact Finance").

[Answer]:A

## Question 5: Edge routing logic
The routing edge should send work back to the model when:
- **A. The model asked for tools AND ai_calls < MAX_AI_CALLS** ✓ (Recommended - enforces the 4-call limit)
- B. The model asked for tools (no call count check in the edge)
- C. Check both conditions but also verify tools are available
- D. Other (please describe)

**Reason:** The task requires stopping after 4 AI calls. The edge must check both: are there tool calls to execute, and are we still under the limit.

[Answer]:A

## Question 6: Staff ID case sensitivity
When comparing staff IDs, should the guard:
- **A. Convert both the message and asker_id to uppercase before comparing** ✓ (Recommended - handles "e012" and "E012")
- B. Keep original case and require exact match
- C. Use case-insensitive regex with a flag
- D. Other (please describe)

**Reason:** The tests show "e012" (lowercase) should be caught. Converting to uppercase for comparison handles all case variations simply.

[Answer]:A

## What tone for the refusal?
"Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID."

## What happens at 4 AI calls?
"Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

## What does the agent's state keep?
"The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order."

## What if a tool fails?
"Tell the model. The given tool_reply() and tool_step() already handle a failed tool."

## When does the edge go back to the model? 
"The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model." Why: Kiro has recommended checking the limit after the tool step. Then a tool still runs at the 4th call and its result is thrown away. LangGraph also ignores any state that an edge changes, so a reply set inside an edge comes back empty.

## What about a message with several staff IDs in it?
"Refuse it if any staff ID in the message is not the asker's own."

## Should the agent remember earlier messages?
"No, not in this module. Memory is in the full build only."

---

## Assumptions

1. **LangGraph version 1.2.16 is correct** - The task says to check PyPI if unsure, but 1.2.16 is a valid langgraph version and matches the pyproject.toml.

2. **Only detect IDs in the pattern E\d\d\d** - The employee CSV shows all IDs follow this pattern (E012, E013, etc.), and the test cases use this format.

3. **The agent runs in one async function** - Since handler.py calls it through run_with_mcp(), the entire agent.answer() runs in one async context with the MCP session.

4. **Tokens sum across all AI calls** - The return dict should have input_tokens, output_tokens, total_tokens summed from all call_model() results.

5. **Steps append in order** - Each AI call adds an ai_step, each tool call adds a tool_step, in the order they execute.

6. **Empty reply if stopped at limit** - If the agent hits 4 AI calls before getting a text reply, return reply="" as mentioned in the task docstring.
