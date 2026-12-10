# Requirements Verification Questions - Module 3a

## Question 1: Claim data structure
What should each claim returned by the tool contain?

**A)** Every column in data/expense_claims.csv (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)  
**B)** Only essential fields (claim_id, expense_date, amount, status)  
**C)** All fields except internal ones like decided_by  
**D)** Other (please describe)

**Recommended: A** - The tests check for all fields, and the AI model needs complete information.

[Answer]:A


## Question 2: Date format
How should dates be written in the returned claims?

**A)** YYYY-MM-DD, as in the file (e.g., "2026-12-07")  
**B)** ISO 8601 with time (e.g., "2026-12-07T00:00:00Z")  
**C)** Human-readable format (e.g., "December 7, 2026")  
**D)** Other (please describe)

**Recommended: A** - Consistency with the source data and the test expectations.

[Answer]:A


## Question 3: Sorting order
"Newest first" by which date?

**A)** The expense date, so "my last claim" is the first one  
**B)** The submitted_on date, showing when the claim was filed  
**C)** Either date, as long as newest comes first  
**D)** Other (please describe)

**Recommended: A** - Employees think of their claims by when they spent the money, not when they filed the form.

[Answer]:A


## Question 4: Empty values
What about an empty "decided_by" field for a pending claim?

**A)** Keep it as an empty value (empty string in the JSON)  
**B)** Set it to null in the JSON  
**C)** Omit the field entirely for pending claims  
**D)** Other (please describe)

**Recommended: A** - The tests check that every field is present, and the CSV has empty values.

[Answer]:A


## Question 5: Missing asker error
What should the error message say when there is no asker_id in the request metadata?

**A)** "No asker_id in request metadata"  
**B)** "Authentication required: unable to determine who is asking"  
**C)** "Missing employee context"  
**D)** Other (please describe)

**Recommended: A** - The regression test looks for the word "asker" in the error message.

[Answer]:A


## Question 6: Data loading
Read the file on every call, or keep it in memory?

**A)** Read it on every call  
**B)** Load once when the server starts and cache in memory  
**C)** Load once and reload only when the file changes  
**D)** Other (please describe)

**Recommended: A** - The file is small (6 claims), and reading it every time ensures the answer is always current.

[Answer]:A


---

## Assumptions

Based on the module prompt and the existing code, I'm making these assumptions:

1. **No inputs:** The tool takes zero inputs. It reads who is asking from `ctx.request_context.meta.asker_id`, never from the AI model's arguments. This prevents any prompt from making the model request someone else's claims.

2. **Unknown employee:** If the asker_id is not in the employees file or has no claims, the tool returns an empty list (not an error).

3. **Amount format:** Amounts are returned as whole numbers without currency symbols (e.g., 4200, not "₹4200").

4. **Tool description:** The docstring describes what the tool returns for the AI model, each field's meaning and format, and explicitly states it takes no input.

5. **Error handling:** Only one error case: missing asker_id. All other cases (unknown employee, no claims) return an empty list.

6. **Logging:** All log messages use `logger.info()` or similar, which goes to stderr. No `print()` calls that would break the MCP protocol.

Please review these questions and assumptions. Answer each question, and let me know if any assumption is incorrect.
