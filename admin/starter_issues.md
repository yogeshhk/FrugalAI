# Starter issues (good first issues)

Paste into GitHub as issues, one each, with the label "good first issue" plus the label shown. The ideas, sizes and
rules are in [docs/ideas.md](../docs/ideas.md); this file only fixes what "done" means. Add one line to every issue:
"Rules: see CONTRIBUTING.md."

| Title | Label | Done when |
|---|---|---|
| Measure your own device and add one results file | measurement | One CSV under `code/common/benchmarks/results/` with device, model, quantisation, version and date |
| Read one project README as a stranger | documentation | A pull request fixes each broken or missing step |
| Add a new voice-form form as configuration only | voice-form | It runs on script text, `python -m pytest code/voice-form -q` passes, and the README lists it |
| Quantisation against quality | measurement | A script writes a CSV for several levels of one model, and the data is not committed |
| Structured against prose prompts | method | A CSV shows tokens, latency and quality for both styles, with device and model named |
| Add an entry to Awesome Frugal AI | documentation | `python _scripts/check_awesome.py` passes |
