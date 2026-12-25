# Project ideas

The one list of what could be built next, for a student, an intern or a startup with an idea that matters for India,
voice included. Nothing here is a measurement. Each idea
is sized for one person, one laptop and no cloud. Copy [code/_template/](../code/_template/) to start; the rules are in
[CONTRIBUTING.md](../CONTRIBUTING.md). Open an issue before you begin, so two people do not build the same thing.

Rules for every idea: offline at run time; a number is reported only if a script produced it on a named device (else
"pending"); keep a test set that training and tuning never saw; datasets are downloaded by you, never committed, and
their licence text goes into the project README; health and farm ideas follow [safety.md](safety.md); camera projects
store counts, never frames.

Size: S about a week, M a few weeks, L a term. Licence notes on datasets were checked on 2026-10-28; recheck before use.

## Vertical small models (the main direction)

One narrow job, one language, one group of users: retrieval for facts, a small adapter for the task.

| Idea | Size | Start from, and what it needs |
|---|---|---|
| Farmer query reader: prompt a small model, then fine-tune one, against the keyword baseline | M | [agri-slm](../code/agri-slm/) |
| Real farmer-query test set in Marathi or Hindi, written or checked by native speakers | M | [agri-slm](../code/agri-slm/); read the licence, remove personal data |
| Tuned model that reads retrieved passages, against retrieval alone | M | [finetune-slm](../code/finetune-slm/) |
| Marathi question answering on another text or language you have the right to use: which base models pass the gate | L | [finetune-slm](../code/finetune-slm/) |
| Your own narrow router or field classifier (support mail, office requests), with a leakage test | M | [finetune-slm](../code/finetune-slm/) |
| Health data entry: fine-tune the field-extraction step and compare with prompting. No advice | M | [voice-form](../code/voice-form/); synthetic data |
| Government scheme or office lookup over public documents, with the source shown | M | [wiki-rag](../code/wiki-rag/) |
| One pipeline where a vertical is a configuration profile: data, gate, train, evaluate, export to GGUF | L | [finetune-slm](../code/finetune-slm/) |
| Finish the fine-tuning study: more seeds, the prompted Qwen3 comparison row, speed and memory on a smaller machine | S | [finetune-slm](../code/finetune-slm/) |
| LoRA rank and target modules: trainable parameters, time and score on the same data | S | [finetune-slm](../code/finetune-slm/) |

## Retrieval and serving

| Idea | Size | Start from, and what it needs |
|---|---|---|
| Hindi and Marathi retrieval: stemmer or character n-grams for Devanagari, scored on your own questions | M | [wiki-rag](../code/wiki-rag/), [quantum-wiki](../code/quantum-wiki/) |
| Offline question answering over a non-health corpus with a 200-item question set | M | Wikipedia dump text is CC BY-SA 4.0 and GFDL, keep attribution ([S52](sources.md#s52)) |
| Table-aware and code-aware chunking, compared on the harder evaluation | M | [wiki-rag](../code/wiki-rag/) |
| A script that checks every quoted passage exists in the retrieved chunks | M | [wiki-rag](../code/wiki-rag/) |
| Another structured PDF (rulebook, scheme document): parse, cards, plain code for exact questions | M | [quantum-wiki](../code/quantum-wiki/) |
| Test the Ollama backend against a live server | S | [wiki-rag](../code/wiki-rag/) |
| Model cascade: easy questions to a very small model, hard ones to a larger one | M | Idea source not verified |
| Plain script, LangGraph graph and one big prompt on the same task: calls, tokens, time | M | [workflow-agent](../code/workflow-agent/) |
| A new fixed workflow with code checks, a capped repair loop and a human confirm step | M | [workflow-agent](../code/workflow-agent/) |
| Dhir 2B helpers: a tool round-trip wrapper with tests; a small proxy for output caps | S | [dhir-server](../code/dhir-server/) |

## Voice and Indian languages

| Idea | Size | Start from, and what it needs |
|---|---|---|
| Real recordings and a real error rate, with consent; audio stays out of the repo | M | [voice-form](../code/voice-form/); the most useful one here |
| Speech recognition on CPU: word error rate, speed and RAM across speech models | M | Common Voice has Marathi and Hindi; read its terms |
| New forms as YAML only (attendance, grievance desk, stock count) | S | [voice-form](../code/voice-form/) |
| Another language: numerals, dates and option words for Kannada, Tamil, Telugu or Gujarati | M | [voice-form](../code/voice-form/) |
| A local sink for confirmed records, still refusing unconfirmed ones; an accessibility trial with a real form filler | M | [voice-form](../code/voice-form/) |
| Speech or typed entry on a phone or a Pi: which models fit | L | [voice-form](../code/voice-form/) |
| Marathi and Hindi small-model leaderboard: which small model works for which job | M | FLORES-200, CC BY-SA 4.0 ([S47](sources.md#s47)); IndicXNLI is non-commercial research only ([arXiv 2204.08776](https://arxiv.org/abs/2204.08776)) |
| Dhir 2B against Qwen3 1.7B and Gemma 2 2B on the same lines | S | [dhir-server](../code/dhir-server/) |
| Modi script recognition: classical baseline and a tiny CNN | L | MODI-HChar: research use only, no redistribution ([S51](sources.md#s51)) |

## Vision, sensors and the Pi

Kit and setup: [hardware-kit.md](hardware-kit.md). The Pi recipe: [PI_RECIPE.md](../code/gesture-switch/PI_RECIPE.md).

| Idea | Size | Start from, and what it needs |
|---|---|---|
| Gesture switch on real hardware: speed log, per-gesture results, the labels a user needs, LED or buzzer output | M | [gesture-switch](../code/gesture-switch/), webcam, Pi 3 |
| People counter for a waiting room or classroom ventilation (counts only, with DHT11) | M | Pi 3, USB camera |
| Cold-chain or storage temperature watch | S | Pi 3 or Blue Pill, DHT11; simulated data first |
| Plant-leaf disease: frozen encoder plus a linear probe, tested on real field photos | S | PlantVillage copies differ in licence ([S50](sources.md#s50)) |
| Surface-defect inspection on CPU: frozen encoder against a small CNN | M | MVTec AD is CC BY-NC-SA 4.0; NEU-DET is research only ([S53](sources.md#s53)) |
| Bearing fault diagnosis: hand-made features against a small 1D CNN | S | CWRU data states no terms, ask before publishing ([S49](sources.md#s49)) |
| Frozen small encoder plus a small head, against prompting a small language model | M | [concepts.md](concepts.md#frozen-encoder-plus-small-head-probe) |

## Measurement and good first contributions

| Idea | Size | Needs |
|---|---|---|
| Measure your own device and add one results file | S | [METHODOLOGY.md](../code/common/benchmarks/METHODOLOGY.md) |
| Quantisation against quality: speed, memory and accuracy at several levels of one model | S | A small labelled set |
| Structured against prose prompts: tokens, latency, quality ([token_frugality.md](token_frugality.md)) | S | Any small labelled set |
| Energy per task in watt-hours, next to a quality score | M | A plug-in power meter |
| Read one project README as a stranger and fix every step that does not run | S | A clean machine |
| Add your effort to [Awesome Frugal AI](awesome.md) | S | `python _scripts/check_awesome.py` |
