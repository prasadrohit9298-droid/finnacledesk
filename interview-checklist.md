# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The chat page sends requests to the FastAPI server, which passes each message to `handler.handle()` and then `gemini_client.call_gemini()`; the handler returns the reply and usage to the page. The flow is simple, with one Gemini call per text message and no agent or tools. Each part has one clear job, making the request flow easier to understand and change.
Module 3a adds a separate MCP server with a claims tool, called through `mcp_runtime.py`. At this stage, I built the tool itself; the agent that decides when to use it comes later.
Module 3b adds `guard.py` and a LangGraph agent in `agent.py`, which can choose between the handbook and claims tools. The separate steps make it clear what the system checks, asks the model, and does with a tool result, with a limit of 4 AI calls per message.
Module 6 : Added two cases in evals/scenarios.yaml that evaluate the existing desk flow using saved Gemini answers. This checks receipt approval and hidden instructions without adding another part to the live system.

2. In Module 2, the desk retrieves up to 5 handbook passages by embedding the question and ranking by cosine similarity, then gives those passages to Gemini. `found_rule_ids()` only allows citations present in the retrieved passages.
Module 6 : Added checks for expected outcomes, including whether a receipt is approved or sent to a manager. All 14 eval cases passed, and the report found no made-up rule IDs in the 5 answer cases it checked.

3. Module 3a: The claims tool has no inputs, so the model cannot ask for another employee’s ID. It gets the asker from request metadata and refuses the call if that identity is missing.
Module 3b checks the message in `guard.py` and refuses requests naming another employee’s ID before any AI or tool call. The agent also stops after 4 AI calls, even if the model keeps asking for tools. 
Module 4: The receipt-reading AI only copies details; code in `claim_rules.py` makes the claim decision using the meal limit, deadline, and duplicate rules. Claims that are late or duplicates are refused, and anything uncertain goes to a manager instead of automatic approval.
Module 5 : A manager’s decision must come through a valid, signed link for a claim that is still waiting so the agent cannot auto approve a claim after its gone to the manager. A guarded database update records only the first decision, so a later click cannot change it.

4. `call_gemini()` retries a failed Gemini request up to 3 attempts, with exponential waits of about 1 and 2 seconds between attempts. After the last failure it raises `GeminiAPIError`, which `handler.py` turns into an apology and a connection-issue step.

5. In Module 1, Gemini receives the employee’s current message and FinnacleDesk’s instructions; the employee ID and saved chat history are not sent to it. The API keys stay in `.env`, and the project uses sample employee data, so this is appropriate for the module’s demo setup.
Module 3a reads claims from `data/expense_claims.csv` and gets the employee identity from request metadata. Since the tool takes no inputs, the model cannot choose whose claim data to fetch.

6. `handbook_search.py` uses vector embeddings and cosine-distance ranking to return the top 5 relevant passages, so it can find matches by meaning. It also uses a set of retrieved rule IDs to filter citations and a set of already-seen IDs to remove duplicates while preserving reply order.
Module 3b uses a LangGraph state graph to move between the model and tools, with a routing check that stops the loop at 4 AI calls. The guard uses a case-insensitive pattern to spot IDs like E012 before the message reaches the model. 
Module 4: `claim_rules.py` builds a set of earlier vendor-and-date pairs to check for duplicates, ignoring extra spaces and capital letters. It also compares actual dates and checks the amount against the employee’s grade limit.
Module 5 : Each approval link is signed with HMAC-SHA256, so changing the claim, decision or link causes the link to expire. A single guarded database update makes the first click count and prevents a second click from changing the decision.

7. The reply reports Gemini’s input, output, and total token counts and the call duration; the Module 1 fake-response test verifies 12 input, 5 output, and 17 total tokens. No real-call latency or cost number is recorded in the current build. 
Module 4: Reading a receipt is the AI part, and its token counts and time are recorded; it can make up to 3 attempts. After the employee confirms, the decision is made in code with 0 AI calls, so the decision itself adds no model usage or wait.
In Module 6’s replay report, the 12 cases that called Gemini had a median latency of 3.73 seconds; the run included 16 AI calls and 3 embedding calls. Its estimated Gemini cost was $0.0090, and replay itself made no new Gemini calls.

8. I built the Gemini call in Module 1 and, in Module 2, added rule splitting in `build_index.py` and search filtering in `handbook_search.py`; the embedding and ChromaDB storage helpers and locked tests were provided. I followed the project’s G.U.I.D.E. steps and verified Module 2 indexed 12 rules and its tests reported 6 passed, 1 skipped.
Module 3a: I added `get_my_expense_claims()` in `finnacle_mcp_server/server.py`, using the provided MCP runtime, claims data, and locked tests. 
Module 3b: I added the guard in `guard.py` and the model-tool flow in `agent.py`, using the provided tool helpers and locked tests. The Module 3b tests reported 12 passed, and the CLI checks confirmed the agent can answer policy and own-claim questions and refuse another employee’s ID. 
Module 4: I implemented `decide_claim()` in `claim_rules.py`; the receipt-reading and filing flow were provided. The tests check the rule outcomes, including that a 30-day-old claim passes while a 31-day-old claim is refused.
Module 5 : Implemented the link signage, validation and "first click wins" update; the manager approves with a defined flow. 
All test cases passed in Module 6, I added two cases to evals/scenarios.yaml: one for a normal receipt and one with a hidden instruction. I ran them in replay mode; all 14 evals and all 62 tests passed.
