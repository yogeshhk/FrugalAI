# Project: voice to form (Marathi, Hindi)

> Status: built: yes | measured: extraction on script text only (round 2 partial), a 3-recording pilot on real speech (too few to report as accuracy) | reviewed-by-author: no
> (the scripts were drafted by Claude) | needs LM Studio: yes for extraction runs and `fill`; the tests do not

A field worker speaks in Marathi or Hindi; a small pipeline fills a form, shows where each value came from,
asks for what is missing, and saves the record only after the worker confirms it and every required field is valid.
Speech-to-text, the normalising and the checks run on the laptop; the one language model runs in LM Studio (or
llama-server) on the same machine.

**What "offline" means here.** After a one-time model download (`python -m voiceform download`, needs internet), the
pipeline runs offline on a laptop CPU: no cloud call is made at run time. The offline guard (`frugalai_common/netguard.py`) covers
this Python process only; the ffmpeg child process that decodes audio is outside it (it is started with a local file
only). Phone-class hardware is a goal, not yet shown: nothing here has been run on a phone or a Raspberry Pi.

Why it matters: ASHA workers, booth-level officers and field technicians fill long forms on a phone, often in a
second language, often while standing. Speaking is faster than typing Devanagari, and a form filled from speech is a
structured record any database, CRM or API can take.

## Problem and scope
In: speech in Marathi or Hindi (the page offers only these two for speech; English is typed input only), and a form
defined in one YAML file.
Out: a checked record, a plain English request ("Create one 'Field service ticket' record. Customer name: ..."), the
follow-up questions for missing fields, and, after confirmation, local files for four sinks (form JSON, SQLite, a CRM
contact plus activity, an API payload that is written down and never sent).

| Step | Done by |
|------|---------|
| Speech to text | a speech model: Vosk, Whisper or IndicConformer (swappable) |
| Numbers, dates, phone, BP, options | plain code (`normalize.py`), tested |
| Which words are which field | the small model, which must quote the words each value came from |
| Types, ranges, "is the quote really in the transcript" | plain code (`record.py`) |
| Follow-up questions, English request | plain code, from the checked values |
| Saving | plain code, refused until a person confirms and every required field is valid |

Not in scope: advice of any kind. The ASHA form is data entry only (`docs/safety.md`): no diagnosis, no dosing, no
danger-sign logic. All three forms are simplified demonstrations, not official forms, and all data is synthetic.

## Forms
| Form | File | Notes |
|------|------|-------|
| ASHA home visit (antenatal), simplified | `forms/asha_anc_visit.yaml` | data entry only |
| Electoral roll enumeration (SIR-style), simplified | `forms/sir_enumeration.yaml` | EPIC pattern to verify |
| Field service ticket | `forms/service_ticket.yaml` | CRM style |

A new form is a new YAML file: fields with a type (`text`, `int`, `float`, `date`, `enum`, `bool`, `phone`, `bp`,
`pattern`), an English label plus `label_mr` and `label_hi`, a range or options with spoken synonyms.

