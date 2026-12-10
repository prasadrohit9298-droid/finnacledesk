# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` function
**Changes:**
- Add regex pattern to find staff IDs: `r'\bE\d{3}\b'` (case-insensitive)
- Extract all employee IDs from the message text
- Convert asker_id to uppercase for comparison
- If any found ID doesn't match the asker's ID, return refusal dict
- Otherwise return None

**Why first:** The guard is simpler and has no dependencies. Testing it confirms the refusal logic works before building the agent.

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` function with LangGraph
**Changes:**
- Define State TypedDict with: conversation (list), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)
- Create `model_step(state)`: call list_tools(), call_model(), increment ai_calls, append ai_step, update tokens, store model reply
- Create `tool_step(state)`: for each tool call, call call_tool(), append tool_step, store tool result, build tool_reply Content
- Create `should_continue(state)`: return "tools" if tool_calls exist and ai_calls < MAX_AI_CALLS, else END
- Build StateGraph: add model_step and tool_step nodes, add conditional edge from model_step, add edge from tool_step back to model_step
- Compile and invoke with initial state
- Extract final reply from last model Content
- Return dict with all required fields

**Why second:** The agent depends on understanding the full flow. It's the core deliverable and needs the guard working first to test the full handler flow.

## Tests to Write

No new tests needed - `tests/test_module3b.py` is locked and complete. If I want to add extra tests (e.g., edge cases), I'll create `tests/test_module3b_extra.py`.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all checks must pass
6. Manual: POST to `/api/chat` twice in a row - both should succeed

## What We Will Not Do

- **No conversation memory:** The agent processes each message independently; history is loaded but not yet sent to Gemini
- **No clarifying questions:** The agent doesn't ask the user for more information
- **No allow-list:** No YAML file to specify which employee pairs can see each other's data
- **No prompt engineering for guardrails:** The 4-call limit and refusal logic are enforced in code, not in the system prompt
- **No new MCP tools:** We use existing `search_handbook` and `get_my_expense_claims`
- **No changes to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay as-is

## Implementation Order

1. **guard.py** - regex pattern, ID extraction, comparison logic (15 lines)
2. **agent.py** - State definition, model_step, tool_step, routing edge, graph building (60-70 lines)
3. **Test run** - pytest first, then CLI checks, then check.py

## Dependencies

- LangGraph 1.2.16 (already pinned in pyproject.toml)
- google-genai types (Content, Part) for conversation structure
- model_tools helpers (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step)
- MCP session passed from handler through run_with_mcp

## Estimated Effort

- Guard implementation: 10 minutes
- Agent implementation: 30 minutes  
- Testing and fixes: 20 minutes
- **Total: ~1 hour**
