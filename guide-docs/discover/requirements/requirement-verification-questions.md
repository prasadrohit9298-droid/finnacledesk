# Requirements Verification Questions

## Q1: Duplicate vendor normalization scope
When normalizing vendor names for duplicate detection (ignoring capitals and extra spaces), should we also:

**A)** Only collapse multiple spaces to single spaces and convert to uppercase (as described) ✓ **Recommended**  
**B)** Also strip leading/trailing spaces  
**C)** Also remove punctuation like periods, commas, hyphens  
**D)** Other (please describe)

**Why A:** The docstring says "ignoring capitals and extra spaces". Leading/trailing spaces count as extra, so stripping them fits. But going further to punctuation isn't mentioned and could match things that shouldn't match (e.g., "CAFE-AROMA" vs "CAFE AROMA").

**[Answer]:**A

---

## Q2: Date comparison for FIN-003
The rule says "at most max_age_days old" and "30 days passes, 31 fails". Should the age calculation:

**A)** Use (today - expense_date).days, so exactly 30 days difference passes ✓ **Recommended**  
**B)** Count calendar days inclusively (include both start and end days)  
**C)** Use business days only  
**D)** Other (please describe)

**Why A:** The test shows expense_date="2026-11-09" passes when today="2026-12-09" (exactly 30 days), and "2026-11-08" fails (31 days). This matches a simple subtraction.

**[Answer]:**A

---

## Q3: Check ordering in the returned list
The three checks (FIN-001, FIN-003, FIN-008) should appear in the checks list:

**A)** In the order they're evaluated: FIN-001, FIN-003, FIN-008 ✓ **Recommended**  
**B)** In a different order  
**C)** Only include failing checks  
**D)** Other (please describe)

**Why A:** The docstring says "the three rules, in this order" and the test expects `["FIN-001", "FIN-003", "FIN-008"]`.

**[Answer]:**A

---

## Q4: What if expense_date is after today?
If someone submits a claim dated in the future (maybe a typo or fraud):

**A)** Treat it as failing FIN-003 (age check fails)  
**B)** Pass FIN-003 but flag it elsewhere  
**C)** It's valid input since tests don't cover it ✓ **Recommended**  
**D)** Other (please describe)

**Why C:** The tests don't cover future dates, and the task says to build only what's specified. The desk's other guardrails in claim_decision.py might catch this, or a manager will.

**[Answer]:**A

---

## Q5: Vendor in earlier_claims format
The earlier_claims list contains dicts with "vendor" and "expense_date". Should we assume:

**A)** expense_date is always a string in YYYY-MM-DD format, needs parsing ✓ **Recommended**  
**B)** expense_date might already be a date object  
**C)** Both formats are possible  
**D)** Other (please describe)

**Why A:** The claim dict has expense_date as a string per the docstring and test. It's consistent that earlier_claims would too.

**[Answer]:**A

---

## Q6: Unknown or missing grade handling
When grade is "" or not in the meal_limit dict:

**A)** Return manager_review with decided_by="" and FIN-001 marked as not passed ✓ **Recommended**  
**B)** Return manager_review but mark FIN-001 as passed  
**C)** Raise an exception  
**D)** Other (please describe)

**Why A:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects manager_review, and the docstring says "anything not clearly fine goes to a person, never to approval". If the limit isn't known, the check can't pass.

**[Answer]:**A


## Are all three rules always checked?
"Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008."

## When does a claim go to the manager?
"A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to the manager."

## What should each check's description say?
"What was compared, in plain words, with amounts as whole rupees with commas, for example '₹1,200 against the grade 3 limit of ₹2,500'."

## What is decided_by when all three rules pass?
"AUTO-001."


---

## Assumptions

1. **Input validation:** We assume all required fields in claim, rules, and earlier_claims are present and have the correct types (the caller, claim_decision.py, prepares them correctly).

2. **Date parsing:** When converting expense_date strings to date objects, we assume they're always in YYYY-MM-DD format and valid.

3. **Empty earlier_claims:** If earlier_claims is an empty list, there are no duplicates, so FIN-008 passes.

4. **Tie-breaking:** When both FIN-003 and FIN-008 fail (the test `test_a_duplicate_wins_over_the_deadline`), we report FIN-008 as the decided_by, since duplicates are checked last and that's what the test expects.

5. **Check descriptions:** Each check's "checked" field should describe what values were compared in plain English, helpful for debugging or showing to a manager.
