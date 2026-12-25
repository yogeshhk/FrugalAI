# TODO

Open actions only. Direction: narrow, private, Indian-language small models (fine-tuning plus retrieval) on a CPU
laptop, one vertical at a time.

## Checks
- [ ] Author verifies the README opening: social applications, smaller models (RAG, fine-tuning, voice and other
  modalities), social entrepreneurship for startups and students with ideas that matter for India. It is in place.

## Critical: a fresh clone must run
- [ ] Fresh build of `code/environment.yml` not verified (it was stopped during the pip step); `code/quantum-wiki`
  built and passed its tests, but its parse, cards, ask and eval steps (PDF and models) were not run.
- [ ] Fresh-clone steps that need a served model or a download were not run: model answers in `agri-slm` and
  `wiki-rag`, fine-tuning, the camera demo, the speech models.
- [ ] Author decides: an `environment.yml` for `inglish` (the only runnable project without one).
- [ ] Author decides: a small GitHub Actions run of the offline tests and link check on each push.
- [ ] Author decides, one project at a time: slim the project list (`doc-ai`, `gesture-switch`, `faqintake`, `dhir-server`).

## Parked (author, 2026-12-25: later, no downloads now)
- [ ] `photo-form` (photo of a form or bill to a filled record; unfinished, local only and ignored, with
  `frugalai_common/ocr.py`): run OCR on the sample pages, score, finish the README, then stop ignoring both.
  Needs EasyOCR (Apache 2.0): detector 83 MB, English 15 MB and Devanagari 215 MB weights (all three present on the
  main PC).
- [ ] Study helper (photo of a textbook page, then questions; not started): same OCR, plus the answering, reasoning and
  embedding models of `code/models.json`.

## Models
- [ ] Author decides: try `Dhir-2B-think` (ZenteiQ, Apache 2.0; GGUF Q4_K_M 1.29 GB, Q8_0 2.16 GB; not downloaded) for
  the `reasoning` role.

## Voice form
- [ ] Try the ask-back conversation on the demo page in a browser with spoken answers (tested with fakes only).
- [ ] A native reader checks the Marathi wording of the ask-back questions (`voiceform/dialogue.py`).

## New, one at a time
- [ ] Aeroplane-mode Marathi: ask aloud, hear the answer from your own documents (`voice-form` plus `wiki-rag`).
- [ ] Laptop scorecard: which small model handles Marathi and Hindi on your machine; others add rows.
- [ ] Watch a model learn Marathi: a tiny model trained from nothing on a laptop.