## Models and runtimes
| Role | Model | Size | Licence | Status |
|------|-------|------|---------|--------|
| Speech, Hindi | [Vosk small Hindi 0.22](https://alphacephei.com/vosk/models) | 42 MB download | Apache-2.0 | downloaded |
| Speech, Hindi and Marathi | [openai/whisper-base](https://huggingface.co/openai/whisper-base) | 74M parameters | Apache-2.0 | downloaded |
| Speech, Marathi | [vittai23/whisper-small-marathi](https://huggingface.co/vittai23/whisper-small-marathi) | 244M parameters | Apache-2.0 (card) | downloaded; a community fine-tune with few downloads, card not yet checked in detail |
| Speech, Hindi | [vasista22/whisper-hindi-small](https://huggingface.co/vasista22/whisper-hindi-small) | 244M parameters | Apache-2.0 (card) | downloaded |
| Speech, 22 languages | [ai4bharat/indic-conformer-600m-multilingual](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual) | 600M parameters | MIT | gated: accept the terms on the model page, then `python -m voiceform download --only indicconformer` (about 2.6 GB, 398 files in `assets/`; loads on CPU (load time pending) and runs in the PC's Python only, not in LM Studio; no accuracy number yet) |
| Language | Qwen3 1.7B (Q4_K_M) and Gemma 2 2B (Q5_K_M as loaded on 2026-10-26; earlier runs may have used Q4_K_M, not recorded) in LM Studio | 1.4 GB ([Ollama page](https://ollama.com/library/qwen3)) and about 1.7 GB (to verify) | Apache-2.0; Gemma terms ([S40](../../docs/sources.md#s40)); Gemma's card claims English only | already in LM Studio |
| Smoke-test voice only | facebook/mms-tts-mar, facebook/mms-tts-hin | 36M parameters each (to verify) | CC BY-NC 4.0 | downloaded; audio never committed, never reported as accuracy |

Sarvam's on-device stack (Sarvam Edge: Saaras speech recognition 294 MB, Bulbul text-to-speech 60 MB) would fit this
project well, but it is offered through a commercial partnership, not as downloadable weights, and Bulbul is a voice
for speaking, not for listening. It is a slot to fill if the weights become available
([Sarvam Edge page](https://www.sarvam.ai/products/edge), read 2026-10-24). No cloud API is used, by design.

## What is in here
| Path | What |
|------|------|
| `config.yaml` | the choices: speech model, route, language model (`http` server, `llama_cpp` GGUF inside the program, or `fake`), sinks, folders. `VOICEFORM_CONFIG` names another file |
| `voiceform/core.py` | `VoiceForm`, the one class the pages and the command line call: start, read or hear, rows, follow-ups, confirm and save |
| `app.py`, `app_flet.py` | the two demo pages, Streamlit and Flet; they only draw |
| `docs/refactor-report.md` | why the code is shaped this way, and what Android and a Raspberry Pi still need |
| `voiceform/config.py` | paths, model ids and hashes; reads `config.yaml` |
| `voiceform/schema.py` | loads the YAML forms |
| `voiceform/normalize.py` | Marathi and Hindi number words, digits, BP, phone, dates, yes/no, option synonyms |
| `voiceform/record.py` | typed values, range checks, evidence check, merging a correction, English request, follow-up questions |
| `voiceform/extract.py` | three routes: `rules` (no model), `direct` (model reads the transcript), `translate` (model translates to English first) |
| `voiceform/llm.py` | binds this project's server URL and model ids to the shared chat helpers (`frugalai_common.llm`: JSON-schema output with a regex fallback, counters, the scripted fake for tests) |
| `voiceform/asr.py` | speech backends behind one interface |
| `voiceform/pipeline.py` | speech or text to an unconfirmed record, inside the guard |
| `voiceform/sinks.py` | one small class per sink (form JSON, SQLite, CRM record, API payload), chosen in `config.yaml`; refuses an unconfirmed record, and a confirmed one with a required field missing or invalid |
| `voiceform/evaluate.py` | speech and extraction evaluation; `report` writes `results/RESULTS.md` |
| `voiceform/recording.py`, `smoke.py` | recording sheet and importer; machine-voice smoke audio |
| `eval/scripts/mr.yaml`, `hi.yaml` | 33 lines per language: 18 tune, 9 held-out, 6 free-speech cards, with gold values |
| `eval/RECORDING.md` | the sheet to read from when recording |
| `tests/` | offline tests (no model server, no download, no network) |

## Demo page
`conda run -n genai streamlit run app.py` from `code/voice-form`, with LM Studio serving Qwen3 1.7B. Speak into the
browser microphone, play one of your own sample recordings (`eval/audio/`, local only), or type. The page shows the
transcript, each field with the words it came from, the follow-up questions and the English request, and saves to
`outbox/` only after "Confirm and save", a button that stays disabled until every required field is filled and valid
(`sinks.send` checks the same and raises `InvalidRecord` otherwise). The side panel shows the machine (CPU, RAM, GPU), the Wi-Fi state and the
blocked-connection counter. Speech to text uses IndicConformer on the CPU.

The same page as a Flet window: `conda run -n genai python app_flet.py` from `code/voice-form` (flet 1.1.2 and
flet-desktop; the first Flet run on a machine downloads Flet's window program once into `~/.flet`). It offers the sample
recordings, typed input and a Record button (the `flet-audio-recorder` package; the author recorded and filled a form
with it on 2026-11-22; a second click-through on 2026-11-30 with LM Studio ran the speech step and the page without
error or crash, "Confirm and save" not exercised that time). Both pages call `voiceform.core.VoiceForm` and draw what it
returns, so either can be dropped without touching the rest. To run the language model inside the program instead of
LM Studio, set `llm.kind: llama_cpp` and `llm.gguf` in `config.yaml` (no server needed; this is the route a phone or a
Raspberry Pi would take). Both pages need `code/common` importable: installed (`-e ../common`) or on `PYTHONPATH`.

![The voice-form page after a Marathi sample recording](../../docs/images/frugal_voice_filled.png)
*Image file: ../../docs/images/frugal_voice_filled.png*

## Run it
From `code/voice-form`, in the `genai` conda environment (the one this project was built and tested in; `environment.yml` lists what it needs):
```
python -m voiceform download                      # once, needs internet; nothing else does
python -m voiceform fill --form service_ticket --lang mr --text "नाव हरी गावडे. गाव मोरगाव. ..."
python -m voiceform fill --form asha_anc_visit --lang hi --audio my_recording.m4a --asr whisper-small-hi
python -m voiceform sheet                         # writes eval/RECORDING.md
python -m voiceform import D:\path\to\recordings  # files named <id>_clean.m4a or <id>_noisy.m4a
python -m voiceform eval-asr --lang mr --asr whisper-small-mr
python -m voiceform eval-extract --lang mr --route direct --model qwen/qwen3-1.7b --set tune
python -m voiceform eval-extract --lang mr --route direct --transcripts asr_mr_whisper-small-mr_recordings
python -m voiceform report                        # writes results/RESULTS.md from all runs
```
LM Studio must be running with the model loaded. RAM per speech model is measured by `eval-asr` (see the results).

## Evaluation
- Extraction is measured on the script text first (condition `reference`: a perfect ear), then on real transcripts, so
  a wrong field can be blamed on the right step.
- Three systems on the same lines: the rules baseline, the model reading the transcript, the model reading an English
  translation. Two models: Qwen3 1.7B and Gemma 2 2B.
- Tune lines may be looked at while adjusting prompts and rules; held-out lines are run once at the end; the
  free-speech cards (your own words) are never looked at while tuning. Each set is reported apart.
- "To fix per utterance" counts what a worker would have to change: wrong, missed and invented values.
- Speech: word and character error rate after the same normalising on both sides, real-time factor, RAM.
- The scripts were drafted by Claude and are synthetic; the recordings are the author's voice only.

### Pilot on real speech

A 3-recording pilot (one speaker, 2026-11-06) is in `results/pilot_3_recordings_2026-11-06/`; three recordings are too
few to report as accuracy.

### Results so far: extraction on script text (round 2)

Every number below is on the **script text** (condition `reference`, a perfect ear). The free-speech cards and every
number on real speech are **not run**. All rows are round 2: the code after the fixes (`llm.py` sends `/no_think` for
Qwen model ids only), run on 2026-10-26 on the main PC through LM Studio, one run per row. "Tune" is 18 lines per
language, the lines the prompts and rules were adjusted on, so those numbers are optimistic. "Held-out" is 9 lines per
language, run once, not looked at while tuning; it is the fairer figure, but nine lines are few, so a difference of a
few points between two rows is within noise. "Field accuracy" is the share of gold values the pipeline got right,
"to fix" is what a worker would have to change per utterance (wrong, missed and invented values). The table is built
from `results/extract_*_reference.summary.json` (`python -m voiceform report` writes `results/RESULTS.md`); the round-1
files from before the fixes are in `results/v1_before_fixes/`.

| Language | Route | Model | Tune accuracy (18) | Held-out accuracy (9) | All 27 | To fix per utterance, held-out | Fully correct, held-out (of 9) | Seconds per line, held-out |
|----------|-------|-------|--------------------|-----------------------|--------|--------------------------------|--------------------------------|----------------------------|
| Hindi | rules, no model | none | 0.468 | 0.450 | 0.462 | 3.67 | 0 | 0.0 |
| Hindi | direct | Qwen3 1.7B | 0.919 | 0.950 | 0.929 | 0.44 | 5 | 10.2 |
| Hindi | direct | Gemma 2 2B | 0.984 | 0.933 | 0.967 | 0.44 | 6 | 57.2 |
| Hindi | direct | Dhir 2B (Q8_0, llama-server, round 3) | 0.968 | 0.967 | 0.967 | 0.33 | 7 | 22.5 |
| Hindi | translate first | Qwen3 1.7B | 0.516 | not run | n/a | n/a | n/a | n/a |
| Marathi | rules, no model | none | 0.480 | 0.443 | 0.468 | 3.78 | 0 | 0.0 |
| Marathi | direct | Qwen3 1.7B | 0.872 | 0.918 | 0.887 | 0.89 | 4 | 9.7 |
| Marathi | direct | Gemma 2 2B | 0.936 | 0.902 | 0.925 | 0.78 | 5 | 47.8 |
| Marathi | direct | Dhir 2B (Q8_0, llama-server, round 3) | 0.952 | 1.000 | 0.968 | 0.11 | 8 | 25.0 |
| Marathi | translate first | Qwen3 1.7B | 0.496 | not run | n/a | n/a | n/a | n/a |

What the table says:
- Letting the model read the transcript directly (`direct`) is far ahead of the rules baseline in both languages. The
  `translate first` route turns names and villages into English and scores about the same as rules alone on the tune
  set, so it was not run on the held-out set.
- Gemma 2 2B leads on the tune set by about six points in both languages. On the nine held-out lines Qwen3 1.7B is
  level or slightly ahead; with so few lines that is not a real difference. Over all 27 lines Gemma leads by 3.8 points
  in both languages.
- Qwen3 1.7B was about five times faster per line on the held-out run (about 10 s against about 50 s).
- Caveats: the PC was in use for other jobs (including LaTeX builds) during these runs, so seconds are indicative only
  (the tune timings are noisier: one Hindi `translate` line took 1,613 s, probably a stall); the GPU offload setting was
  not recorded; Gemma was loaded as Q5_K_M and Qwen as Q4_K_M, so the comparison is not like for like.
- The per-utterance tune files of six runs were overwritten by the held-out run; the tune summaries were restored from
  `results/round2_tune_log.txt` (the log is kept locally and is not in the repository; the note is in each summary's `meta`) and the recovered lines are in
  `results/*.tune_from_log.csv` (first three errors per line, ASCII only). A run over a subset of sets now writes to its
  own file name.

Default model: **Qwen3 1.7B** (`qwen/qwen3-1.7b`), chosen by the author on 2026-10-26. The earlier rule "the faster model
if within 3 points, else the more accurate" would have picked Gemma 2 2B (3.8 points ahead over all 27 lines in both
languages); the author chose Qwen for speed, since it was about five times faster per line and level with Gemma on the
nine held-out lines per language. Gemma 2 2B stays available with `--model gemma-2-2b-it`. Revisit the choice once
there are results on real speech.

**Dhir 2B as an alternative (measured 2026-11-19, round 3).** The model id `dhir-2b` is wired in: start `llama-server` as in
[`../dhir-server/README.md`](../dhir-server/README.md) (port 1236, `--alias dhir-2b`, `--jinja`), then run
`python -m voiceform eval-extract --lang mr --route direct --model dhir-2b`, or set `VOICEFORM_MODEL=dhir-2b`
before `streamlit run app.py`. `VOICEFORM_DHIR_URL` changes the address. The Qwen route is untouched and stays the default.
The Dhir rows above are our own runs on the same lines, tune and held-out, one run each, Q8_0 GGUF through ZenteiQ's
`llama-server` (not LM Studio), script text only (condition `reference`).
- Over all 27 lines Dhir is ahead of Qwen3 1.7B by about 8.1 points in Marathi (0.968 against 0.887) and 3.8 points in Hindi (0.967
  against 0.929), and level with or ahead of Gemma 2 2B (0.925 Marathi, 0.967 Hindi). On the nine held-out lines Dhir has the
  fewest fixes per utterance in both languages (Marathi 0.11, Hindi 0.33), but nine lines are few and the gaps are within noise.
- Speed: about 23 to 25 s per line, about 2.4 times slower than Qwen3 1.7B (about 10 s) and about 2 times faster than Gemma 2 2B
  (about 50 s). The engines differ (llama-server against LM Studio), and the PC was in use, so seconds are indicative only.
- Not like for like: Dhir ran in a later round, on a different engine and quantisation, and without the `/no_think` switch
  (Dhir has none). Invented values ("spurious", over the 27 lines): Dhir 5 in Marathi and 7 in Hindi, Qwen3 1.7B 6 and 6, Gemma 2 2B 1 and 1. For a form this is the dangerous error, because a wrong value looks like a right one until the person confirms it. In Hindi, Gemma is ahead of Dhir on fixes per utterance (0.26 against 0.48), on lines fully correct (21 against 17 of 27) and on invented values; accuracy is level (0.967). In Marathi, Dhir leads on accuracy and fixes (0.41 against 0.56) and is level on lines fully correct (19 against 18).
- The demo page was smoke-tested with `VOICEFORM_MODEL=dhir-2b` through Streamlit's test runner (typed Marathi sentence, no
  browser, no microphone): no error, the name, phone, village and problem filled, the sidebar names Dhir, 17.3 s for the
  form filling, 0 blocked and 2 local connections. Two of the author's own Marathi sample recordings (ASHA visit form) were
  also run through the page, speech to text then Dhir: the transcripts were right and so were the fields (name, age, village,
  weeks, blood pressure, weight; then name, age, village, phone, weeks, haemoglobin), with speech to text 1.7 to 4.0 s and form
  filling 28 to 32 s, 0 blocked connections. These timings are from two scripted sample recordings (one speaker, the author), on the
  main PC (Windows, 10 cores, 16 GB, CPU only; see the repository README), not measured on real field speech. The second run kept values from the first (the page treats a
  second recording as a follow-up), which is the page's design and not a model error. The browser microphone widget itself
  was not used; it hands the same audio to the same code.
- The demo page now uses **Dhir 2B for Marathi** (the author's choice of 2026-11-19, for its accuracy) and Qwen3 1.7B for
  Hindi. If the Dhir server is not running, the page falls back to Qwen3 and says so in the sidebar, so a clone without the
  custom llama-server still works; `VOICEFORM_MODEL=<id>` forces one model for every language. The command line is
  unchanged: `--model` decides, default Qwen3 1.7B (the author's speed choice of 2026-10-26). Dhir invents more values than
  Gemma (see above), so the confirm screen matters most on the Marathi path. Nothing is
  measured on real speech yet.

## Limits and safety
- One speaker (the author) and synthetic lines: the numbers say nothing about other accents, dialects or real field
  noise. A worker's own recordings would be the next step, with consent and local storage.
- Names and villages come out in the script the speech engine writes; a name mis-heard is a name mis-typed. The
  confirm screen is not optional.
- The Marathi and Hindi number tables were written from general knowledge; every miss on real speech becomes a test.
- Health: data entry only, see `docs/safety.md`. Recordings of a real patient must never enter this repo.
- Known crash, not reproduced: one of two scripted Flet runs died inside llama.cpp (`GGML_ASSERT(i1 >= 0 && i1 < ne1)`) on the first fill with the in-process GGUF route, and it was not seen again in four runs. `LlamaCppChat.chat` now takes a lock (overlapping calls are one possible cause, not confirmed). If it returns, try `n_ctx` 8192.
- If the Vosk model is ever re-downloaded, the first `python -m voiceform download --only vosk-small-hi` stops and prints the zip's SHA-256; check it, then paste it over `TO_PIN` in `voiceform/config.py`.

## Tests
`python -m pytest code/voice-form -q` from the repo root (offline; ffmpeg is needed for the audio round-trip test).

## Set up and extend
Environment: `environment.yml` here (conda, `frugalai-voice-form`, CPU torch, includes ffmpeg; without conda, `requirements.txt` and install ffmpeg yourself). Ideas for forks: see "Ideas to extend" below.

## Ideas to extend

Ideas for anyone who forks this repo. Pick one, open an issue so two people do not do the same, and send a pull
request. Rules for every idea: data entry only, no advice of any kind (`../../docs/safety.md`); all sample data is
synthetic; nothing leaves the machine. Never invent a number. See `../../CONTRIBUTING.md`.

Size: small is an evening, medium is a weekend, large is a few weekends.

### Real recordings and a real error rate (medium, the most valuable)
- Extraction is measured on script text only; a three-recording pilot is too small to report. Record the lines in `eval/RECORDING.md` with consent, run the evaluations in the README, and report word error rate and field accuracy per language and per speech model. Keep the audio out of the repo.
- Done when: a results file and a go or no-go statement for Marathi.

### A new form (small)
- A form is one YAML file: field types, English, Marathi and Hindi labels, ranges, spoken synonyms. Add a form for your own use (a visit register, a stock count) and test that the follow-up questions look right.

### Another language (medium)
- Add numerals, dates and option synonyms for Kannada, Tamil, Telugu or Gujarati in `normalize.py`, with tests, and try a speech model that covers it.

### Try other speech models (medium)
- The ASR layer is swappable. Add Sarvam Saaras if the weights become available, or another Indic model, and compare on the same recordings. Check the licence first and add it to `../../docs/sources.md`.

### Run on a Raspberry Pi or a phone (large)
- Which speech model and which language model fit in 1 GB or 2 GB RAM? Log load time, time per utterance and peak memory with a device label.
- Android proof of concept, typed text only (rules route, no speech, no model): use a separate conda env for flet-cli (it upgrades pillow and packaging). The first `flet build apk` downloads Flutter, JDK 17 and the Android SDK itself (size and admin rights unchecked). Adapt first: a packaging file with light dependencies only (the core imports only yaml and numpy at top level), copy `code/common` in (the `-e ../common` path cannot be followed), and make `machine.py` fail quietly without `nvidia-smi`. Speech on a phone needs a model without torch; whether onnxruntime runs on Android is unconfirmed.

### Revisit the model choices once real speech exists (medium)
- The page uses Dhir 2B for Marathi and Qwen3 1.7B for Hindi ("Dhir 2B as an alternative" above). After the real-recording results, check Gemma 2 2B too: it invents the fewest values but is slow.

### Shrink the language model step (medium)
- Compare the `rules`, `direct` and `translate` routes with a smaller model, or with no model for the numeric fields. Report accuracy and calls.

### A real sink (small)
- Today the CRM and API payloads are written down and never sent. Write a sink for your own local database or spreadsheet, still refusing an unconfirmed record.

### Accessibility test (medium)
- Try it with someone who really fills such forms, with consent, and write down where it breaks. Observations count as results; label them as observations.
