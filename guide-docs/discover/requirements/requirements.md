# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send questions to Gemini and get back reliable answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Send Question to Gemini
The function must call Gemini's API using the google-genai library with:
- A client created with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- The `generate_content()` method with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are all passed correctly.

### FR2: Return Answer Text
The function must return a dict with a `reply` field containing Gemini's answer text. If Gemini returns no text, use an empty string.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Return Real Token Counts
The function must read token counts from Gemini's `usage_metadata` and return them in the dict's `usage_metadata` field as:
- `input_tokens`: from `prompt_token_count`
- `output_tokens`: from `candidates_token_count`
- `total_tokens`: from `total_token_count`

Never estimate or calculate these - they must come from Gemini's response because LangSmith uses them to calculate costs.

**Test:** `test_it_returns_the_real_token_counts` checks all three counts match the response exactly.

### FR4: Report Call Duration
The function must measure and return the total time taken (including any retries and waits) in a `duration` field as a number (int or float).

**Test:** `test_it_reports_how_long_the_call_took` verifies duration is a non-negative number.

### FR5: Retry Failed Calls
If Gemini's call fails (any exception), retry it automatically. Allow at most 3 attempts total, with exponential backoff using tenacity: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This gives approximate waits of 1s, 2s, 4s between attempts.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds.

### FR6: Raise Error After All Retries Fail
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Gemini unavailable after 3 attempts". The handler will convert this to a user-friendly response.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: API Key Security
The API key is read only from the environment variable `GEMINI_API_KEY` (loaded from `.env` by the existing code). The function never prints, logs, or writes the key to any file.

**How enforced:** Use `os.getenv("GEMINI_API_KEY")` only. No print or log statements that could expose it. The finish checklist includes a key check on staged files.

### G2: Keep Given Code Unchanged
The `@traceable` decorator line above `call_gemini()` must stay exactly as written. Only the function body changes. No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked test file `tests/test_module1.py`.

**How enforced:** Code generation plan will list only `gemini_client.py` as changing. Code review against the checklist.

### G3: Use Exact Library Versions
Keep all library versions in `pyproject.toml` as they are. Don't update versions from memory.

**How enforced:** No changes to `pyproject.toml`. If in doubt about an API, check the library's documentation instead of assuming.

## Success Criteria

The module is complete when all three of these pass with real output:

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (the live test is skipped unless RUN_LIVE=1)

2. **Live test works:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply, and the usage section shows real token counts greater than zero

3. **Full system check passes:** `uv run check.py` prints PASS for every check line

## Summary
This module adds one production-ready function that talks to Gemini with retry logic, accurate token tracking, and proper error handling. All requirements are verified by the locked test suite, a live test with `ask.py`, and the full system check with `check.py`.
