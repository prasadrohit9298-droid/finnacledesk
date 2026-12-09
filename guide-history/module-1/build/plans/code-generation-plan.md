# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create inner function with retry decorator
- [x] Create a helper function `_make_gemini_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Add `@retry` decorator to this inner function with:
  - `stop=stop_after_attempt(3)` - 3 total attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - waits grow: ~1s, ~2s, ~4s

**Why:** The retry decorator needs to wrap just the API call logic, not the timing. When tenacity retries, it calls this inner function again. After 3 failures, tenacity raises `RetryError`.

### Step 2: Implement the inner function - create client and call API
- [x] Inside `_make_gemini_call`, create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why:** This matches the exact API structure from the requirements. We return the full response so the outer function can extract data and measure total time.

### Step 3: Extract data in inner function
- [x] Get the reply text: `reply = getattr(response, "text", "")` (fallback to empty string)
- [x] Read `response.usage_metadata`
- [x] Build and return a dict with:
  - `reply`: the text
  - `usage_metadata`: dict with `input_tokens` (from `prompt_token_count`), `output_tokens` (from `candidates_token_count`), `total_tokens` (from `total_token_count`)

**Why:** Extract just the data we need. The inner function returns a dict without duration - the outer function will add that.

### Step 4: Set up timing in outer function
- [x] At the start of `call_gemini()`, record: `start_time = time.time()`
- [x] This line comes BEFORE defining the inner function

**Why:** The timer starts before any attempt and runs continuously through all retries and waits. This captures the total user wait time.

### Step 5: Call inner function and handle success
- [x] Inside a try block, call: `result = _make_gemini_call(message_text, system_instruction)`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Add duration to result dict: `result["duration"] = duration`
- [x] Return the complete dict

**Why:** If the call succeeds (on any attempt 1-3), we get back the data dict, add the duration, and return it.

### Step 6: Catch RetryError and convert to GeminiAPIError
- [x] Add except block: `except RetryError as e:`
- [x] Import RetryError at top: `from tenacity import retry, stop_after_attempt, wait_exponential, RetryError`
- [x] In except block, raise: `raise GeminiAPIError("Gemini unavailable after 3 attempts") from e`

**Why:** When all 3 attempts fail, tenacity raises `RetryError`. We catch it and convert to our custom error type that the handler knows how to process.

### Step 7: Verify the structure
- [x] Check that the `@traceable` line above `call_gemini()` is unchanged
- [x] Check that `@retry` is on the inner function only, not on `call_gemini()`
- [x] Check that timing is in the outer function, so it doesn't reset on retries
- [x] Check no print or log statements expose the API key

**Why:** The two-layer structure ensures timing spans all retries and RetryError gets converted properly.

## Code Structure

```python
# At top - add RetryError to imports
from tenacity import retry, stop_after_attempt, wait_exponential, RetryError

@traceable(...)  # existing, don't change
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # existing docstring
    
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_gemini_call(msg_text, sys_instruction):
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=sys_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=msg_text,
            config=config
        )
        
        # Extract reply text
        reply = getattr(response, "text", "")
        
        # Extract token counts
        usage = response.usage_metadata
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": usage.prompt_token_count,
                "output_tokens": usage.candidates_token_count,
                "total_tokens": usage.total_token_count
            }
        }
    
    try:
        result = _make_gemini_call(message_text, system_instruction)
        duration = time.time() - start_time
        result["duration"] = duration
        return result
    except RetryError as e:
        raise GeminiAPIError("Gemini unavailable after 3 attempts") from e
```

## Why This Two-Layer Structure Works

1. **Timing spans all retries:** `start_time` is in the outer function, so it doesn't reset when tenacity retries the inner function
2. **RetryError conversion:** The outer try-except catches tenacity's `RetryError` and converts it to `GeminiAPIError`
3. **Clean separation:** Inner function does API call and data extraction, outer function handles timing and error conversion

## Verification After Each Step

After completing all steps:
1. Check syntax - no missing colons, brackets, or indentation errors
2. Verify the `@traceable` line wasn't modified
3. Verify no print or log statements expose the API key
4. Run the unit tests to verify retry behavior and timing
