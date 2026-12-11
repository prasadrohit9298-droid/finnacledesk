# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, `import re`
- [x] Verify `sqlite3` is already imported

**Why:** These are the only standard library modules needed for cryptography (hmac, hashlib), validation (re), and database operations (sqlite3).

### Step 2: Implement `sign()` function
- [x] Remove the `NotImplementedError` from `sign()`
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest: `.hexdigest()`

**Why this works:** HMAC-SHA256 is a keyed hash function. The `hmac.new()` function takes the key, the message bytes, and the hash algorithm. The hexdigest() method returns the signature as 64 lowercase hex characters.

### Step 3: Implement `make_token()` function
- [x] Remove the `NotImplementedError` from `make_token()`
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

**Why this works:** The token format is fixed: three parts (claim_id, decision, expiry) joined by dots, then a dot and the signature. The signature covers only the first three parts.

### Step 4: Implement `check_token()` - Form validation
- [x] Remove the `NotImplementedError` from `check_token()`
- [x] Handle empty/None tokens: if not token or not token.strip(), return `("invalid", "", "")`
- [x] Split token on dots: `parts = token.strip().split(".")`
- [x] Check exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id format: use regex `^EXP-\d+$` - if no match, return invalid
- [x] Validate decision: if not in `{"approve", "reject"}`, return invalid
- [x] Validate expiry format: check it's 1-12 digits using regex `^\d{1,12}$` - if no match, return invalid
- [x] Validate signature format: check it's 64 hex chars using regex `^[0-9a-f]{64}$` - if no match, return invalid

**Why this order:** Check the cheapest validations first (string checks, regex matches) before doing expensive cryptographic operations. This fails fast on obviously malformed input.

### Step 5: Implement `check_token()` - Signature verification
- [x] Reconstruct the payload from first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using constant-time comparison: `if not hmac.compare_digest(provided_sig, expected_sig):`
- [x] If signatures don't match, return `("invalid", "", "")`

**Why hmac.compare_digest:** The `==` operator stops comparing at the first different character, so its timing reveals how many characters matched. An attacker could measure response times to guess the signature byte by byte. `hmac.compare_digest()` always takes the same time regardless of where the difference is.

### Step 6: Implement `check_token()` - Expiry check
- [x] Convert expiry string to int: `expires_at = int(expiry_str)` (we already validated it's digits)
- [x] Check if expired: `if now >= expires_at:`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

**Why now >= expires_at:** The token is not valid at the exact moment it expires. If now equals the expiry timestamp, it's expired.

### Step 7: Implement `record_decision()` function
- [x] Remove the `NotImplementedError` from `record_decision()`
- [x] Write the SQL UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Execute with parameters: `cursor = conn.execute(sql, (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the row count: `return cursor.rowcount == 1`

**Why this works:** The WHERE clause checks both claim_id AND status = 'manager_review'. SQLite guarantees that only one UPDATE can find a matching row, even if two transactions run simultaneously. If rowcount is 1, this was the first click and the update succeeded. If rowcount is 0, someone already decided (status is no longer 'manager_review') and nothing changed.

**Why no commit:** The docstring and rules explicitly state that `record_decision()` doesn't commit. The caller (`approvals.py`) manages the transaction boundaries. We just execute the UPDATE and report whether it changed a row.

### Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all 9 tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify all code quality checks pass

### Step 9: Integration testing
- [x] Check if a claim is waiting: `uv run approvals.py list`
- [x] If no claim is waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Verify the list shows Approve and Reject links
- [x] Copy the Approve link and run: `uv run approvals.py decide "<link>"`
- [x] Verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Verification Checklist

Before marking complete:
- [ ] All 9 tests in `test_module5.py` pass
- [ ] All earlier module tests still pass
- [ ] `uv run check.py` passes
- [ ] Integration test shows first click records, second click rejected
- [ ] Only `links.py` was modified (verify with `git status`)
- [ ] No `print()` or logging statements added
- [ ] `hmac.compare_digest()` used for signature comparison, never `==`
- [ ] `record_decision()` has no `commit()` or `rollback()` calls
- [ ] The WHERE clause in `record_decision()` includes `status = 'manager_review'`
