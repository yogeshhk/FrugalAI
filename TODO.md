# TODO

Open actions only. Direction: narrow, private, Indian-language small models (fine-tuning plus retrieval) on a CPU
laptop, one vertical at a time.

## Author actions
- [ ] GitHub: Claude drafts the repository description, topics and preview image; the author sets them on the site.

## Verify
- [ ] Qwen3.5 0.8B and 2B, Dhir 2B, Gemma 3 1B: Marathi and Hindi gate, LoRA on CPU (time, peak memory), GGUF export.

## Build
- [ ] Author or a native reader: after the data is expanded, review a sample of about thirty queries from
  `code/agri-slm/agrislm/data.py`.
- [ ] `agri-slm`: more varied data; a better Dhir prompt (it over-flags urgent and dose), then a tuned model on the same
  splits; then add retrieval.
