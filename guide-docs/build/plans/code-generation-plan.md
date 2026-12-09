# Module 2 Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each match, determine text boundaries: from match.end() to next match.start() (or end of string)
- [x] Extract and strip the text slice
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Verify: Run `uv run build_index.py` and confirm "Rules indexed: 12" appears

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract results from Chroma's response structure (ids[0], distances[0], metadatas[0])
- [x] For each result, calculate score as `max(0, min(1, 1 - distance))`
- [x] Build passage dict with rule_id, title, text, source (from metadata), and score
- [x] Return list of passages (already in best-first order from Chroma)
- [x] Verify: Run `pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)` 
- [x] Build set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs: keep only those in the valid set
- [x] Remove duplicates while preserving first-mention order (use dict.fromkeys() or manual loop)
- [x] Return filtered list of unique rule IDs in order
- [x] Verify: Run `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`

## Step 4: Run full test suite
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Verify the output shows "passed" for all non-live tests
- [x] Confirm the live test is skipped (shows "skipped")

## Step 5: Run style and type checks
- [x] Run `uv run check.py` and confirm all checks pass
- [x] Fix any formatting or type issues if checks fail

## Step 6: Test with real CLI commands (requires GEMINI_API_KEY)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify citations list only contains rule IDs mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (the made-up rule)

## Step 7: Write test report
- [x] Document test results with actual command output
- [x] Quote the pytest summary line showing all tests passed
- [x] Quote the "Rules indexed: 12" line from build_index.py
- [x] Quote relevant portions of CLI test outputs showing correct citations
- [x] Quote check.py output showing all checks passed
