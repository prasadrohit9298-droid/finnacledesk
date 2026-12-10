# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new tool function

**What will be added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- A tool function `get_my_expense_claims()` decorated with `@mcp.tool()`
- Logic to read asker_id from context metadata
- Logic to load and filter expense_claims.csv
- Logic to sort claims by expense_date descending
- Error handling for missing asker_id

**Location:** After the existing `search_handbook` tool, following the comment "# Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Run

### 1. Module 3a test suite
**Command:** `uv run pytest tests/test_module3a.py`

**What it verifies:**
- The tool exists in the MCP server
- E017 sees only their own claim (EXP-0033)
- E012 sees only their claims (EXP-0031, EXP-0027) in correct order
- Each claim has all required fields with correct format
- The tool accepts no input parameters
- Calls without asker_id are refused with error containing "asker"
- Unknown employees get empty list

### 2. Manual tool checks
**Commands:**
- `uv run tools_check.py --as E017` - should list only EXP-0033
- `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027

### 3. Full system check
**Command:** `uv run check.py`

**What it verifies:** All existing functionality still works (env settings, chat page, endpoints, Gemini API, LangSmith, handler, handbook index)

## What Will Not Be Done

1. **No agent logic** - Module 3b will add the logic that decides when to call this tool. For now, it can only be tested through `tools_check.py` and pytest.

2. **No changes to existing tools** - The `search_handbook` tool remains unchanged.

3. **No changes to the desk's handler** - The `handler.py` file stays as-is until Module 3b.

4. **No new test files** - We'll use the provided locked test file. Any extra tests would go in a separate file.

5. **No data file changes** - The CSV files in `data/` are given and remain unchanged.

## Work Estimate

This is one small unit of work:
- One function to add (~30 lines of code)
- One Pydantic model (3 lines)
- Uses existing patterns from `search_handbook`
- All tests already written

Estimated time: One implementation pass, then verification.
