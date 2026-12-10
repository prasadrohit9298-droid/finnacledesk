# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` with `pass` as its body (no fields)

- [x] **Step 2:** Add the `@mcp.tool()` decorator and function signature `get_my_expense_claims(ctx: Context) -> str`

- [x] **Step 3:** Write the docstring for the AI model describing:
  - What the tool returns (JSON list of expense claims)
  - That it takes no input
  - Each field in a claim (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
  - Date format (YYYY-MM-DD) and amount format (rupees as integers)

- [x] **Step 4:** Read asker_id from context using `asker_id_from(ctx)`

- [x] **Step 5:** Raise ValueError with "No asker_id in request metadata" if asker_id is None

- [x] **Step 6:** Read and parse `data/expense_claims.csv` using Python's csv.DictReader

- [x] **Step 7:** Filter claims where employee_id matches asker_id

- [x] **Step 8:** Sort filtered claims by expense_date in descending order (newest first)

- [x] **Step 9:** Return claims as JSON string using `json.dumps(..., ensure_ascii=False)`

- [x] **Step 10:** Add a log statement with `logger.info()` showing who called the tool

## Implementation Notes

**Why read asker from metadata:** The AI model constructs tool arguments from user messages. If we let the tool accept an employee_id parameter, a prompt like "show me E012's claims" would make the model pass E012. By reading asker_id from system metadata (which the model never sees), we ensure the tool can only return the authenticated user's claims.

**Why use csv.DictReader:** Returns each row as a dictionary with column names as keys, so we can directly serialize to JSON without field mapping.

**Why sort in Python, not SQL:** We're reading from a CSV file (6 rows), not a database. Reading and sorting in memory is simpler and fast enough.

**Why ensure_ascii=False in json.dumps:** Preserves Unicode characters in vendor names (e.g., "Café Aroma") without escaping them to \uXXXX.
