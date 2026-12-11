# Requirements Verification Questions - Module 5

## Question 1: Signature comparison timing safety
When `check_token()` compares a provided signature with the expected signature, should it use `hmac.compare_digest()` for constant-time comparison (to prevent timing attacks that could reveal how many characters matched)?

A. Yes, always use `hmac.compare_digest()` (recommended - prevents timing attacks)  
B. Use `==` operator (simpler but reveals timing information)  
C. Convert to bytes first, then use `hmac.compare_digest()`  
D. Other (please describe)

**Recommendation:** A - The rules explicitly require `hmac.compare_digest` to prevent timing-based attacks where an attacker measures how long comparison takes to guess the signature byte by byte.

[Answer]:A

---

## Question 2: Token validation order
When `check_token()` validates a token, what order should the checks happen in?

A. Form → Signature → Expiry (recommended - fail fast on obvious problems)  
B. Expiry → Form → Signature (check time first to avoid computation)  
C. Signature → Form → Expiry (verify authenticity before anything else)  
D. Other (please describe)

**Recommendation:** A - Check the token's structure first (cheapest), then verify the signature (expensive cryptographic operation), then check expiry. This fails fast on malformed input.

[Answer]:A

---

## Question 3: Empty or None token handling
If `check_token()` receives an empty string, None, or whitespace-only token, should it:

A. Return `("invalid", "", "")` immediately (recommended - treat as malformed)  
B. Try to parse it and let the form check catch it  
C. Raise an exception  
D. Other (please describe)

**Recommendation:** A - The docstring says "wrong form" returns invalid. An empty or None value is clearly wrong form, so return invalid immediately.

[Answer]:A

---

## Question 4: Race condition protection mechanism
The "first click wins" rule must handle two approve/reject clicks at exactly the same moment. The implementation uses:

A. One UPDATE with `WHERE status = 'manager_review'` checking rowcount (recommended - atomic at database level)  
B. Read the status, then UPDATE if still 'manager_review'  
C. Use a database lock (SELECT ... FOR UPDATE)  
D. Other (please describe)

**Recommendation:** A - The rules explicitly state "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`". The database guarantees only one UPDATE will find a matching row, even if two transactions run simultaneously.

[Answer]:A

---

## Question 5: What `record_decision()` updates
When `record_decision()` records a decision, which fields should it update in the claims table?

A. Set `status` to new_status and `decided_by` to 'manager' (recommended - matches the given code pattern)  
B. Set only `status` to new_status  
C. Set `status`, `decided_by`, and a timestamp field  
D. Other (please describe)

**Recommendation:** A - Looking at `approvals.py` line 272, it expects `decided_by` to be set. The docstring says "set status to new_status and decided_by to 'manager'".

[Answer]:A

---

## Is a link valid at the exact moment it expires?
No

## If a token is both badly formed and expired, which wins?
"Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==."

## Must the claim ID look like EXP- and digits?
Yes

## What happens to the transaction when the claim isn't waiting?
"record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't."

## What check_token() returns for an expired link?
"For an expired link, return the claim ID and the decision it read. For an invalid link, return '' for both."



The signature covers the first three parts joined by dots (claim ID, decision and expiry), so changing any of them breaks it.
Signatures are compared with hmac.compare_digest, never ==. Why: == stops at the first different character, so its timing can reveal how much of a forged signature was right.
At or after the expiry, the link is expired.
record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row; there is no separate read first. Why: reading the status and then writing leaves a gap in which a second click can also read "waiting".
approvals.py commits; record_decision() doesn't.
The secret key stays in data/approval.key, made by approvals.py and already in .gitignore; it is never printed, logged or committed.


## Assumptions

1. **Token format is fixed:** The token format `claim_id.decision.expires_at.signature` is exactly as documented, with claim IDs matching pattern `EXP-\d+`, decision being exactly "approve" or "reject", expiry being 1-12 digits, and signature being exactly 64 lowercase hex characters.

2. **UTF-8 encoding:** When signing a payload string, we encode it as UTF-8 bytes before passing to HMAC, as stated in the `sign()` docstring.

3. **No logging of secrets:** The key parameter should never be logged, printed, or included in error messages, per the rules.

4. **Transaction management:** `record_decision()` should not call `commit()` or `rollback()`; the caller (`approvals.py`) manages the transaction boundaries.

5. **Return value semantics:** `record_decision()` returns `True` if the decision was recorded (this was the first click) and `False` if nothing changed (already decided).
