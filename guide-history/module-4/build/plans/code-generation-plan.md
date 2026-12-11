# Code Generation Plan: decide_claim()

## Steps

- [x] **Step 1:** Parse the claim's expense_date from string to date object using `date.fromisoformat(claim["expense_date"])`. This converts "2026-12-07" to a date we can do arithmetic on.

- [x] **Step 2:** Build the duplicate detection set. Loop through `earlier_claims`, normalize each vendor (strip, collapse spaces, uppercase), parse its expense_date, and add `(normalized_vendor, expense_date)` tuples to a set. This happens once before checking.

- [x] **Step 3:** Normalize the current claim's vendor the same way: `" ".join(claim["vendor"].split()).upper()`. This strips leading/trailing spaces and collapses multiple spaces into one.

- [x] **Step 4:** Check FIN-001 meal limit. Look up the grade in `rules["meal_limit"]`. If the grade isn't found or is empty, the check fails. Otherwise, compare `claim["amount"] <= limit`. Build the check dict with rule_id="FIN-001", a descriptive name, the checked string showing the amount vs limit formatted as ₹1,200, and the passed boolean.

- [x] **Step 5:** Check FIN-003 deadline. Calculate age as `(today - expense_date).days`. Compare to `rules["max_age_days"]`. The check passes if `age <= max_age_days`. Build the check dict with rule_id="FIN-003", name, checked string showing the age and limit, and passed.

- [x] **Step 6:** Check FIN-008 duplicate. Test if `(normalized_vendor, expense_date)` is in the duplicate set. If found, the check fails. Build the check dict with rule_id="FIN-008", name, checked string describing the vendor and date, and passed.

- [x] **Step 7:** Build the checks list as `[fin001_check, fin003_check, fin008_check]` in that order.

- [x] **Step 8:** Decide the outcome. If FIN-008 didn't pass (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. Else if FIN-003 didn't pass (late), return refused with decided_by "FIN-003". Else if any check didn't pass (e.g., over limit), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`. Else all passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.

- [x] **Step 9:** Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass.

- [x] **Step 10:** Run `uv run pytest` to confirm no regressions in earlier modules.

- [x] **Step 11:** Run `uv run check.py` and fix any linting or type errors.

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and confirm the output says "Approved automatically (AUTO-001)".

## Implementation notes

**Vendor normalization:** Use `" ".join(vendor.split()).upper()`. The `split()` with no argument splits on any whitespace and strips leading/trailing spaces. Joining with a single space collapses multiple spaces. Upper makes it case-insensitive.

**Amount formatting:** Use Python's format with commas: `f"₹{amount:,.0f}"` for whole rupees (e.g., ₹2,500), or `f"₹{amount:,.2f}"` if you want to show decimals. Check `claim_decision.py`'s `_rupees()` helper for the pattern.

**Date parsing:** `date.fromisoformat()` works with YYYY-MM-DD strings. For earlier_claims, wrap in a try/except if you're concerned about bad data, but the assumptions say we trust the caller's format.

**Check names:** Keep them short and descriptive: "Meal expense within grade limit", "Submitted within 30 days", "Not a duplicate claim".

**Checked strings:** Be specific. For FIN-001: "₹1,200 against the grade 3 limit of ₹2,500". For FIN-003: "7 days old, within the 30-day limit". For FIN-008: "Cafe Aroma on 2026-12-07: not a duplicate" or "...already claimed".
