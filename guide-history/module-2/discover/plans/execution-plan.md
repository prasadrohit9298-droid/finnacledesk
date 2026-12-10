# Module 2 Execution Plan

## Overview
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook. This module connects the existing embedding infrastructure (Module 1 foundation) with semantic search and citation filtering.

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**What:** Parse the cleaned handbook markdown into 12 individual rule passages.

**Why first:** The index builder needs this function to work before we can test search. Building the index is a prerequisite for all search functionality.

**Changes:**
- Replace the `NotImplementedError` in `split_into_rules()` with implementation
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text from end of one heading to start of next (or end of handbook)
- Strip whitespace from text fields
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with all four fields

**Verification:** `uv run build_index.py` completes and prints "Rules indexed: 12"

### 2. `handbook_search.py` - Add `search()` implementation  
**What:** Query ChromaDB for the TOP_K most relevant passages given a question.

**Why second:** Once the index exists, we can test search independently before implementing citation filtering.

**Changes:**
- Replace the `NotImplementedError` in `search()` with implementation
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`
- Transform Chroma's response into our passage format
- Calculate score as `max(0, min(1, 1 - distance))` for each result
- Return list of dicts with rule_id, title, text, source (from metadata), and score

**Verification:** `pytest tests/test_module2.py::test_the_closest_rule_comes_first` passes

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**What:** Filter Gemini's reply to keep only rule IDs that the search actually found.

**Why last:** This function depends on the passage format from `search()`, so we implement it after search works.

**Changes:**
- Replace the `NotImplementedError` in `found_rule_ids()` with implementation
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of valid IDs from `passages[i]["rule_id"]` for fast lookup
- Filter reply IDs to keep only those in the valid set
- Preserve first-mention order and remove duplicates
- Return filtered list

**Verification:** `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` passes

## Tests to Write

No new test files needed. The locked test suite in `tests/test_module2.py` already covers all requirements:
- `test_the_handbook_splits_into_its_12_rules` - tests split_into_rules()
- `test_each_rule_has_its_id_title_and_text` - tests rule field completeness
- `test_the_closest_rule_comes_first` - tests search() with fake embedder
- `test_passages_are_best_first_with_all_their_fields` - tests search() output format
- `test_only_rule_ids_the_search_found_are_kept` - tests found_rule_ids() filtering
- `test_a_made_up_rule_is_never_shown_as_a_source` - tests end-to-end with handler

The live test (`test_live_the_meal_question_finds_fin_001`) runs only with RUN_LIVE=1 and requires the real index and API key.

## What We Will Not Do

**No changes to:**
- Download or embedding logic in `build_index.py` - already works, uses given helpers
- `open_collection()` or `embed_question()` in `handbook_search.py` - given implementations
- `handler.py` - already correctly calls search() and found_rule_ids()
- `tests/test_module2.py` - locked test file
- `main.py`, `ui/`, or any other files - out of scope for this module
- Dependency versions in `pyproject.toml` - ChromaDB 1.5.9 is correct

**No new features:**
- Dynamic TOP_K values - 5 is sufficient for this use case
- Pagination or cursor-based search - not needed
- Caching search results - premature optimization
- Alternative embedding models - Gemini gemini-embedding-2 is the standard
- Search analytics or logging - basic logging already exists

## Work Estimate

**Unit of work:** One function at a time, each verified before moving to the next.

**Order:**
1. Implement `split_into_rules()` → build index → verify 12 rules indexed
2. Implement `search()` → run search tests → verify passages return correctly
3. Implement `found_rule_ids()` → run all tests → verify full test suite passes

**Time estimate:** 3 functions × (5 min implementation + 2 min testing) ≈ 20 minutes of focused work

## Success Criteria

All five success criteria from the module prompt must pass:
1. ✅ `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. ✅ `uv run build_index.py` - ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001 only
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` - no FIN-099 citation
5. ✅ `uv run check.py` - all checks pass
