# Starter issues (good first issues)

Drafts to paste into GitHub as issues, one each, with the label "good first issue" plus the labels shown. Each is sized
for one person with one laptop and no cloud. Every issue repeats the repo rules: offline at run time; a number is
reported only if a script produced it on a named device, otherwise write "pending"; datasets are downloaded by you and
never committed; health content is decision support only (see `docs/safety.md`).

## Issue 1: Measure your own device and add one results file

Labels: good first issue, measurement

**What:** Run the benchmark in `code/common/` on your own laptop, board or phone with one small model, and add one
results file.

**Why:** The results table has no number yet for an old laptop or a Raspberry Pi. Each new device makes the evidence
more useful to the next student.

**How to start:** Read `code/common/benchmarks/METHODOLOGY.md`, run the benchmark, and put the result file next to the
existing ones under `code/common/benchmarks/results/`. Use the "New measurement" issue form to describe the device.

**Done when:** One results file is added with the device, model, quantisation, version and date, and the README table
row is filled or still says "pending" for anything the script did not produce. Size: about an hour.

## Issue 2: Read one project README as a stranger

Labels: good first issue, documentation

**What:** Pick one project under `code/`, follow its README exactly as written on a clean machine, and fix every step
that does not run.

**Why:** Fresh eyes find the missing step. This is the most useful thing a new contributor can do.

**How to start:** Create the environment from `code/environment.yml`, or the project's own `environment.yml`, then run
the steps in the project README in order. Note where you got stuck.

**Done when:** A pull request fixes each broken or missing step, and any statement without a source is marked "to
verify" in `docs/sources.md`. Size: a few hours.

## Issue 3: Add a new form to voice-form as configuration only

Labels: good first issue, voice-form

**What:** Add one new form (for example a school attendance register or a grievance desk) to `code/voice-form/` using
only configuration, with no new Python code.

**Why:** It shows that the pipeline is reusable by field workers with different jobs, and it grows the set of
ready-made forms.

**How to start:** Read the voice-form README to see how an existing form is defined, copy it, and change the fields
and the checks. Use script text or your own recording. Never commit audio or real people's data.

**Done when:** The new form runs on script text, the tests still pass (`python -m pytest code/voice-form -q`), and
the README lists the form. Size: about a week.

## Issue 4: Quantisation against quality

Labels: good first issue, measurement

**What:** Measure speed, memory and accuracy of one small model at three or four quantisation levels, on a small
labelled set.

**Why:** Someone choosing a model for a 4 GB machine needs to know what each quantisation level costs.

**How to start:** Reuse the benchmark runner in `code/common/`. Pick one open model, one small test set whose licence
you have read, and record the licence text in the project README.

**Done when:** A script produces a CSV and a short recipe in the project folder, each number has a device, version and
date, and the data is not committed. Size: about a week.

## Issue 5: Token-frugal prompts

Labels: good first issue, method

**What:** Compare a structured prompt with a prose prompt on token count, latency and answer quality for one small
model and one small labelled set.

**Why:** Fewer tokens mean less time and energy on a small machine. The repo has the idea in
`docs/token_frugality.md` but no measurement yet.

**How to start:** Read `docs/token_frugality.md`, write both prompt styles for 20 to 50 examples, and run them with
the benchmark helpers in `code/common/`. This idea needs no outside dataset.

**Done when:** A script and a CSV show the three measures for both styles, with the device and model named, and a
short README says what you saw. Size: about a week.

## Issue 6: Add an entry to the reading list

Labels: good first issue, documentation

**What:** Add one frugal AI effort (a project, model, runtime or learning resource) to `docs/awesome.md`.

**Why:** The list is the part of the repo most people will share. It grows only if others add what they use.

**How to start:** Read the entry criteria at the top of `docs/awesome.md` (free to use and open to all, downloadable
model weights, no per-token charges, hardware stated), use the "Add an entry" issue form or send a pull request, and
keep the exact two-line shape of the other entries. Only list something you have read.

**Done when:** `python _scripts/check_awesome.py` passes and the entry has a `Verified` date of the day you checked.
Size: an hour.
