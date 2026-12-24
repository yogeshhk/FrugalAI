# TODO

Open actions only. Direction: narrow, private, Indian-language small models (fine-tuning plus retrieval) on a CPU
laptop, one vertical at a time.

## Author actions
- [ ] GitHub: set the repository description, topics and preview image on the site (drafts in `admin/github_page.md`).

## Verify
- [ ] Qwen3.5 0.8B and 2B, Dhir 2B, Gemma 3 1B: Marathi and Hindi gate, LoRA on CPU (time, peak memory), GGUF export.

## Build
- [ ] Author or a native reader: after the data is expanded, review a sample of about thirty queries from
  `code/agri-slm/agrislm/data.py`.
- [ ] `agri-slm`: finish the Gemma 3 270M LoRA run and score it (`code/agri-slm/README.md`); measure retrieval.
