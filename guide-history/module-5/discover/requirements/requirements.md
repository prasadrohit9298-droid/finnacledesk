# Requirements: Module 5 - Signed Links and First Click Wins

## Goal
Implement four security functions in `links.py` that create and validate cryptographically signed approval links, ensuring links cannot be forged and that only the first click (approve or reject) is recorded, even under race conditions.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
`sign(payload, key)` creates a signature of the payload string using the secret key.
- Input: payload (string), key (bytes)
- Output: 64 lowercase hexadecimal characters
- Uses HMAC-SHA256 with the payload encoded as UTF-8 bytes
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format and that different payloads or keys produce different signatures

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a complete token.
- Input: claim_id (e.g., "EXP-0035"), decision ("approve" or "reject"), expires_at (Unix timestamp as int), key (bytes)
- Output: `claim_id.decision.expires_at.signature` where signature covers the first three parts joined by dots
- **Test:** `test_a_good_link_works()` verifies the token structure and that it passes validation

### FR3: Validate tokens with tamper detection
`check_token(token, key, now)` validates a token's form, signature, and expiry.
- Input: token (string), key (bytes), now (Unix timestamp as int)
- Output: `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired"
- Validation order: Form → Signature → Expiry (fail fast on cheap checks first)
- Form checks: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is 64 hex chars
- Signature comparison uses `hmac.compare_digest()` for constant-time comparison (prevents timing attacks)
- Expiry check: token is expired if `now >= expires_at` (not valid at the exact expiry moment)
- Invalid tokens return `("invalid", "", "")`, expired tokens return `("expired", claim_id, decision)`
- If token is both malformed and expired, invalid wins (form and signature checked before expiry)
- **Test:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, `test_an_expired_link_is_refused()` cover all failure modes

### FR4: Record decisions with first-click-wins guarantee
`record_decision(conn, claim_id, new_status)` updates the claim status atomically.
- Input: conn (sqlite3.Connection), claim_id (string), new_status ("approved" or "rejected")
- Output: True if decision recorded (first click), False if already decided
- Uses one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`
- Sets `status` to new_status and `decided_by` to 'manager'
- Row count determines outcome: 1 means first click (return True), 0 means already decided (return False)
- Does NOT commit or rollback; caller (`approvals.py`) owns transaction
- **Test:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, `test_a_claim_that_is_not_waiting_is_never_changed()` verify atomic behavior

## Guardrails: What Must Never Happen

### G1: Timing attacks must not reveal signature information
Comparing signatures with `==` stops at the first different character, revealing how many characters matched through timing measurements. An attacker could use this to guess the signature byte by byte.
- **Code enforcement:** Use `hmac.compare_digest()` for all signature comparisons
- **Test:** Implicit in all token validation tests - no timing-based information leakage

### G2: Race conditions must not allow double decisions
If two clicks arrive at the same moment, both could read status as "manager_review" before either writes, allowing both to record a decision.
- **Code enforcement:** One guarded UPDATE with WHERE clause `status = 'manager_review'` - database guarantees only one UPDATE finds a matching row
- **Test:** `test_a_second_click_changes_nothing()` verifies the second click returns False and changes nothing

### G3: Forged or tampered links must be rejected
An attacker might try to change a Reject link to Approve, change the claim ID, or extend the expiry.
- **Code enforcement:** HMAC-SHA256 signature covers claim_id, decision, and expiry; any change breaks the signature
- **Test:** `test_a_changed_letter_is_refused()` tries changing each part and verifies all are rejected

### G4: Secret key must never be exposed
The secret key in `data/approval.key` must never appear in logs, error messages, or commits.
- **Code enforcement:** Never print, log, or return the key parameter; `data/approval.key` is in `.gitignore`
- **Test:** Manual verification at Finish stage using git grep on staged files

## How Requirements Are Tested

1. **Unit tests** in `tests/test_module5.py` (locked, do not modify):
   - Signature generation and format
   - Token assembly and parsing
   - Form validation, signature verification, expiry checking
   - First-click-wins behavior with multiple clicks
   - Claims in non-waiting states are never changed

2. **Integration test** via `uv run approvals.py`:
   - `list` command shows waiting claim with working Approve/Reject links
   - `decide` command records first decision and rejects second

3. **Code quality** via `uv run check.py`:
   - Linting and style checks pass
   - No obvious security issues

4. **Regression** via `uv run pytest`:
   - All earlier module tests still pass (no breaking changes)

## Success Criteria
Module 5 is complete when:
1. All tests in `test_module5.py` pass
2. All tests from earlier modules pass
3. `uv run approvals.py list` shows a waiting claim with links
4. `uv run approvals.py decide` records first decision and rejects second
5. `uv run check.py` passes
6. Only `links.py` was modified
7. No secret keys appear in staged files
