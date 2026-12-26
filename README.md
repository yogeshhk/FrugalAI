# FrugalAI

**Small models for Indian languages, on your own laptop.**

![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue)
![Python 3.10 or newer](https://img.shields.io/badge/python-3.10%2B-blue)
![Hardware: CPU only](https://img.shields.io/badge/hardware-CPU%20only-lightgrey)

> **Parked (December 2026).** No new work for now. It restarts when a startup or internship idea needs it: if you have
> one, open an issue. What is here stays usable, and each project's README says what was measured and what was not.

Social applications, and the engineering of smaller models behind them: retrieval (RAG), supervised fine-tuning and
other modalities, especially voice. Mainly for social entrepreneurship: helping startups and students with ideas that
matter for India.

For students, small startups, teachers and field teams who want AI that stays private and needs no cloud bill. The
direction: narrow, private, Indian-language models built from small open-weight bases, with fine-tuning and retrieval, one
vertical at a time, agriculture first. Every number here has a device and a date, or says "pending".

| Ask your own notes ([wiki-rag](code/wiki-rag/)) | Fine-tune a small model on a CPU ([finetune-slm](code/finetune-slm/)) |
|---|---|
| ![Offline wiki question answering with the passages it used](code/wiki-rag/media/frugal_wikirag.gif)<br>*Image file: code/wiki-rag/media/frugal_wikirag.gif* | ![LoRA fine-tuning of a small model on a laptop CPU](code/finetune-slm/media/frugal_finetuneslm.gif)<br>*Image file: code/finetune-slm/media/frugal_finetuneslm.gif* |

## Try it

You need git and conda. The lines are for PowerShell (on Windows, the Anaconda PowerShell Prompt).

**1. No model.** Ask the farmer-query reader a question in Marathi. No GPU and no model needed.

```powershell
git clone https://github.com/yogeshhk/FrugalAI.git
Set-Location FrugalAI
conda env create -f code/agri-slm/environment.yml
conda activate frugalai-agri-slm
Set-Location code/agri-slm
python -m agrislm ask "कापूस पिकाचा आजचा बाजारभाव काय आहे?"
```

The question means "What is today's market price for cotton?". The first two lines of the answer are:

```text
{"topic": "price", "crop": "cotton", "urgent": false, "asks_dose": false, "source": "rules"}
search the official documents for price
```

Then comes a passage from a made-up sample note, in Marathi: "Check today's market price on the board or at the office
of the nearest market committee. The price changes every day." The program gives no farm advice.

**2. A real small model.** First index and search a folder of sample notes, still with no model, from `code/agri-slm`
where step 1 left you:

```powershell
Set-Location ../wiki-rag
conda env create -f environment.yml
conda activate frugalai-wiki-rag
python -m wikirag index sample_wiki
python -m wikirag search sample_wiki "mango watering"
```

Then install [LM Studio](https://lmstudio.ai), download the model `qwen/qwen3-1.7b` in it, load it, start the local
server (port 1234) and ask:

```powershell
python -m wikirag ask sample_wiki "Which coach and seat is my train ticket for?" --model qwen/qwen3-1.7b --no-think
```

It prints the answer and the note it came from (`travel.md`). The model runs on your machine.

**More.** Several projects have a Streamlit page. Create the project's environment from its folder, follow its README
(most pages need the local model server), then run `streamlit run app.py` there. Models are downloaded once; after
that the demos run without internet. One exception: the podcast audio step in [inglish](code/inglish/) can use an online voice
service; it is off by default.

## Choosing models

[`code/models.json`](code/models.json) names the model and server for three roles: `answering`, `reasoning` and
`embedding`. Edit it and rerun to try a project with another model. A `models.json` inside a project folder, or a file
named by `FRUGALAI_MODELS`, is used instead of the shared one. A role set there wins over the project's `config.yaml`
(sections that run a fake or a GGUF file in the program are left alone); a project's environment variables win over
both. Not covered: the base models that finetune-slm and agri-slm fine-tune, and the speech models of voice-form.

A small reasoning check in Marathi and Hindi, on whichever model the `reasoning` role names:
`python benchmarks/indic_reasoning/run.py --tag <name>` from `code/common`.

## Projects

| Project | What it does | Status |
|---|---|---|
| [agri-slm](code/agri-slm/) | Read a farmer's short query in Marathi or Hindi: topic, crop, urgency; dose questions go to a person | measured on synthetic queries only: keyword baseline, a prompted model and a fine-tuned 270M model |
| [finetune-slm](code/finetune-slm/) | LoRA fine-tuning on a CPU: an intent router and a Marathi question-answering study | measured, one seed, one machine |
| [wiki-rag](code/wiki-rag/) | Answers from a folder of notes, with the passages used | retrieval measured |
| [quantum-wiki](code/quantum-wiki/) | Answers with page numbers from a syllabus PDF with tables | measured on one machine |
| [voice-form](code/voice-form/) | Speak a form in Marathi or Hindi, confirm before saving; in Marathi it asks for what is missing, one question at a time | extraction measured on script text only |
| [photo-form](code/photo-form/) | A photograph of a printed bill or form to a checked record | unfinished: only text lines to fields is tested; reading a picture not run |
| [workflow-agent](code/workflow-agent/) | A small model inside a fixed workflow with checks and repair | first measurements |
| [inglish](code/inglish/) | Technical English to Hindi and Marathi, keeping the technical terms, translated by a local model | see its README |
| [dhir-server](code/dhir-server/) | Run the Indian model Dhir 2B with its own llama-server | recipe, measured |
| [doc-ai](code/doc-ai/) | OCR and understanding of Indian-language documents | requirements only |
| [gesture-switch](code/gesture-switch/) | Hand-gesture board for people who cannot speak or type, for a Raspberry Pi 3 | stub |

A new project starts from [code/_template/](code/_template/).

## What runs where

Measured with the method in [METHODOLOGY.md](code/common/benchmarks/METHODOLOGY.md); raw files in
`code/common/benchmarks/results/`.

| Device | Model (quantisation) | Decode tokens/s | Peak RAM | Date | Notes |
|--------|----------------------|-----------------|----------|------|-------|
| Main PC, Windows, 10 cores, 16 GB (development machine, not a frugal-tier device), CPU only | Qwen3 1.7B (Q4_K_M) via LM Studio | 20.3 median (17.7 to 22.4, n=15) | 2.1 GB (engine only, 2068 MB) | 2026-10-19 | thinking mode on; GPU offload off; only this model loaded |
| Main PC, same, CPU only | Gemma 2 2B (Q5_K_M) via LM Studio | 10.9 median (4.9 to 11.8, n=15) | 3.4 GB (engine only, 3379 MB) | 2026-10-19 | GPU offload off; only this model loaded; the 4.9 minimum is one slow run |
| Main PC, same, GPU-assisted | Qwen3 1.7B (Q4_K_M) via LM Studio | 54.0 median (43.3 to 57.2, n=15) | 2.0 GB (engine only, 1958 MB) | 2026-10-19 | thinking mode on; GeForce MX570 (2 GB) used by LM Studio; only this model loaded |
| Main PC, same, GPU-assisted | Gemma 2 2B (Q5_K_M) via LM Studio | 12.2 median (9.6 to 13.8, n=15) | 2.9 GB (engine only, 2944 MB) | 2026-10-19 | GeForce MX570 (2 GB) used by LM Studio, model only partly fits, so the gain over CPU is small |
| Old Dell laptop (CPU only) | pending | pending | pending | pending | not measured |
| Raspberry Pi 3 Model B (vision, owned) | pending | pending | pending | pending | gesture-switch not yet run on it |

## Go further

- Build something: [project ideas](docs/ideas.md), then [CONTRIBUTING.md](CONTRIBUTING.md).
- Read: [fine-tuning on a CPU](docs/finetuning-on-cpu.md), [concepts and limits](docs/concepts.md),
  [token cost and energy](docs/token_frugality.md), [safety rules](docs/safety.md), [why India](docs/landscape.md),
  [the Raspberry Pi kit](docs/hardware-kit.md).
- Explore: [Awesome Frugal AI](docs/awesome.md), a short list of efforts that run on hardware people already have.
- The book, *Frugal AI: Small Is Beautiful* (Kindle ebook): [amazon.com](https://www.amazon.com/dp/B0HWZPH9N1),
  [amazon.in](https://www.amazon.in/dp/B0HWZPH9N1). To share it, see [admin/](admin/README.md).

[Code of conduct](CODE_OF_CONDUCT.md) | [Security](SECURITY.md) | [MIT licence](LICENSE) | [Cite](CITATION.cff)
