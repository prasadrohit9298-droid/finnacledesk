# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function.

**What changes:**
- Add timing measurement (start time before call, end time after)
- Create Gemini client with API key from environment
- Call `client.models.generate_content()` with the model, message, and system instruction config
- Extract reply text from response (use empty string if missing)
- Extract token counts from `response.usage_metadata` 
- Return dict with `reply`, `usage_metadata`, and `duration` fields
- Wrap the call logic in tenacity retry decorator with 3 attempts and exponential backoff
- Catch all exceptions after retries fail and raise `GeminiAPIError`

**What stays unchanged:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature

## Files That Will NOT Change

The following files are given and work as-is:
- `handler.py` - already calls `call_gemini()` and handles the returned dict
- `main.py` - FastAPI server routes
- `ask.py` - CLI testing tool
- `check.py` - validation script
- `ui/` directory - chat page interface
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies and versions
- `.env` - API keys (read only, never modified)

## Tests to Write

No new test file needed. The locked test file `tests/test_module1.py` already has complete coverage:
- Sending question and system instruction correctly
- Returning answer text
- Returning real token counts (not estimated)
- Reporting call duration
- Retrying on failure
- Giving up after 3 attempts
- Live Gemini test (runs only with RUN_LIVE=1)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` (fake Gemini, no key needed)
2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` (real Gemini, needs key)
3. **Full system check:** `uv run check.py` (runs all checks including real Gemini call)

## What We Will NOT Do

- Not changing any given files (handler, main, ask, check, ui, locked tests)
- Not adding logging of the API key
- Not estimating or calculating token counts
- Not adding error handling in handler.py (it already handles GeminiAPIError)
- Not updating library versions in pyproject.toml
- Not creating new test files (existing tests are complete)

## Implementation Order

1. Read the existing `gemini_client.py` to understand structure
2. Write the `call_gemini()` function body in one complete implementation
3. Run unit tests to verify retry logic and return format
4. Run live CLI test to verify real Gemini integration
5. Run full system check to verify everything works together
