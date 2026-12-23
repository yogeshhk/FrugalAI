# Contributing

Thanks for helping. You do not need a GPU or a cloud account: everything here runs on a laptop.

**First, run something** (the README section "Try it"). If a step does not work as written, that is a useful
contribution. Not sure where to start? Open an issue and say what you have (a laptop, a Raspberry Pi, a phone) and what
you want to build. All ideas are in [docs/ideas.md](docs/ideas.md).

## Add to the awesome list
Run something frugal on an old laptop, a Raspberry Pi, a phone, a microcontroller or in a browser? Add it to
[docs/awesome.md](docs/awesome.md) with the "Add an entry" issue form, or in a pull request. The criteria are in that file.
Check your edit with `python _scripts/check_awesome.py`.

## Add measurements from your device
Follow `code/common/benchmarks/METHODOLOGY.md` and add one CSV under `code/common/benchmarks/results/`. Record the device,
CPU, RAM, OS, runtime and version, model and quantisation, date and number of repeats. Do not round numbers up and do
not copy numbers from elsewhere. The "New measurement" issue form asks for the same things.

## Add or improve a project
- **Claim it:** open an issue named after the project.
- **Set up:** `conda env create -f code/environment.yml`, `conda activate frugalai`, then `python -m pytest code -q`
  before you change anything. For one project, its own `environment.yml` in `code/<project>/` is smaller.
- **Build:** copy `code/_template/` to `code/<short-name>/` and keep it self-contained. A demo page is a Streamlit
  `app.py`.
- **Done means:** a README with a status line, the problem, the model choice and why, and exact run steps; an
  evaluation script, even a tiny one; tests that pass offline; and every number backed by a script, with device, version
  and date (or the word "pending"). Never estimate resource use.
- **Data:** download datasets yourself and never commit them. Copy the licence text into your project README and say
  whether the data may be shared.
- **Where things go:** shared code in `code/common/` with an offline test, repo tools in `_scripts/`, an evaluation set
  inside the project that uses it. A new project also needs a row in the README's project table.

Before a pull request run `python -m pytest code -q`, `python _scripts/check_links.py` and, if you touched
`docs/awesome.md`, `python _scripts/check_awesome.py`.

## Fix or add documentation
Every factual claim needs a source in `docs/sources.md`, or a "to verify" tag. Prefer primary sources (papers, official
documentation, the project's own repository) over blogs and summaries.

## For interns and student contributors
Pick from [docs/ideas.md](docs/ideas.md). Pull requests are reviewed on Saturdays, a few at a time; open a draft early
if you want comments sooner from a mentor at your college. AI tools are allowed for code and drafts, but you check every
claim, and measured numbers come from your own runs only. Your name goes in your project README.

## Ground rules
- Offline and CPU-first. No feature may require a cloud service to run.
- No personal or sensitive data in the repo, including test data.
- Health and farm recipes follow [docs/safety.md](docs/safety.md). Read it before contributing one.
- Python environments use conda (`environment.yml`).
- Keep console output ASCII-safe so it works on Windows terminals.
- Be kind. Assume good intent and review the work, not the person.
