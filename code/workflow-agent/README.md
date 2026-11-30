# Project: workflow agents with LangGraph

> Status: built: yes | measured: faqintake yes (one run, on private data), wfagent plumbing only | reviewed-by-author: no
> | needs LM Studio: yes for a real intake run and for `wfagent eval`; the tests and `--fake` runs do not

Two small workflows on local models, one real and one a pattern demo.

- `faqintake/`: a concept-intake workflow on the author's QCNP FAQ notes. It does the mechanical half of the
  author's `concept-intake` skill (find where a concept already lives, decide new or covered, draft the FAQ entry,
  lint it, list what else would need updating). The evaluation data is the author's 36 real FAQ entries, which are
  private. A folder of 5 invented sample entries (`sample_faqs/`) is used by default, so anyone can run it; see
  "Which FAQ folder is used" below.
- `wfagent/`: an older farmer-helpline router over made-up tables, kept as a small demo of tools, a number check and
  a retry loop. Its model evaluation was never run.

## faqintake: what it does and what it does not

The skill (`~/.claude/skills/concept-intake/SKILL.md`, authority in `LaTeX/books/QCNP/docs/CONCEPT_INTAKE.md` in TeachingQuantumTech) has six
steps. A small model can do only part of them:

| Skill step | In the workflow |
|------------|-----------------|
| Check what exists (the author's `concept_check.py` regex counter) | Yes: the counter is loaded and reused as it is, plus semantic search over the FAQ with nomic embeddings |
| Plan, then confirm | The workflow writes the plan; the confirmation stays with the author |
| Golden-first write: verify facts, write the chapter, code, FAQ | Only the FAQ draft, from the author's own notes, always marked "Unverified draft". Fact checking and chapter writing need a stronger model with tools |
| Propagate in order | It lists the files that would need a change, in the skill's order; it edits nothing |
| Compile once, close out | Out of scope |

The skill stays the authority. Nothing is written into `faqs/`: a run produces a draft and a report in `drafts/`, and
the author moves a draft by hand after checking it.

### The graph

```
START -> normalise -> [ regex_check | semantic_check | theme_check ]     three checks in parallel
      -> decide -> covered | partial | new
           new -> draft sub-graph: pick example -> draft (JSON fields) -> lint -> repair loop (at most 2 repairs)
      -> plan -> render report -> END
```

Plain code does the counting, the searching, the routing, the linting and the planning. The model writes four text
fields (title, question, answer, fallacy) and repairs them if the linter objects. The skeleton of the entry, the
Sources section and the closing "Unverified draft" line are code, so a draft can never claim to be verified, and a
link appears only if the author typed it. A dash-removing step is code too, because a prompt cannot reliably stop a
small model from writing dashes. `python -m faqintake lint` checks all 36 real entries against the house rules; all
pass, which also tests the linter (private entries: not reproducible from this repo alone; the 5 sample entries pass too).

## Which FAQ folder is used

By default `faqintake` reads `sample_faqs/`: five invented, generic entries (about running small models) in the same
format as the real ones, written for this demo, not copies of anything. Set `FAQINTAKE_QCNP` to a folder that holds
`faqs/` (and, optionally, `docs/concept_check.py`, the author's regex counter) to use your own notes instead; if the
variable is unset or points at a missing folder, the sample is used. That script runs as Python when it is loaded, so
it is opt-in: also set `FAQINTAKE_RUN_CONCEPT_CHECK=1` once you have read `docs/concept_check.py`. The demo page
(`app.py`) and `make_graph_figures.py` set both for the author's own folder when it sits next to this repo.

| What | Sample (default) | Your own folder (`FAQINTAKE_QCNP`) |
|------|------------------|------------------------------------|
| `intake`, `lint` | works | works |
| Regex check (the author's counter) | skipped, no `concept_check.py` | used if the file is there and `FAQINTAKE_RUN_CONCEPT_CHECK=1` is set |
| `eval` (theme, duplicates, drafting) | refused: 5 entries cannot be evaluated | works if `eval/intake_cases.json` matches your entries |
| Offline tests | `test_faqintake_sample.py` runs | the 16 tests in `test_faqintake.py` run too |

**Which results use private data:** every number in this README comes from the author's 36 private QCNP FAQ entries
(and `eval/intake_cases.json`, which names them). They cannot be reproduced from this repo alone; the sample folder
only lets you run the code. The files in `results/` were produced on the private entries.

## Demo page
`conda run -n genai streamlit run app.py` from `code/workflow-agent/`, with LM Studio serving Qwen3 1.7B and
nomic-embed-text. Two tabs: "Helpline" (the `wfagent` workflow on sample data, every step marked code or model) and
"Already covered?" (`faqintake` with drafting off). The page uses the QCNP folder next to this repo when it exists,
else `sample_faqs/`. `make_graph_figures.py` draws the workflow pictures used in the talk.

Run the Flet page instead: `conda run -n genai python app_flet.py` from `code/workflow-agent/`. It shows the same two
tabs, built with Flet (a desktop window today, the start of an Android app). One-time note: Flet's desktop window
program is already cached in `~/.flet`, so nothing is downloaded; the offline guard stays on.
Flet live check with LM Studio, 2026-11-22: page built, status line showed both models ready, one Helpline case (wheat price) ran through the page in 6.0 s with 2 model calls, no traceback; FAQ tab not exercised.
Flet click-through by the author, 2026-11-30, LM Studio serving Qwen3 1.7B and nomic-embed-text: both tabs, including
"Already covered?", worked as expected; no traceback in the console.

### Layout and choices

Both pages only draw. The work is done by two classes with no UI code in them; choices live in `config.yaml`.

| File | What it is |
|------|------------|
| `config.yaml` | Choices: the language model (`kind: http`, `llama_cpp` or `fake`), the embedding model, folders, the example buttons, the FAQ folder. `WORKFLOW_AGENT_CONFIG` names another file; the old environment variables still win over it |
| `wfagent/core.py` | `Helpline`: `ask(message)`, `status()`, `examples()`, `evaluate()`, `diagram()` |
| `faqintake/core.py` | `FaqIntake`: `load()`, `run(text)`, `save(result)`, `lint_all()`, `status()`, `describe()` |
| `wfagent/llm.py`, `faqintake/llm.py`, `faqintake/embed.py` | Thin bindings of `frugalai_common.chat.make_chat` and the embedding cache to the config |
| `wfagent/graph.py`, `faqintake/graph.py` | The two LangGraph workflows (plain code and model steps) |
| `app.py`, `app_flet.py` | The Streamlit page (kept, used by the recorder and the talk deck) and the Flet page |
| `tests/test_core.py` | The cores, the config and the Flet page, with fakes |

Run the model in the process instead of through LM Studio: set `llm.kind: llama_cpp` and `llm.gguf` to a `.gguf` file.
The embedding model still needs a server (`embedding.kind: http`); `embedding.kind: fake` uses hashed words for an
offline run with weaker matching. `python -m wfagent --fake ask "..."` and `python -m faqintake intake --fake "..."`
need no server.

![A wrong price in the question is not repeated](../../docs/images/frugal_flow_trap.png)
*Image file: ../../docs/images/frugal_flow_trap.png*

## Run it

From `code/workflow-agent/`, in the `genai` conda environment. A real `intake` run or an `eval` needs LM Studio
serving the embedding model nomic-embed-text-v1.5 (the duplicate and theme checks embed the text), and `intake`
and the draft evaluation also need a chat model. `--fake` needs no server. The embedding results are cached in
`cache/embeddings.json` (git-ignored), so an `eval` that has already run once needs no server for the same texts.

```bash
python -m faqintake intake --fake "Why do small models run slowly on a laptop?"   # no server: hash embeddings, scripted model
python -m faqintake intake "Why do small models run slowly on a laptop?"          # needs LM Studio: embedding model and chat model
python -m faqintake lint                       # the house rules against every entry in the folder; no server
python -m faqintake eval --parts theme,dup     # private folder only; needs the embedding model, no chat model
python -m faqintake eval --parts draft --n 12 --exemplar neutral     # private folder only; needs the chat model too; resumes if interrupted
python -m pytest code/workflow-agent/tests -q  # from the repo root; offline
```

## Measured (2026-10-20, main PC, Qwen3 1.7B and nomic-embed-text-v1.5 through LM Studio; one run; private FAQ entries)

The theme and duplicate numbers are in `results/intake_summary.json` (recomputed on 2026-10-25 from the saved embedding
cache, same values), the per-case scores in `results/dup_scores.json`, the drafting numbers in `results/drafts_summary.csv`.

Duplicate detection: 20 reworded questions that should route to "covered" and 12 genuinely new concepts. The cover
threshold is calibrated on one half of the cases and reported on the other half.

| Check | Result |
|-------|--------|
| Right entry found for a reworded question (top 1 of 20) | 20 of 20 |
| Covered versus new, held-out half (16 cases) | 0.875 accuracy; every covered case found, 4 of 6 new concepts correct |
| Covered versus new, all 32 cases | 0.906 accuracy |
| Share of cases landing in the "needs review" band just under the threshold | 0.25 |
| Highest similarity among new concepts / lowest among covered | 0.81 / 0.76 (the ranges overlap) |

Theme guess (leave one out, 36 entries): 0.44 accuracy with the title-and-question index and 0.50 with the answer
text added, against a 0.36 majority baseline. The five themes overlap in meaning, so this check is weak and should
not be trusted on its own.

Drafting, leave one out on 12 entries (the model sees only the entry's Answer paragraph as raw notes):

| | Workflow (nearest entry as style example, lint, repair) | One plain prompt |
|---|---|---|
| Passes the house lint | 0.50 | 0.50 |
| Fallacy paragraph names the belief in quotes | 0.00 | 0.00 |
| Drafts containing a number that is not in the notes | 0.67 | 0.00 |
| Term recall against the real entry | 0.16 | 0.22 |
| Embedding similarity to the real entry | 0.84 | 0.89 |
| Model calls, tokens, seconds per draft | 2.2, 2321, 27 | 1.0, 487, 11 |

### The workflow did not beat the one-prompt baseline in this version

The cause is visible in the drafts. When the nearest existing entry is shown as the style example, the small model
copies that entry's subject instead of the notes: notes about QAOA depth produced an entry about quantum
arithmetic, and notes about quantum annealers produced one about NP-complete problems. That also explains the
invented numbers. A fixed example on an unrelated, non-quantum topic (the engine-size question in
`faqintake/draft.py`) is written, switched on by default and covered by an offline test.

### With the fixed, unrelated style example (2026-11-30)

Same 12 entries, same leave-one-out method, main PC (i7-1255U laptop), Qwen3 1.7B and nomic-embed-text-v1.5 in LM
Studio (context 16384); one run; `python -m faqintake eval --parts draft --n 12 --exemplar neutral`; scores in
`results/drafts_summary_neutral.csv` (the drafts themselves stay local, as before):

| | Workflow, nearest entry as example (2026-10-20) | Workflow, neutral example (2026-11-30) | One plain prompt (2026-11-30) |
|---|---|---|---|
| Passes the house lint | 0.50 | 1.00 | 0.50 |
| Fallacy paragraph names the belief in quotes | 0.00 | 0.00 | 0.00 |
| Drafts containing a number that is not in the notes | 0.67 | 0.08 | 0.00 |
| Term recall against the real entry | 0.16 | 0.26 | 0.21 |
| Embedding similarity to the real entry | 0.84 | 0.86 | 0.89 |
| Model calls, tokens, seconds per draft | 2.2, 2321, 27 | 1.2, 1076, 53 | 1.0, 514, 26 |

Swapping in the unrelated example fixed the copying: every workflow draft now passes the lint, invented numbers fell
from two in three drafts to one in twelve, and term recall now beats the plain prompt. The plain prompt still writes
drafts closer in wording to the real entries and invents no numbers. The seconds are not comparable with the
October column: this run took about twice as long per draft for both systems, so read the time column only within
one date. The first-version results are kept locally in `results/drafts_leave_one_out.jsonl` for comparison; the draft texts imitate
the private entries, so the file is not published (the scores are in `results/drafts_summary.csv`).

## Limits

- The workflow does the mechanical half of the skill. A 1.7B model drafts plausible but unverified physics; the lint
  checks form, not truth, and every draft carries an "Unverified draft" line.
- 36 entries, 32 duplicate cases, 12 drafts, one run. These numbers show the pattern works and where it breaks; they
  do not show that it scales to hundreds of entries.
- The duplicate and new cases were written by Claude, not by the author, and the covered-versus-new boundary is
  fuzzy for neighbouring topics (for example wavefunction entries).
- Parallel branches on one local server mostly run one after another; the fan-out is for structure, not speed.
- The `_backup/` FAQ folders are skipped on purpose; including them would make every concept look "covered".

## wfagent: the helpline demo

`python -m wfagent ask "What is the price of onion in Nashik?"` routes a farmer's message through a LangGraph graph
(classify, extract, tool, compose, check, retry, fallback). The tools read small made-up tables
(`wfagent/knowledge.py`), and a code check rejects any number the tool did not return. Ten offline tests pass, and
one live run answered correctly (call counts, tokens and time pending: earlier run, no log of it was kept).
`results/results_scripted_plumbing.csv` holds a scripted-model run that only checks the plumbing and is not a model
result. Print the graph with `python -m wfagent graph`.

The 31-case model evaluation (`eval/cases.json`, `python -m wfagent eval`), run on 2026-11-30 on the main PC
(i7-1255U laptop) with Qwen3 1.7B in LM Studio (context 16384); one run; results in `results/results.csv`:

| System | Success | Intent right | Invented numbers | Fallback | Model calls | Tokens | Seconds per task |
|--------|---------|--------------|------------------|----------|-------------|--------|------------------|
| Workflow (classify, tool, compose, code check) | 0.77 | 0.903 | 0.00 | 0.00 | 2.0 | 237 | 7.16 |
| One plain prompt | 0.19 | n/a | 0.26 | 0.00 | 1.0 | 76 | 4.17 |

The code check is what holds invented numbers at zero; the plain prompt invents a number in about a quarter of the
cases. The cases were drafted by Claude and not reviewed by the author (see the caveat in the repo `CLAUDE.md`).

## Research and code-review agents (from the former AIOOLL repo)

`wfagent/agents.py` holds two more graph patterns, ported from AIOOLL's agents module. The model is the `llm` section
of `config.yaml` through `frugalai_common.chat.make_chat` (LM Studio by default), not Ollama; reply limits are in the
`agents` section.

- `ResearchAgent`: a linear graph, plan, then research, then synthesize; three model calls. It has no retrieval, so
  its "facts" are what the model remembers and must be checked.
- `CodeReviewAgent`: a branching graph. Plain code parses the Python (it never runs it) and picks the branch: a
  syntax error is major, more than five lines with no function is minor, anything else passes; the model only writes
  the feedback for that branch.
- Four tools without a model: `calculator` (parses the expression and allows only numbers, arithmetic and a fixed
  list of math functions, with a cap on exponents; no `eval`), `word_counter`, `python_syntax_checker`,
  `text_summarizer` (first, middle and last long sentence).

```bash
python -m wfagent research "quantised language models"     # needs LM Studio; --fake for an offline run
python -m wfagent review path/to/file.py                   # the file is parsed, never run
```

First live runs, 2026-11-30, same PC and model (Qwen3 1.7B in LM Studio), one run each: `research "quantised
language models"` produced a three-point plan and a short report in 28.9 s with 3 model calls (its content is from
the model's memory and was not fact-checked); `review wfagent/agents.py` returned "pass" with feedback in 6.4 s with
1 model call. The offline tests (`tests/test_wfagent_agents.py`) use the fake chat kind.

## Notes
- `eval/intake_cases.json` was written by Claude and not reviewed; gold labels are only covered or new. The topic-drift threshold was set on the 24 first-version drafts (in-sample).
- The workflow does the mechanical half of the skill; judgment and fact checking stay with the author or a stronger model, and every draft is marked unverified. The graph reads the
  repository's rule files and loads the author's counter instead of copying them, so the two sources of rules cannot drift.

## Set up and extend
Environment: `environment.yml` here (conda, `frugalai-workflow-agent`; without conda, `requirements.txt`). Ideas for forks: see "Ideas to extend" below.

## Ideas to extend

Ideas for anyone who forks this repo. Pick one, open an issue so two people do not do the same, and send a pull
request. Rules for every idea: plain code does the counting, searching, routing and checking; the model writes
language only. Never invent a number. See `../../CONTRIBUTING.md`.

Size: small is an evening, medium is a weekend, large is a few weekends.

### Use `faqintake` on your own notes (small)
- Point `FAQINTAKE_QCNP` at a folder with `faqs/`, run `intake` and `lint`, and report which house rules need to be made configurable.
- Without your own notes the repo uses five sample FAQs.

### Make the house rules a config file (medium)
- The linter encodes the author's FAQ rules in code. Move them to a YAML file so another team can describe its own entry format without editing Python.
- Done when: the sample folder and a second format both lint, with tests.

### Run the `wfagent` model evaluation (small)
- The 31-case evaluation of the farmer-helpline router was never run. Run it with a small model, commit the CSV and say which model and quantisation.

### A new workflow in the same pattern (medium)
- Build a third small graph (triage a support email, an expense claim check). Keep the checks and routing in code, a retry loop of at most two repairs, and a report file that says what the model did and what code did.

### Compare orchestration styles (medium)
- The same task as a plain script, as a LangGraph graph and as a single big prompt. Report calls, tokens and time on the same cases. This is the token-frugality question in `../../docs/token_frugality.md`.

### A human approval step in the UI (small)
- Today the author moves drafts by hand. Add a confirm or reject step that writes the draft to `faqs/` only after confirmation.

### Hindi or Marathi entries (medium)
- Run the draft step on Hindi or Marathi input and check that the dash removal and linter still hold.
