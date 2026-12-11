# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: HMAC-SHA256 signature generation
- `make_token()`: Token assembly
- `check_token()`: Token validation with form, signature, and expiry checks
- `record_decision()`: Atomic database UPDATE for first-click-wins

**No other files will be modified.** The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain unchanged.

## Implementation Order

### Step 1: Implement `sign()`
Create HMAC-SHA256 signature using Python's `hmac` and `hashlib` modules:
- Encode payload string to UTF-8 bytes
- Create HMAC using SHA256 and the key
- Return hexdigest (64 lowercase hex characters)

**Why first:** This is the foundation - both `make_token()` and `check_token()` depend on it.

### Step 2: Implement `make_token()`
Assemble the token from its four parts:
- Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign()` to create signature
- Return `f"{payload}.{signature}"`

**Why second:** Depends on `sign()`, needed for creating test tokens.

### Step 3: Implement `check_token()`
Validate token in three phases:
1. **Form validation:** Split on dots, check exactly 4 parts, validate each part's format using regex
2. **Signature verification:** Reconstruct payload from first 3 parts, sign it, compare with provided signature using `hmac.compare_digest()`
3. **Expiry check:** Compare `now` against `expires_at`

Return appropriate tuple based on outcome.

**Why third:** Depends on `sign()`, validates tokens created by `make_token()`.

### Step 4: Implement `record_decision()`
Execute atomic database UPDATE:
- SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check cursor.rowcount to determine if update succeeded
- Return True if rowcount is 1, False if 0

**Why last:** Independent of token functions, straightforward database operation.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module5.py -v`
   - Verify each function individually
   - Expected: 9 tests pass

2. **Regression tests:** `uv run pytest`
   - Ensure no breaking changes to earlier modules
   - Expected: All tests pass

3. **Integration test:** `uv run approvals.py list`
   - Verify links are generated correctly
   - Expected: Shows waiting claim with Approve/Reject links

4. **Decision recording:** `uv run approvals.py decide "<link>"`
   - Test first click records, second click rejected
   - Expected: "Decision recorded: approved" then "Decision already recorded"

5. **Code quality:** `uv run check.py`
   - Linting and style checks
   - Expected: All checks PASS

## What We Will NOT Do

- ❌ Modify `approvals.py`, `approval_pages.py`, or any given files
- ❌ Change `tests/test_module5.py` (locked test file)
- ❌ Add logging or debugging code that prints the secret key
- ❌ Implement transaction management in `record_decision()` (caller owns it)
- ❌ Add extra validation beyond what the docstrings specify
- ❌ Create any web routes or UI components (already exist in given files)
- ❌ Modify database schema or add new tables
- ❌ Change the token format or add additional fields

## Scope Boundaries

This module focuses solely on the cryptographic and database primitives. The web layer (`approval_pages.py`), key management (`approvals.py`), and integration with the claims system are already implemented and working. Our four functions plug into this existing infrastructure.
