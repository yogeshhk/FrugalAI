# TODO

Open actions only. Direction: narrow, private, Indian-language small models (fine-tuning plus retrieval) on a CPU
laptop, one vertical at a time.

## Author actions
- [ ] The removed kit sheet (`docs/images/Atomiton_kit_list.jpg`) is still in git history; rewrite history if that
  matters.
- [ ] GitHub: repository description, topics and preview image.

## Verify
- [ ] Author: open the Kisan Call Centre resource on data.gov.in and the Government Open Data Licence page in a
  browser; confirm commercial and derivative use.
- [ ] Find one real user for the first vertical and write down the task they need.
- [ ] Qwen3.5 0.8B and 2B, Dhir 2B, Gemma 3 1B: Marathi and Hindi gate, LoRA on CPU (time, peak memory), GGUF export.

## Build
- [ ] Author or a native reader: review the queries in `code/agri-slm/agrislm/data.py`; add real phrasings.
- [ ] `agri-slm`: more varied data; a better Dhir prompt (it over-flags urgent and dose), then a tuned model on the same
  splits; then add retrieval.
- [ ] Data step with licence record and personal-data filter, before any real data.
- [ ] Second profile: health form extraction, compared with `voice-form`.
