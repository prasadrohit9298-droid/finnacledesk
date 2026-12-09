# Requirements Verification Questions - Module 1

## Question 1: Error Handling After Retries
When all 3 retry attempts fail, what message should `GeminiAPIError` contain?

**Options:**
- A) The full error details from the last Gemini attempt
- B) A short, generic message like "Gemini unavailable after 3 attempts"
- C) The cumulative errors from all 3 attempts
- D) Other (please describe)

**Recommended:** B - A short message is easier to handle and log. The handler already converts this to a user-friendly message.

[Answer]:B "Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them."

---

## Question 2: Response Text Handling
What should the function return if Gemini's response has no text (empty or missing)?

**Options:**
- A) Return an empty string "" for the reply field
- B) Raise a GeminiAPIError
- C) Retry the call
- D) Other (please describe)

**Recommended:** A - An empty string is a valid response and matches the docstring. The handler can deal with it gracefully.

[Answer]:A

---

## Question 3: Timing Measurement
Should the `duration` field include only the successful call time, or the total time including all retries?

**Options:**
- A) Only the final successful call
- B) Total time including all retries and waits
- C) Average time across all attempts
- D) Other (please describe)

**Recommended:** B - Total time reflects the real cost to the user waiting for a response. This is what matters for service desk performance.

[Answer]:B

---

## Question 4: Retry Configuration
The tenacity decorator should use `wait_exponential(multiplier=1, min=1, max=4)`. Is this correct for the wait times?

**Options:**
- A) Yes, this gives waits of approximately 1s, 2s, 4s
- B) No, adjust to different values
- C) Use fixed wait instead of exponential
- D) Other (please describe)

**Recommended:** A - Exponential backoff with these parameters gives reasonable waits for a service desk (not too fast to spam, not too slow to frustrate users).

[Answer]:A


## What if usage_metadata is missing from the response? 
"Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names."

## Should each retry be logged? 
"No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings."

## What does the error say after the last attempt? 
"A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings."

## Which names do the token counts use? 
"Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata."


---

## Assumptions

1. **Tenacity retry scope**: The `@retry` decorator will wrap the entire Gemini client creation and call, so timing includes everything.

2. **Token count reliability**: Gemini's `usage_metadata` always has `prompt_token_count`, `candidates_token_count`, and `total_token_count` when a response succeeds.

3. **Error types**: Any exception during the Gemini call (network, API rate limit, server error) should trigger a retry, not just specific exceptions.

4. **LangSmith tracing**: The existing `@traceable` decorator remains unchanged and will automatically capture the dict we return because it has `usage_metadata` in it.

5. **System instruction format**: The `system_instruction` parameter comes as a plain string and is passed directly to `GenerateContentConfig`.
