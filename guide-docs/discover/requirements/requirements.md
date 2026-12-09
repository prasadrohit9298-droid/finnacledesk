# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches for relevant handbook rules, provides them as context to Gemini, and shows only verified sources that the search actually found. This prevents the AI from citing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be parsed into individual rule passages. Each rule has:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's heading text (e.g., "Meals")
- **text**: The rule's content, from after the heading to the start of the next heading
- **full_content**: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The function uses the given RULE_ID_PATTERN that matches `### **RULE-ID Title**` format. Text fields have leading/trailing whitespace stripped.

**Test:** The saved handbook splits into exactly 12 rules, each with all four fields populated.

### FR2: Semantic search returns closest passages
Given a question, the search must:
1. Convert the question to a vector embedding using the given `embed_question()` function
2. Query the ChromaDB collection (opened via `open_collection()`) for the TOP_K (5) closest passages
3. Return passages best-match-first, each containing: rule_id, title, text, source, and score
4. Calculate score as `1 - cosine_distance`, clamped to [0, 1] to handle floating-point edge cases

**Test:** Searching "How many days do I have to claim?" returns FIN-003 as the top result with a score > 0.99 (using the fake embedder in tests).

### FR3: Filter rule IDs to prevent hallucination
The `found_rule_ids()` function must:
1. Find all rule IDs mentioned in Gemini's reply (using case-sensitive regex matching the format [A-Z]+-\d{3})
2. Keep only IDs that appear in the passages the search returned
3. Return them in the order the reply first mentions them (no duplicates)
4. Never return a rule ID that wasn't in the search results, even if Gemini mentions it

**Test:** If the reply mentions "FIN-001" (found) and "FIN-099" (not found), only ["FIN-001"] is returned.

## Guardrails

### G1: No hallucinated sources
The system must never show a rule ID as a citation if that rule was not in the search results. This is enforced by `found_rule_ids()` filtering the reply against the actual passages found.

**Enforcement:** The function takes both the reply text and the passages list, and cross-references every ID in the reply against `passages[i]["rule_id"]` before including it in the output.

**Test:** When the AI reply mentions FIN-099 (which doesn't exist in the handbook), the citations list excludes it and only shows rules that were actually retrieved.

### G2: No modification of given code
The download, embedding, and storage logic in `build_index.py`, the helper functions in `handbook_search.py` (`open_collection`, `embed_question`), and the locked test file must not be changed.

**Enforcement:** Code review before commit. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented.

**Test:** `git diff` shows changes only in the three specified functions.

### G3: ChromaDB version locked
ChromaDB must remain at version 1.5.9 as pinned in the project dependencies. No dependency changes unless a critical bug is confirmed via PyPI.

**Enforcement:** `pyproject.toml` and `uv.lock` are not modified.

**Test:** `uv run check.py` verifies the lock file is unchanged.

## How Each Requirement Will Be Tested

1. **Unit tests**: `uv run pytest tests/test_module2.py` - all tests pass using fake embedder
   - `test_the_handbook_splits_into_its_12_rules` → FR1
   - `test_the_closest_rule_comes_first` → FR2
   - `test_only_rule_ids_the_search_found_are_kept` → FR3
   - `test_a_made_up_rule_is_never_shown_as_a_source` → G1

2. **Index building**: `uv run build_index.py` outputs "Rules indexed: 12" → FR1

3. **CLI search tests** (require GEMINI_API_KEY):
   - `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001, FR2 + FR3
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` → no FIN-099 citation, G1

4. **Lint check**: `uv run check.py` passes all style and type checks → G2, G3
