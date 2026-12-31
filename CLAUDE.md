# CLAUDE.md (FrugalAI)

Evidence-first repo: benchmarks and recipes for small AI models on low-resource hardware. Public, MIT.
Positioning: social applications and the engineering of smaller models (RAG, supervised
fine-tuning, voice and other modalities), mainly for social entrepreneurship: startups and students with ideas that
matter for India.
Parent rules in the `GitHub/CLAUDE.md` above this repo and the user's global instructions still apply.

## Rules
- Never run git commands. The user manages git.
- Call the talk "Frugal AI", never "AI for Good" (the author dislikes that title).
- Never invent a benchmark number. A number exists only if a script produced it on a named device. Say
  "pending" otherwise.
- Every factual claim in `docs/` has an entry in `docs/sources.md` or is tagged "to verify". Do not cite
  low-tier journals, shopping links or AI-generated summaries as sources.
- Health content: decision support only, never diagnosis. Follow `docs/safety.md`.
- No em dashes in files. ASCII-safe console output.
- Python via conda: the author's env is `genai` (the one every measurement and test used); `code/environment.yml` (name
  `frugalai`) is for a fresh machine only. No pip or venv for the project env.
- Offline first. No feature may need a cloud call at runtime. The one opt-in exception is inglish audio.
- `docs/awesome.md` entries must meet its criteria (free to use and open to all, downloadable model weights, no
  per-token charges, hardware stated) and keep the exact two-line shape. Run `python _scripts/check_awesome.py` after any edit.
  Never list something you have not read; set `Verified` to the date you checked it. Maintainer notes: `docs/maintaining-awesome.md`.
- TODO files are terse: open actions only, no dated logs, no done lists. Results live in each project's README.
- Diagrams (deck, cheat sheet, EPUB, book): grey only, no hatch or dotted fill patterns, ever. Carry meaning with labels,
  plain grey fills, a thick border or a dashed border. After drawing, look at every diagram for text that overflows or
  overlaps a box, an arrow or another label, and fix it. The deck and book copies of a shared image must be the same file.
- Keep this repo public-safe: no names, emails or machine paths of the author in tracked files, except the author's name in `admin/` (promotion kit).

## Layout
- Top level: `README.md`, `CONTRIBUTING.md`, `LICENSE`, `CITATION.cff`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/`, this file. There is no `TODO.md` while nothing is open; add one only for an open action.
- `docs/`: concepts, landscape, sources, safety, token frugality, the Pi kit, fine-tuning on CPU, `ideas.md` (the one project-ideas list) and `awesome.md` (the awesome list).
- `admin/`: the public promotion kit for the book and the talk (cover, QR codes, blurb, post drafts). Public information only: no book chapter text (the book is in KDP Select). The author's name may appear here and nowhere else.
- `code/`: everything that runs. Each project is a self-contained folder (code, data, tests, README, and a TODO only while an action is open): `agri-slm` (farmer query reader, the first vertical small model), `wiki-rag`, `quantum-wiki`, `finetune-slm`, `workflow-agent`, `voice-form`, `gesture-switch` (camera and Pi 3, stub), `doc-ai` (local OCR and document understanding, requirements only), `dhir-server` (Dhir 2B with ZenteiQ's llama-server, which LM Studio cannot load: recipe and answer check, no server code) and `inglish` (technical English to Indian-language translation and podcasts, kept here for its social and Indian-language angle; the base for the planned Dhir language model work beside `dhir-server`; it takes a local model from its `config.yaml`, online audio is opt-in and off by default, and `src/conftest.py` puts `src/` on the path so its tests run from the repo root), and `photo-form` (a photograph of a printed bill or form to a checked record; unfinished: only text lines to fields is tested, and reading a picture has not been run). Copy `code/_template/` for a new one.
- `code/common/`: `frugalai_common/` (chat kinds in `chat.py`, embedding kinds in `embedder.py`, LangChain embedding cache in `embed.py`, offline guard in `netguard.py`, machine panel in `machine.py`, benchmark runner, demo helpers), `benchmarks/` (method and results), `devices/` (per-device setup). A project's own `llm.py` and `embed.py` only bind these to its URL and model ids.
- `_scripts/`: repo tools (AWESOME and link checkers, demo recorder `record_demo.py`).
- `LaTeX/` is **private and gitignored** (never add or link it in public files; the E: mirror is its backup). `LaTeX/docs/` holds the Notes and plans, `LaTeX/book/` the book (rules in its `README.md`; it is live as a Kindle ebook since 2026-12-20, so while it is in KDP Select keep its chapter text out of this public repo; the manuscript to edit is `LaTeX/docs/FrugalAI_Manuscript_v2.md`, the V1 manuscript is frozen; plans and source digests sit in `LaTeX/docs/plans/`), `LaTeX/seminar/` the deck "Frugal AI: Small Is Beautiful": drivers `Main_Seminar_AI_Frugal_{Presentation,CheatSheet}.tex`, content file `seminar_ai_frugal_content.tex` (the one place for part order), `ai_frugal_*.tex` topic files, `make_frugal.bat` (`texify -cp --pdf`), `_scripts/make_charts.py`; open deck actions are in `LaTeX/TODO.md`. The templates, `about_me`, `thanks` and their images are copies from TeachingDataScience, so apply a template fix in both places. Deliver each rebuilt PDF to the ToPrint folder only (not `Publications/Presentations`); keep no PDF in `LaTeX/`. In the talk deck, `ai_frugal_demo.tex` holds only the shared demo setup; each project file (`ai_frugal_proj_voice`, `ai_frugal_proj_wiki`) is self-contained, with its theory followed by its screenshots. The deck carries no video links.

## Project shape
One core class per package does the work and never imports a UI. `config.yaml` in the project folder holds the choices, with the language model as `http`, `llama_cpp` (a GGUF inside the program) or `fake` through `frugalai_common.chat.make_chat`. `code/models.json` names the model and server for the shared roles `answering`, `reasoning` and `embedding` (read by `frugalai_common.models`; a `models.json` in a project folder or the file named by `FRUGALAI_MODELS` replaces it, a role set there wins over `config.yaml`, and environment variables win over both). The pages only draw and call the core. Demo pages: one Streamlit `app.py` in each of voice-form, quantum-wiki, wiki-rag, workflow-agent and finetune-slm. Run it from the project folder with `conda run -n genai streamlit run app.py`. Each calls `frugalai_common.demo.install_guard()` first.

Checks: `python -m pytest code -q` (all tests) and `python _scripts/check_links.py`.

## Caveats that stay
- The question and case sets of `finetune-slm`, `wiki-rag`, `workflow-agent` and `voice-form` were drafted by Claude and not reviewed by the author. The `quantum-wiki` sets (and so the demo's questions) were drafted by Claude and reviewed by the author.
- No benchmark number exists for the old Dell, a Raspberry Pi or a power meter. Figures tagged "to verify" or "not confirmed" in `docs/` are unverified.
- The legal position for clinical decision-support software in India has not been checked (`docs/safety.md`).

## Related
General machine learning, deep learning and vision teaching code lives in `TeachingDataScience/Code/`, not here.

## Working style
Plan first, one package at a time, check the destination before writing, list the result afterwards.
