# shared

Infrastructure used by both `docgen/` and `podgen/`, neither module owns
this code, so it lives outside both.

## Files

- `llm_adapter.py`, `LLMAdapter`, a single interface over six LLM backends
  (Gemini, Groq, OpenAI, Anthropic, Ollama, LM Studio, plus a generic
  `openai_compatible` endpoint), using each provider's native SDK directly
  (no LangChain). Handles exponential backoff with jitter on 429 rate limits.
  A `"none"` provider exists for rule-only/baseline runs that must not touch
  an LLM at all.
- `utils.py`, glossary/pattern/slangs loading (`load_glossary`,
  `load_patterns`, `load_slangs`), bracket utilities (`extract_bracketed_terms`,
  `remove_brackets`), span-overlap resolution (`resolve_overlapping_spans`),
  dataset I/O, and `preprocess_for_translation()`, the structured-text-to-prose
  flattener that runs before Tier 1 term extraction.

  Note: `load_patterns()` reads `data/patterns/regex_patterns.json`, but no
  current pipeline stage calls it, term extraction is glossary/Trie-based
  only (`docgen/term_extractor.py`). The regex patterns are kept as a
  documented starting point for a future contributor who wants to add
  pattern-based term detection (see `CONTRIBUTING.md`), not a currently
  active feature.

## Path resolution

`_resolve_data_path()` in `utils.py` checks `src/data/...` first, then
`<project root>/data/...`, so the same code works whether you run from the
repo root or from `src/`.
