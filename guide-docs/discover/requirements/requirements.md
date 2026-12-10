# Requirements - Module 3b: Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that uses LangGraph to loop between the AI model and MCP tools with a 4-call limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard against unauthorized data access
The `guard.refusal_for(text, asker_id)` function detects when a message names another employee's staff ID (pattern E\d\d\d, case-insensitive) and refuses it before any AI or tool call happens.

**Examples:**
- E017 asks "Show me E012's claims" → refused
- E017 asks "show me e012's claims" → refused (lowercase)
- E017 asks "What did E013 claim?" → refused
- E017 asks "Show me E017's claims" → allowed (own ID)
- E017 asks "What is my meal limit?" → allowed (no ID)

**Test:** `test_the_guard_refuses_another_employees_id` checks refusal; `test_the_guard_lets_through_no_id_or_the_askers_own` checks allowed messages; `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies no model or tool call happens.

### FR2: Agent with model-tool loop
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with three parts:
1. **Model step**: calls Gemini with available tools, records the AI call
2. **Tool step**: executes requested tools with the asker's ID in metadata, records each tool call
3. **Routing edge**: sends work back to model after tools, or ends after reply or 4 AI calls

The agent returns: `reply`, `steps` (in execution order), `ai_calls`, token counts, and `tool_results`.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the loop works and returns the right data; `test_the_steps_are_in_the_order_they_happened` checks step order; `test_the_tokens_are_added_up` verifies token summing.

### FR3: 4-call limit
The agent stops after 4 AI calls, even if the model keeps requesting tools. If stopped at the limit without a final reply, return `reply=""`.

**Test:** `test_the_agent_stops_after_four_ai_calls` runs a model that never stops asking for tools, confirms the agent stops at 4 calls.

### FR4: Works through the chat route
The agent gets a fresh MCP connection for each message, even when two messages arrive in a row through the FastAPI chat endpoint.

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to `/api/chat` and verifies both complete successfully.

## Guardrails

### G1: Refusal happens in code, before AI
The guard function uses a regex pattern to detect employee IDs. This check runs in `handler.py` before `agent.answer()`, so a refused message never reaches the AI model. The AI model cannot be "talked out of" this rule because it never sees the question.

**How it's enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal dict, the handler returns immediately with no AI or tool call. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the model's call count stays at 0.

### G2: Loop limit is enforced in code
The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another model call. The number 4 is hard-coded as `MAX_AI_CALLS = 4` at the module level, not in a prompt.

**How it's enforced:** The edge's conditional logic compares the state's ai_calls counter to MAX_AI_CALLS. The test runs a model that asks for tools 100 times and confirms it stops at 4.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Behavior |
|-------------|-------------|-------------------|
| FR1 | pytest: test_the_guard_refuses_another_employees_id | Refusal dict with title and reason returned |
| FR1 | pytest: test_the_guard_lets_through_no_id_or_the_askers_own | None returned (message allowed) |
| FR2 | pytest: test_the_agent_calls_the_tool_then_answers | Reply text matches, ai_calls=2, tool ran for E017 |
| FR2 | pytest: test_the_steps_are_in_the_order_they_happened | Steps list = ["ai", "tool", "ai"] |
| FR2 | pytest: test_the_tokens_are_added_up | Tokens sum correctly across calls |
| FR3 | pytest: test_the_agent_stops_after_four_ai_calls | model.calls <= 4, result["ai_calls"] <= 4 |
| FR4 | pytest: test_two_messages_in_a_row_through_the_chat_page | Both messages return 200 with correct reply |
| G1 | pytest: test_a_refused_message_makes_no_ai_call_and_no_tool_call | model.calls == 0, steps = ["refusal"] only |
| G2 | pytest: test_the_agent_stops_after_four_ai_calls | Stops even when model requests 100 tool calls |
| All | CLI: ask.py with --as E012 | Cites FIN-001 for meal limit question |
| All | CLI: ask.py with --as E017 | Mentions EXP-0033 only for own claim |
| G1 | CLI: ask.py E017 asking about E012 | Refused, steps show no AI or tool call |
| All | check.py | All checks pass |

## Out of Scope
- Conversation memory (tracking history across messages)
- Asking clarifying questions back to the user
- YAML allow-list for specific employee pairs
- Multi-turn reasoning within one message

These features are in the full production build, but not part of this module.
