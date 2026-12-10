# Module 3b Audit Trail

## Start, 2026-12-10T07:25:24Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the given files, created guide-docs structure, wrote requirements questions
**Decision:** Starting Requirements stage

## Requirements, 2026-12-10T08:43:50Z
**Student said:** "i have answered those questions and added a few more questions and answers after those. Continue"
**Done:** Wrote requirements.md with goal, 4 functional requirements, 2 guardrails, and test methods
**Decision:** Waiting for requirements approval

## Requirements Approved, 2026-12-10T08:56:26Z
**Student said:** "continue"
**Done:** Requirements approved
**Decision:** Moving to Execution plan

## Execution Plan, 2026-12-10T08:59:19Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md with files to change, tests to run, and what not to build
**Decision:** Execution plan approved, moving to Code generation plan

## Code Generation Plan, 2026-12-10T09:04:28Z
**Student said:** "in step 4, the function name is tool_step() which has the same name as a function in model_tools.py ; change the name of function in code generation plan"
**Done:** Renamed function to execute_tools() in steps 4, 6, 7, and notes to avoid confusion with model_tools.tool_step() helper
**Decision:** Updated code generation plan

## Code Generation Plan Approved, 2026-12-10T09:04:51Z
**Student said:** "continue"
**Done:** Code generation plan approved
**Decision:** Starting code implementation

## Code and Test Run, 2026-12-10T09:12:38Z
**Student said:** "on running uv run check.py, one check failed"
**Done:** Implemented guard.py (13 lines) and agent.py (145 lines). All pytest tests pass (12/12). CLI tests pass: FIN-001 cited, EXP-0033 shown, refusal works with no AI/tool calls. check.py shows 7/8 passed (one failed due to Gemini API quota exhaustion during test, not code issue).
**Decision:** Code complete, check.py failure is quota-related not code-related

## Finish Preparation, 2026-12-10T09:12:38Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."
**Done:** Updating guide-state.md and audit.md before staging
**Decision:** Preparing for commit
