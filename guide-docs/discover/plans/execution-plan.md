# Execution Plan: decide_claim()

## Files to change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of the three finance rules. This is the only application code change for Module 4.

**What changes:**
- Parse claim's expense_date from string to date object
- Build a set of (normalized_vendor, date) pairs from earlier_claims for duplicate detection
- Check FIN-001: compare claim amount against meal_limit for the grade
- Check FIN-003: calculate age as (today - expense_date).days and compare to max_age_days
- Check FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Build the checks list with three dicts (rule_id, name, checked, passed)
- Decide the outcome: "refused" for FIN-008 or FIN-003 failures, "manager_review" for other failures, "approved" if all pass
- Return the structured result dict

**What stays the same:**
- The function signature and docstring
- The imports (only `from datetime import date`)
- All other functions and code in the file

## Tests to run

### 1. Unit tests: `uv run pytest tests/test_module4.py`
The locked test file has 11 tests covering:
- All three rules passing → approved with AUTO-001
- Meal limit: at limit passes, one rupee over goes to manager
- Meal limit by grade: different limits for different grades
- Unknown grade goes to manager
- Deadline: 30 days passes, 31 days fails and is refused
- Duplicates: same vendor and date is refused, different date is not
- Duplicate wins over deadline when both fail
- Each check has a "checked" description

### 2. Full test suite: `uv run pytest`
Confirms that the new code doesn't break any earlier modules' tests.

### 3. Linter: `uv run check.py`
Runs ruff and mypy to confirm code style and type correctness.

### 4. Integration test: RC-14 via ask.py
```bash
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```
Expected: "Approved automatically (AUTO-001)"

This confirms the full flow: receipt reading → claim confirmation → decide_claim() → approval.

## What we will NOT do

- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or the locked test file `tests/test_module4.py` remain unchanged.

- **No extra test file:** The 11 tests in the locked file are sufficient. If we wanted to test edge cases like a negative amount or a malformed date string, we'd add them in a new file like `tests/test_module4_extra.py`, but the prompt doesn't ask for that.

- **No refactoring:** The existing code structure works. We're filling in one function, not redesigning the architecture.

- **No optimization beyond the set:** Duplicate detection uses a set for O(1) lookup, which is efficient enough. There's no need for caching, memoization, or other optimizations.

- **No configuration changes:** The rule card CSV and employees CSV are data files, not code. We read them through the given `claim_decision.py` interface, not directly.

## Order of work

1. Implement `decide_claim()` in `claim_rules.py`
2. Run `uv run pytest tests/test_module4.py` and fix any failures
3. Run `uv run pytest` to confirm no regressions
4. Run `uv run check.py` and fix any linting/type errors
5. Run the RC-14 integration test via ask.py
6. If all pass, the code is done

This is one unit of work: a single function implementation with clear test coverage.
