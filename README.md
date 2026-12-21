# FrugalAI

> Small is beautiful: useful AI on the hardware people already have.

Working AI applications and the evidence behind them. Each one runs on a plain laptop with no good GPU, with no internet at
run time. The aim is real problems of rural India and of people with the least access, and to make it cheap for students
and small startups to build many more. Every number in this repo has a device, a version and a date, or says "pending".

![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue)
![Python 3.10 or newer](https://img.shields.io/badge/python-3.10%2B-blue)
![Runs offline](https://img.shields.io/badge/runs-offline-brightgreen)
![Hardware: CPU only](https://img.shields.io/badge/hardware-CPU%20only-lightgrey)
![Book: Kindle ebook](https://img.shields.io/badge/book-Kindle%20ebook-orange)

[The book](#the-book) | [Try it in two minutes](#try-it-in-two-minutes) | [Projects](#run-a-full-demo) | [What runs where](#what-runs-where) | [Reading list](docs/awesome.md) | [Project ideas](docs/ideas.md) | [Share it](admin/README.md)

## See it run

Each demo runs on a laptop CPU with no internet.

| Ask your own notes (wiki-rag) | Ask a syllabus PDF, with page numbers (quantum-wiki) |
|---|---|
| ![Offline wiki question answering with the passages it used](code/wiki-rag/media/frugal_wikirag.gif)<br>*Image file: code/wiki-rag/media/frugal_wikirag.gif* | ![Answers with page numbers over a syllabus PDF](code/quantum-wiki/media/frugal_quantumwiki.gif)<br>*Image file: code/quantum-wiki/media/frugal_quantumwiki.gif* |
| **Speak a form in Marathi or Hindi (voice-form)** | **Fine-tune a small model on a CPU (finetune-slm)** |
| ![Marathi speech in, a checked form out](code/voice-form/media/frugal_voiceform.gif)<br>*Image file: code/voice-form/media/frugal_voiceform.gif* | ![LoRA fine-tuning of a small model on a laptop CPU](code/finetune-slm/media/frugal_finetuneslm.gif)<br>*Image file: code/finetune-slm/media/frugal_finetuneslm.gif* |

## Who is this for

- **Students:** learn how small models, retrieval and fine-tuning work, on the laptop you already own.
- **Small startups and workshops:** copy a project, change the data, and ship something that needs no cloud bill.
- **NGOs and field teams in India:** voice in Marathi or Hindi, offline, with the person confirming every value.
- **Teachers:** every project has tests, a status line and a measured result, so it works as a lab exercise.

Start in three steps: run the two-minute example below, open a project README, then pick an idea from
[docs/ideas.md](docs/ideas.md) and send a pull request ([CONTRIBUTING.md](CONTRIBUTING.md)).

## The book

*Frugal AI: Small Is Beautiful. Artificial Intelligence for the Rest of Us.* is a Kindle ebook (ebook only, no paperback)
that tells the story behind this repo: what is the smallest thing that does the job, on the machine you already have.
The code and measurements here are the open companion to it.

- Amazon.com (global): <https://www.amazon.com/dp/B0HWZPH9N1>
- Amazon.in (India): <https://www.amazon.in/dp/B0HWZPH9N1>

To share the book or the talk, the cover, QR codes, blurb and post drafts are in [admin/](admin/README.md). The reading
list of frugal AI efforts is [docs/awesome.md](docs/awesome.md), and project ideas are in [docs/ideas.md](docs/ideas.md).

## Try it in two minutes

No GPU, no model and no internet needed. You need Python 3.10 or newer and git.

```bash
git clone https://github.com/yogeshhk/FrugalAI.git
cd FrugalAI
python -m venv .venv                    # Windows: .venv\Scripts\activate    macOS or Linux: source .venv/bin/activate
pip install -e code/common pytest
cd code/wiki-rag
python -m wikirag index sample_wiki
python -m wikirag search sample_wiki "Which coach and seat is my train ticket for?"
```

The search prints the matching note passage. To check your setup run `python -m pytest code/common code/wiki-rag -q` from the
repo root; every test is offline.

## Run a full demo

Each language project has a small web page (`app.py`) that runs on your laptop and refuses every connection that is not to
your own machine. The pages need a local model server:

1. Install [LM Studio](https://lmstudio.ai) (or [Ollama](https://ollama.com)), load **Qwen3 1.7B** (Q4_K_M) and, for the
   retrieval projects, **nomic-embed-text-v1.5**, and start its local server on port 1234.
2. Create the environment once. With conda: `conda env create -f code/environment.yml` (from the repo root) then `conda activate frugalai`. This file is not yet built from scratch (the measurements ran in a Python 3.10 environment), so
   tell us if a version fails. It is large (PyTorch, Docling, speech models); a project's own
   `environment.yml` or `requirements.txt` (in its own folder) installs only what that project needs.
3. From the project folder, run `streamlit run app.py`.

| Project | What it does | Models | Status |
|---|---|---|---|
| [code/wiki-rag/](code/wiki-rag/) | Ask questions of a folder of notes, with the passages it used (hand-built BM25, own evaluation) | Qwen3 1.7B; embeddings optional | built; retrieval measured |
| [code/quantum-wiki/](code/quantum-wiki/) | Answers with page numbers over a course syllabus PDF whose answers sit in tables (Docling, LangChain) | Qwen3 1.7B, nomic-embed | built; measured on one machine |
| [code/voice-form/](code/voice-form/) | Speak a form in Marathi or Hindi (health visit, enumeration, service ticket); plain-code numbers and dates, a small model that must quote its evidence, confirm before save | Qwen3 1.7B; Dhir 2B optional; IndicConformer speech model | built; extraction measured on script text |
| [code/workflow-agent/](code/workflow-agent/) | A LangGraph intake workflow with parallel checks, a draft step and a repair loop, plus a small helpline demo | Qwen3 1.7B, nomic-embed | built; first measurements |
| [code/finetune-slm/](code/finetune-slm/) | LoRA fine-tuning of small models on a CPU: a 135M intent router and a Marathi question-answering study | none served (trains locally) | built; measured, one seed |
| [code/doc-ai/](code/doc-ai/) | Local OCR and document understanding for Indian-language documents | to be chosen | requirements only |

Target devices: an old laptop (CPU only, 8 GB RAM, no GPU), a Raspberry Pi 3 and an old Android phone. No benchmark
exists yet for any of them, and the author's own phones did not run the apps.

The former AIOOLL repo (AI on an old Linux laptop) is merged here: its RAG, agent and local-inference modules were
folded into wiki-rag (add a document while running), workflow-agent (research and code-review agents) and
`code/common` (the benchmark leaderboard); its classical ML, CPU deep learning and classical vision projects are
general teaching code and moved to the `Code/` folder of
[Teaching Data Science](https://github.com/yogeshhk/TeachingDataScience). Two more folders are recipes, not finished apps:
[code/dhir-server/](code/dhir-server/) (how to run the Indian model Dhir 2B from its GGUF file with llama-server, which
LM Studio cannot load) and [code/gesture-switch/](code/gesture-switch/) (a hand-gesture board for people who cannot
speak or type, for a Raspberry Pi 3; a stub so far). [code/inglish/](code/inglish/) came in from an earlier standalone
repo and keeps its own setup for now (technical English to Hindi and Marathi translation that keeps the technical
terms, plus podcast generation; the base for the planned Dhir language model work). Each project's README has its
own run steps, limits and measured numbers. A new project starts from [code/_template/](code/_template/).

![The voice-form page: Marathi speech in, a checked form out](docs/images/frugal_voice_filled.png)
*Image file: docs/images/frugal_voice_filled.png*

## What runs where

Numbers appear here only after they are measured and recorded under `code/common/benchmarks/results/`. Method:
[METHODOLOGY.md](code/common/benchmarks/METHODOLOGY.md).

| Device | Model (quantisation) | Decode tokens/s | Peak RAM | Date | Notes |
|--------|----------------------|-----------------|----------|------|-------|
| Main PC, Windows, 10 cores, 16 GB (development machine, not a frugal-tier device), CPU only | Qwen3 1.7B (Q4_K_M) via LM Studio | 20.3 median (17.7 to 22.4, n=15) | 2.1 GB (engine only, 2068 MB) | 2026-10-19 | thinking mode on; GPU offload off; only this model loaded |
| Main PC, same, CPU only | Gemma 2 2B (Q5_K_M) via LM Studio | 10.9 median (4.9 to 11.8, n=15) | 3.4 GB (engine only, 3379 MB) | 2026-10-19 | GPU offload off; only this model loaded; the 4.9 minimum is one slow run |
| Main PC, same, GPU-assisted | Qwen3 1.7B (Q4_K_M) via LM Studio | 54.0 median (43.3 to 57.2, n=15) | 2.0 GB (engine only, 1958 MB) | 2026-10-19 | thinking mode on; GeForce MX570 (2 GB) used by LM Studio; only this model loaded |
| Main PC, same, GPU-assisted | Gemma 2 2B (Q5_K_M) via LM Studio | 12.2 median (9.6 to 13.8, n=15) | 2.9 GB (engine only, 2944 MB) | 2026-10-19 | GeForce MX570 (2 GB) used by LM Studio, model only partly fits, so the gain over CPU is small |
| Old Dell laptop (CPU only) | pending | pending | pending | pending | not measured |
| Raspberry Pi 3 Model B (vision, owned) | pending | pending | pending | pending | gesture-switch not yet run on it |

## The ideas behind it

1. **Edge first.** The model part must work on a CPU-only laptop and, where the job allows, on a Raspberry Pi or a microcontroller.
2. **Offline always.** No cloud call at run time; the data stays on the device.
3. **Specific, not generic.** One narrow job for one set of people. Narrow apps need smaller models.
4. **Social problems first.** Farming, health support, schools, village offices, accessibility, small workshops: "who is this for, and what does it replace?"
5. **Use the lowest rung that solves the problem:** rules, then classical ML, then small vision or speech, then a small language model with retrieval.
6. **Measure before claiming.** If no script produced a number, it says "pending".

Why frugal AI suits India, with sources: [docs/landscape.md](docs/landscape.md). Concepts: [docs/concepts.md](docs/concepts.md).
Where small models fall short: [docs/limits.md](docs/limits.md). Safety rules for health recipes: [docs/safety.md](docs/safety.md). The Raspberry Pi kit:
[docs/hardware-kit.md](docs/hardware-kit.md). Token cost and energy: [docs/token_frugality.md](docs/token_frugality.md).
Fine-tuning on a CPU: [docs/finetuning-on-cpu.md](docs/finetuning-on-cpu.md).

## Contribute

Students, startups and practitioners are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) says how to add a project, a measurement,
an entry to [docs/awesome.md](docs/awesome.md) (a list of frugal AI efforts by platform) or a fix, and [docs/ideas.md](docs/ideas.md) lists what to build
next. Please read the [code of conduct](CODE_OF_CONDUCT.md); to report a security problem see [SECURITY.md](SECURITY.md).

## Related work

- The former AIOOLL repo (AI on an old Linux laptop, a learning toolkit) is merged here: see the agents in
  [code/workflow-agent/wfagent/agents.py](code/workflow-agent/wfagent/agents.py), the RAG pieces in
  [code/wiki-rag/](code/wiki-rag/) and the leaderboard in
  [code/common/frugalai_common/leaderboard.py](code/common/frugalai_common/leaderboard.py). Its classical ML, CPU deep
  learning and classical vision projects are in the `Code/` folder of Teaching Data Science.
- [Teaching Data Science](https://github.com/yogeshhk/TeachingDataScience): the sister repo of AI and ML course material.

## Licence

MIT, see [LICENSE](LICENSE). To cite, see [CITATION.cff](CITATION.cff).
