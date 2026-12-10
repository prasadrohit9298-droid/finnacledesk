# Requirements: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review by applying three finance rules in plain Python code. The function must be pure (no AI calls, no files, no database, no clock) so it's easy to test and impossible to manipulate with adversarial receipt text.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from the rules dict. A claim at or under the limit passes; one rupee over fails. If the grade is empty or not in the meal_limit dict, the check fails because the limit is unknown.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Apply FIN-003 deadline (30 days)
Calculate the age of the expense by subtracting the expense_date from today using `(today - expense_date).days`. If the result is at most `max_age_days` (30), the check passes. At 31 days or more, it fails. If the expense_date is in the future, the age calculation is negative and the check fails.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 duplicate detection
Build a set of (normalized_vendor, expense_date) pairs from earlier_claims once at the start. Normalize vendors by stripping leading/trailing spaces, collapsing multiple spaces to single spaces, and converting to uppercase. If the current claim's (normalized_vendor, expense_date) is in the set, the check fails (duplicate).

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decide the outcome
Evaluate all three checks and return the decision:
- If FIN-008 fails (duplicate), refuse with decided_by "FIN-008"
- Else if FIN-003 fails (deadline), refuse with decided_by "FIN-003"
- Else if any check fails (e.g., over limit or unknown grade), return manager_review with decided_by ""
- Else if all three pass, return approved with decided_by "AUTO-001"

The rule is: duplicates and late claims are always refused; anything not clearly fine goes to a manager, never to automatic approval.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Return structured checks
Return a dict with keys: decision, decided_by, checks. The checks list contains three dicts in order (FIN-001, FIN-003, FIN-008), each with:
- `rule_id`: the rule identifier (string)
- `name`: a short description of the rule (string)
- `checked`: what was compared, in plain words, with amounts formatted as ₹1,200 with commas (string)
- `passed`: whether the check passed (boolean)

**Test:** `test_each_check_says_what_was_compared`

## Guardrails (what the code enforces)

### G1: No external dependencies
`decide_claim()` does not call AI models, read files, query databases, or call `datetime.now()`. Every input arrives as an argument. This makes the function deterministic, easy to test, and immune to prompt injection attacks on receipts.

**How enforced:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports beyond `datetime.date` for date arithmetic. The tests run without any API keys or database setup.

### G2: Conservative approval
Automatic approval requires all three checks to pass. Any uncertainty (unknown grade, over limit, future date) goes to manager_review, never to approved. Only refusals for duplicates (FIN-008) or late claims (FIN-003) skip the manager.

**How enforced:** The decision logic checks that all three `passed` values are True before returning "approved". If even one is False and it's not a duplicate or deadline refusal, the decision is "manager_review".

### G3: Duplicate detection is efficient
Building the set of (vendor, date) pairs from earlier_claims happens once, before the loop. Each duplicate check is then a single O(1) set lookup, not an O(n) scan of the list.

**How enforced:** Create a set comprehension or loop that builds the set at the top of the function. The duplicate check for the current claim is `if (normalized_vendor, expense_date) in duplicate_set`.

### G4: Dates are compared as dates
Parse expense_date strings from YYYY-MM-DD format into `datetime.date` objects using `date.fromisoformat()`. Compare dates with subtraction to get a `timedelta`, never compare date strings lexicographically.

**How enforced:** Call `date.fromisoformat(claim["expense_date"])` and `date.fromisoformat(ec["expense_date"])` for each earlier claim. The age check uses `(today - expense_date).days <= max_age_days`.

## How each requirement will be tested

- **FR1 (meal limit):** Unit tests with amounts at, under, and over the limit for each grade. Test with grade="" and grade not in the dict.
- **FR2 (deadline):** Unit tests with expenses at 29, 30, and 31 days old. The function does not handle future dates specially; a negative age fails the check.
- **FR3 (duplicates):** Unit tests with exact vendor match, case differences, extra spaces, and same vendor on different dates.
- **FR4 (decision):** Unit tests for approved, refused (FIN-003), refused (FIN-008), and manager_review outcomes.
- **FR5 (checks):** Unit test asserts that the checks list has three items in order, each with rule_id, name, checked (non-empty string), and passed (boolean).
- **Guardrails:** Code review confirms no AI, file, or database calls. Manual inspection confirms the duplicate set is built once. Test coverage shows all paths (approved, refused, manager_review) work without external dependencies.

After unit tests pass, integration tests via `ask.py` with RC-14.png confirm the full flow from receipt photo to approval decision.
