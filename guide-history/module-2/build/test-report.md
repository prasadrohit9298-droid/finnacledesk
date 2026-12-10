# Module 2 Test Report

## Summary
All three functions implemented and verified. All tests pass, all checks pass, and CLI tests confirm correct behavior.

## Test Results

### 1. Unit Tests - `uv run pytest tests/test_module2.py`
**Result:** ✅ PASS

```
============================== test session starts ===============================
platform darwin -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /Users/rohitprasad/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                                
tests/test_module2.py ......s                                              [100%]
========================== 6 passed, 1 skipped in 0.39s ==========================
```

**Analysis:** All 6 non-live tests passed. The live test (test_live_the_meal_question_finds_fin_001) was skipped as expected (runs only with RUN_LIVE=1).

### 2. Index Building - `uv run build_index.py`
**Result:** ✅ PASS

```
2026-12-09 16:41:42,056 - __main__ - INFO - ============================================================
2026-12-09 16:41:42,056 - __main__ - INFO - ✓ Index building complete!
2026-12-09 16:41:42,056 - __main__ - INFO -   - Handbook: handbook/finance-policy.md
2026-12-09 16:41:42,056 - __main__ - INFO -   - Index: chroma_data/
2026-12-09 16:41:42,056 - __main__ - INFO -   - Rules indexed: 12
2026-12-09 16:41:42,056 - __main__ - INFO - ============================================================
```

**Analysis:** The handbook was successfully parsed into 12 rules, embedded with Gemini, and stored in ChromaDB.

### 3. CLI Test: Meal Limit Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS

**Reply excerpt:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500\n* **Grade 2:** ₹2,000\n* **Grade 3:** ₹2,500",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** 
- The reply correctly cites FIN-001
- Citations list contains only FIN-001 (the rule mentioned in the reply)
- HR-017 is mentioned in the reply but correctly NOT in citations (it wasn't in the search results)
- Confidence level is "verified" with score 0.71 (above the 0.7 threshold)

### 4. CLI Test: Made-up Rule FIN-099
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ PASS

**Reply excerpt:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:**
- No "citations" field in the response (correctly filtered out)
- The reply correctly states FIN-099 is not covered
- Confidence level is "unsure" because no rule IDs from the search were cited
- **Critical requirement met:** FIN-099 never appears as a source, preventing hallucination

### 5. Style and Type Checks - `uv run check.py`
**Result:** ✅ PASS

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All environment variables set, API endpoints work, Gemini connection successful, handler returns correct structure, handbook index exists and works.

## Implementation Details

### Function 1: `split_into_rules()` in build_index.py
**Lines of code:** 38
**Approach:** 
- Used `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extracted rule_id and title from regex groups
- Sliced text from match.end() to next match.start()
- Built full_content in the required format

### Function 2: `search()` in handbook_search.py
**Lines of code:** 24
**Approach:**
- Called given helpers: embed_question() and open_collection()
- Used ChromaDB's query() method with n_results=TOP_K
- Extracted from nested result structure: ids[0][i], distances[0][i], metadatas[0][i]
- Calculated score with clamping: max(0, min(1, 1 - distance))

### Function 3: `found_rule_ids()` in handbook_search.py  
**Lines of code:** 11
**Approach:**
- Used RULE_ID.findall() to extract IDs from reply
- Built set of valid IDs for O(1) lookup
- Filtered with manual loop to preserve first-mention order
- Used seen set to deduplicate

## Success Criteria Verification

✅ **1. `uv run pytest tests/test_module2.py` passes** - 6 passed, 1 skipped

✅ **2. `uv run build_index.py` ends with "Rules indexed: 12"** - Confirmed in output

✅ **3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001** - Citations list contains only FIN-001

✅ **4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099** - No citations field in response

✅ **5. `uv run check.py` passes every line** - 8/8 checks passed

## Conclusion
All requirements met. The RAG system correctly:
1. Splits the handbook into 12 searchable rules
2. Finds semantically similar passages using embeddings
3. Filters out hallucinated rule IDs from Gemini's responses
