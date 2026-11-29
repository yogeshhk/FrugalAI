# TODO

Tests: `python -m pytest code -q` (author's env `genai`).

## Next session: run in one go (prepared 2026-11-29)
Order is cheapest first; each step is independent. Ask once at the start, then execute.
- [ ] doc-ai reading (web, read-only; update `code/doc-ai/README.md` and tick `code/doc-ai/TODO.md`): PaddleOCR-VL-1.6
  report arXiv 2606.03264 (Devanagari, handwriting); which runtime loads its GGUF; Surya `static/docs/multilingual.md`
  (Marathi); dots.ocr, DeepSeek-OCR, Nanonets-OCR2 cards; one search for small models with handwritten Hindi or
  Marathi results (IIIT Hyderabad CVIT, AI4Bharat). Confirm whether "Patram 1.5" exists.
- [ ] EmbeddingNandi-150M: search once more for its own model card; record name, licence, link, or "still not found".
- [ ] Why-slide facts (sources only, no deck edits; record in `docs/sources.md` and `LaTeX/docs/why-what-how-plan.md`):
  US AI investment figure (Stanford AI Index or equivalent primary source); countries where UPI is live (NPCI or PIB);
  what "500 million" refers to (uninsured, unbanked or underserved: pick one, source it); origin of the "US invents,
  China industrialises, India democratises" line, for attribution.
- [ ] `/upgrade-deck` skill: find its `SKILL.md` (not under `~/.claude/skills/`; check plugin and project skill
  folders), show the proposed text from the plan (academic vs public-facing; Why, What, How each with intro and
  summary slide), edit after one yes.
- Deck restructure itself stays after the Dec 12 talk.

## Merged repos (AIOOLL and Inglish, merged 2026-11-29)
- [ ] `cpu-deep-learning`: LSTM parameter-count test fails (156,961 > 100,000), as it did in AIOOLL: shrink the model
  (`lstm.hidden_dim` in its `config.yaml`) or change the bar, author's choice.
- [ ] With LM Studio running, run every project that calls a model (including the new `python -m wfagent research`
  and `review` agents) against each supported LM Studio model; record results in its README (never invent a number).
- [ ] Rerun `LaTeX/_scripts/make_charts.py`: `frugal_size_vs_memory.png` still labels the old laptop as "AIOOLL".
- [ ] `code/inglish`: fold in its own `.github/` (inert in a subfolder: drop or move to the root `.github/`), and fix
  `src/docgen/test_docgen.py` (imports `docgen` without a path setup; skipped in `code/conftest.py` until then).

## Open (live: Dec 12 talk)
- [ ] Before the talk: click through a real window for the Flet pages (workflow-agent "Already covered?" tab,
  voice-form Confirm and Marathi). The demo pages, recordings and models are ready; LM Studio must be running.

## Deck: Why, What, How restructure (after the talk)
- [ ] Restructure the seminar deck into Why, What, How; plan and analysis in `LaTeX/docs/why-what-how-plan.md`.
  Three clearly separated sections, each with its own intro slide and summary slide.
- [ ] Why opening: use the author's lines (US invents, China industrialises, India democratises; 500 million people;
  UPI going global), recorded in the plan with what each figure needs checked. Source every figure first.
- [ ] Carry the shape into the `/upgrade-deck` skill: academic vs public-facing split, and for public-facing decks
  Why, What, How as separate sections, each with an intro and a summary slide (proposal in the same plan).

## Embedding model to try: EmbeddingNandi (FrontiersMind)
- [ ] Try EmbeddingNandi-150M as the embedding model in wiki-rag and quantum-wiki (today nomic-embed-text-v1.5) and
  compare retrieval on the same question sets. Built on NandiBERT-150M (146M parameters, 16K context, Apache-2.0,
  English plus 13 Indic languages; huggingface.co/FrontiersMind/NandiBERT-150M, blog huggingface.co/blog/FrontiersMind/introducing-nandibert).
  First find its own model card: none found on 2026-11-28 (only a news report), so name, licence and download are
  unconfirmed, and all scores so far are the developer's own. Small enough for the phone and Pi routes too.

## Parked (2027, waiting for students and professors; ideas in `IDEAS.md`)
- Before an idea is offered: read the Hindi Common Voice validated hours on the Mozilla Data Collective page; data goes
  in `data/` inside each recipe (gitignored); write a one-page brief per idea. Never email dataset owners.
