# Module 2: Requirement Verification Questions

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's heading line itself, or only the content after the heading?

**Options:**
- A. Include the heading in the text field (e.g., "### FIN-001 Meals\n\nA meal for...")
- B. Text starts after the heading, heading info goes only in rule_id and title fields **(Recommended)**
- C. Include heading in full_content only, not in text
- D. Other (please describe)

**Recommendation:** B - The heading is already captured in rule_id and title, so text should contain only the actual rule content. This avoids duplication and makes the passages cleaner.

[Answer]:B

## Question 2: Whitespace handling in rule text
How should leading/trailing whitespace be handled in the extracted text?

**Options:**
- A. Keep all whitespace exactly as it appears
- B. Strip leading and trailing whitespace from each rule's text **(Recommended)**
- C. Normalize all internal whitespace to single spaces
- D. Other (please describe)

**Recommendation:** B - Strip edges but preserve internal formatting. This keeps the text clean without losing paragraph structure.

[Answer]:B

## Question 3: Score calculation edge cases
If Chroma returns a distance outside the expected [0, 1] range, how should the score be computed?

**Options:**
- A. Clamp to [0, 1]: max(0, min(1, 1 - distance)) **(Recommended)**
- B. Raise an error if distance is outside [0, 1]
- C. Return the raw 1 - distance value
- D. Other (please describe)

**Recommendation:** A - Defensive clamping handles any floating-point edge cases gracefully.

[Answer]:A

## Question 4: Rule ID extraction order
When finding rule IDs in Gemini's reply, should we preserve duplicates if the same ID appears multiple times?

**Options:**
- A. Keep only the first occurrence of each ID **(Recommended)**
- B. Keep all occurrences including duplicates
- C. Keep unique IDs sorted alphabetically
- D. Other (please describe)

**Recommendation:** A - The requirement says "in the order the reply first names them", which implies unique IDs in first-mention order.

[Answer]:A

## Question 5: Case sensitivity for rule ID matching
Should rule ID matching in the reply be case-sensitive?

**Options:**
- A. Case-sensitive (FIN-001 matches, fin-001 does not) **(Recommended)**
- B. Case-insensitive (both FIN-001 and fin-001 match)
- C. Normalize reply to uppercase before matching
- D. Other (please describe)

**Recommendation:** A - The handbook and tests use uppercase format consistently (FIN-001, AUTO-001), so exact matching prevents false positives.

[Answer]:A

## Question 6: Empty or malformed handbook sections
If the handbook has a heading that matches RULE_ID_PATTERN but has no content before the next heading, should we include it?

**Options:**
- A. Include it with empty text field **(Recommended)**
- B. Skip rules with empty text
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A - Include it to maintain the count and structure. The tests expect 12 rules, so we should trust the structure.

[Answer]:A

## Where does each rule's text end? 
"From the end of its heading to the next rule heading, or to the end of the handbook."

## What about a section with no valid rule ID? 
"Skip it."

## How is Chroma's distance turned into a score? 
"1 minus the cosine distance, kept between 0 and 1."

## What if the search finds nothing, or the index is empty?
"Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it."

## In what order should the passages come back?
"Best first, in the order Chroma returns them."



---

## Assumptions

1. **Handbook structure is well-formed**: The saved handbook follows the expected pattern with properly formatted headings and no overlapping or nested rules.

2. **Chroma distance metric**: Since the collection uses `hnsw:space: cosine`, Chroma's query returns cosine distances in the range [0, 1] where 0 means identical vectors.

3. **TOP_K availability**: The handbook has at least TOP_K (5) rules, so search will always return the requested number unless the collection is empty.

4. **Thread safety not required**: The functions are called sequentially within a single request handler, so no locking or concurrent access handling is needed.

5. **RULE_ID_PATTERN is complete**: The given pattern `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` correctly matches all rule headings after `clean_markdown()` removes the extra asterisks (since clean_markdown converts `### **FIN-001** Meals` to `### FIN-001 Meals`).

6. **Passage metadata completeness**: Each passage needs rule_id, title, text, source, and score. The source field is always "FinWorks Finance Policy" per the existing code.

7. **No pagination needed**: TOP_K=5 is sufficient for the UI and typical questions, so we don't need to implement pagination or dynamic K values.
