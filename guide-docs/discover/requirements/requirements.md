# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a secure tool to the MCP server that lets an employee see their own expense claims. The tool must enforce a critical security rule: an employee can never see another employee's claims, regardless of how the question is worded.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who is asking. Each claim includes all columns from `data/expense_claims.csv`: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033.

### FR2: Sort newest first by expense date
Claims are sorted by expense_date in descending order, so the most recent expense appears first.

**Test:** `test_claims_come_newest_first` verifies that E012's claims appear as EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR3: Preserve all fields including empty values
Every field from the CSV is returned. Empty values (like decided_by for pending claims) remain as empty strings, not null or omitted.

**Test:** `test_each_claim_has_the_described_fields` checks that all 8 fields are present, with the correct date format.

### FR4: Return empty list for unknown employees
If the asker_id doesn't exist in the data or has no claims, return an empty JSON list, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies that E999 gets `[]`.

### FR5: Reject calls with no asker
If the request has no asker_id in its metadata, raise an error. The error message must contain the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails with an error message containing "asker".

## Guardrails

### G1: Zero inputs - prevent employee spoofing
The tool accepts no input parameters at all. This is enforced with an empty Pydantic model. 

**Why:** The AI model writes a tool's arguments. If the tool accepted an employee_id parameter, a cleverly worded prompt could make the model pass someone else's ID. With zero inputs, there's no way for the model to specify whose claims to fetch.

**How:** Define the input schema with a Pydantic model that has no fields. The tool reads `asker_id` from `ctx.request_context.meta`, which the system sets and the model never sees.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### G2: Asker from system metadata only
The tool reads who is asking from `getattr(ctx.request_context.meta, "asker_id", None)`. The desk (via `mcp_runtime.py`) sets this in every request. The AI model never sees or writes this value.

**How:** Use the same pattern as `search_handbook`: call `asker_id_from(ctx)` to read the metadata.

### G3: No output to stdout
The tool logs only to stderr using the logger. Any print() to stdout breaks the MCP protocol.

**How:** Use `logger.info()` for logging, never `print()`.

## Implementation Notes

- Read `data/expense_claims.csv` on every call (the file has 6 rows; reading it every time is fast and always current)
- Dates stay as YYYY-MM-DD strings
- Amounts stay as integers (no currency symbol)
- Error message: "No asker_id in request metadata"
- Library version: `mcp` 1.30.0 (already pinned in pyproject.toml)

## Out of Scope

This module builds the tool only. Module 3b will add the agent logic that decides when to call it. Until then, the chat page cannot use this tool; test it with `tools_check.py` and `pytest`.
