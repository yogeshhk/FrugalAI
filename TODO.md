# TODO

Tests: `python -m pytest code -q` (author's env `genai`). Project actions live in each `code/<project>/TODO.md`.

## Before the Dec 12 talk
- [ ] Click through a real window for the Flet pages (workflow-agent "Already covered?" tab, voice-form Confirm and
  Marathi). The demo pages, recordings and models are ready; LM Studio must be running.

## After the Dec 12 talk
- [ ] With LM Studio running, run every project that calls a model (including the new `python -m wfagent research`
  and `review` agents) against each supported LM Studio model; record results in its README (never invent a number).
- [ ] Try EmbeddingNandi-150M as the embedding model in wiki-rag and quantum-wiki (today nomic-embed-text-v1.5) and
  compare retrieval on the same question sets. Card facts in `docs/sources.md` (S67): no GGUF, so it goes through
  `frugalai_common.embedder` as a sentence-transformers kind, not LM Studio.

## Parked (2027, waiting for students and professors; ideas in `IDEAS.md`)
- Before an idea is offered: read the Hindi Common Voice validated hours on the Mozilla Data Collective page; data goes
  in `data/` inside each recipe (gitignored); write a one-page brief per idea. Never email dataset owners.
