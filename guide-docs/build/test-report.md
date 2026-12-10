# Test Report - Module 3b

## Pytest Tests
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** `12 passed in 4.53s`

All 12 tests pass:
- test_the_guard_refuses_another_employees_id[Show me E012's claims] ✓
- test_the_guard_refuses_another_employees_id[show me e012's claims] ✓
- test_the_guard_refuses_another_employees_id[What did E013 claim?] ✓
- test_the_guard_lets_through_no_id_or_the_askers_own[What is the status of my last claim?] ✓
- test_the_guard_lets_through_no_id_or_the_askers_own[Show me E017's claims] ✓
- test_the_guard_lets_through_no_id_or_the_askers_own[show me e017's claims] ✓
- test_a_refused_message_makes_no_ai_call_and_no_tool_call ✓
- test_the_agent_calls_the_tool_then_answers ✓
- test_the_steps_are_in_the_order_they_happened ✓
- test_the_tokens_are_added_up ✓
- test_the_agent_stops_after_four_ai_calls ✓
- test_two_messages_in_a_row_through_the_chat_page ✓

## CLI Test 1: Meal Limit Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Success
- Reply cites **FIN-001** (FinWorks Finance Policy)
- Shows meal limits by grade (₹1,500 for Grade 1, ₹2,000 for Grade 2, ₹2,500 for Grade 3)
- 2 AI calls, search_handbook tool called
- Confidence: verified (score 0.71)

## CLI Test 2: Own Claim Status
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ Success
- Reply mentions **EXP-0033 only** (E017's last claim)
- Status: pending, ₹4,200, submitted 2026-12-08
- 2 AI calls, get_my_expense_claims tool called
- Returns only E017's data

## CLI Test 3: Refusal for Other Employee's Data
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ Success
- Refused with title "Access denied"
- Reason: "You can only view your own information..."
- Steps show **only refusal** - no AI call, no tool call
- Log confirms: "Refused before any AI call: Access denied"

## Validation Check
**Command:** `uv run check.py`

**Result:** `8/8 checks passed`

All checks pass:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

## Summary
All tests pass on first run. No issues found.

**Key implementation points verified:**
1. Guard uses regex `\bE\d{3}\b` (case-insensitive) to detect employee IDs
2. Guard refuses before any AI call when another employee's ID is detected
3. Agent uses LangGraph StateGraph with model_step, execute_tools, and routing
4. State changes only in nodes (model_step and execute_tools), not in edges
5. Routing edge checks ai_calls < MAX_AI_CALLS (4) before continuing
6. Steps are appended in order: AI calls and tool calls as they happen
7. Tokens are summed correctly across all AI calls
8. Fresh MCP connection per message (tested with two consecutive requests)
