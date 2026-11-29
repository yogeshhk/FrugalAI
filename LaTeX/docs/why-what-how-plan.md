# Plan: restructure the Frugal AI deck as Why, What, How

Status: applied 2026-11-29; no open items. Each section's intro slide sits in its first part file and its summary
slide in its last (see "What was done" at the end). Author's idea; analysis drafted by Claude. Every figure below is "to verify" until it
has an entry in `docs/sources.md` from a primary source (Stanford AI Index, PIB, IndiaAI).

## The idea
A public-facing deck (not a syllabus deck) has three parts:
- Why: the problem and why it matters to this audience.
- What: what we should do instead, and the options.
- How: how we do it, with one worked use case (the demo).

The same shape fits the "AI for X" decks in TeachingDataScience (see that repo's TODO) and can become a rule in the
`/upgrade-deck` skill (see the skill note below).

## Section shape (author, 2026-11-29)
Why, What and How are three clearly separated sections. Each one opens with its own intro slide (what this section
answers) and closes with its own summary slide (the takeaways, leading into the next section). The same rule goes into
the `/upgrade-deck` skill for public-facing decks.

## Why: opening lines (author, 2026-11-29)
The author's draft opening for the Why section, to come before the argument below:
- The US is inventing AI: frontier models, trillions of dollars of investment.
- China is industrialising AI: embedding it in everything it makes.
- India can democratise AI: how do we use AI to serve health or financial services to 500 million people, at scale?
- The way UPI went global, India can build things that 100 other countries want.

To check before it goes on a slide:
- "Trillions of dollars": find the actual committed or projected AI investment figure and its source; say "hundreds
  of billions" if that is what the source supports.
- "500 million people": pick the population it refers to (for example people without good access to health care or
  formal credit) and source it.
- UPI going global: source the countries where UPI is live today; "100 other countries want" is an aspiration, so
  phrase it as one, not as fact.
- The invent, industrialise, democratise contrast may echo a public speaker's line; if so, attribute it.

Findings (checked 2026-11-29; sources in `docs/sources.md`):
- US investment ([S62](../../docs/sources.md#s62)): AI Index 2026 gives US AI investment of about 286 billion USD in
  2025, 23 times China's private figure; global private 345 billion; all corporate AI investment 582 billion.
  "Trillions" is not supported: say "close to 300 billion dollars a year" for the US, or "nearly 600 billion dollars
  worldwide in 2025". Note on the slide that China's state funds are not in the private figure.
- UPI countries: to verify. Search results quote PIB as saying UPI is operational in 11 countries (UAE, France,
  Bhutan, Sri Lanka, Nepal, Singapore, Mauritius, Qatar, Cambodia, Greece, Maldives; Greece and Maldives in 2026),
  but the PIB pages refuse automated reading, so open the PIB release "UPI Completes 10 Years" in a browser and
  confirm before using the number. Some of these are remittance links, not shop payments.
- "500 million": no source found for 500 million unbanked, uninsured or underserved. Two sourced alternatives:
  - Health: NITI Aayog, "Health Insurance for India's Missing Middle" (October 2021): about 30 percent of the
    population, some 40 crore (400 million) people, have no health insurance. To verify: the report PDF refused
    automated reading; the figure is from consistent press reports of it.
  - Finance: 59.09 crore Jan Dhan accounts as of 19 August 2026 ([S63](../../docs/sources.md#s63)): people newly
    inside banking who are the users of low-cost services, not an unserved count.
  Author to choose: "400 million people without health insurance" (once the PDF is read), or reframe the line.
- The opening line ([S64](../../docs/sources.md#s64)): no single originator. "America invents, China applies" is an
  old saying among China watchers; Jan Krikke (Asia Times, July 2026) wrote "America invents. China scales. India
  integrates." The author's version with "India democratises" is the author's own twist: present it as such, or
  credit it as "after a common saying".

## Why (author's argument, with challenges)
Author's points, in order of strength, and what to check or sharpen:
- Group talent, not individual talent. India has many strong individuals but few teams that can train frontier
  models together. Evidence to check: Stanford AI Index 2026 coverage says India has the second-largest pool of AI
  authors and inventors and the largest net outflow of that talent. Challenge: "lack of talent" will be disputed by
  the audience; "talent leaves, and teams do not form" is the defensible version.
- Money and infrastructure dependence. Frontier training needs GPUs, power and capital mostly held by the US and
  China, partly Europe. Challenge: the IndiaAI Mission reports tens of thousands of subsidised GPUs and sovereign
  models (Sarvam, BharatGen). So say "India is building a sovereign base, but cannot win a frontier race on cost",
  not "India has no capacity". Reported utilisation problems with the shared GPUs support the frugal case.
- Need is enormous. Many languages (English is not enough), lots of data, many processes not yet automated, a
  developing economy. Already partly in the deck (the India and Frontier parts); move it under Why.
- Conclusion: aim for "frontier minus one" (best-minus-one) models. The deck's Frontier-Minus-N slide already says
  this; it becomes the hinge from Why to What.

Counter-arguments to answer on a slide (do not hide them):
- Big providers already ship Indic support (Gemini, GPT, Bhashini). Answer: price per token, offline use, data
  staying local, and long-tail tasks they will not tune for.
- Small models are worse. Answer: for narrow tasks a tuned small model is often good enough; show the repo's own
  benchmark numbers, never invented ones.
- "Frugal" can sound like second-best. Frame it as fit-for-purpose, the way frugal engineering is a strength
  (to verify a good, non-Wikipedia source for frugal innovation).

## What
- Instead of chasing large models: small language models that need less connectivity and less hardware, applied to
  many small, local use cases.
- These use cases are below the radar of big companies: not commercially viable for them, viable for a local firm.
- Employment: small, local AI apps as an entrepreneurship path, beyond the services (IT outsourcing) model.
  Challenge: the employment claim needs evidence or must be phrased as a hypothesis; look for data on Indian
  AI startup counts or MSME digital adoption before stating it as fact.
- Options slide: on-device, local server (LM Studio, llama.cpp), fine-tuned SLM, RAG over local documents.
  Material exists in the Models and Platforms parts.

## How
Later. Existing parts map here: Platforms, the project parts (wiki, voice), Demo, Limits, Join In. One use case is
shown end to end (the voice-form or wiki demo).

## What was done (2026-11-29)
Frame map (2026-11-29): the existing part order already ran Why, What, How, so no frame moved. Why: `why`, `india`,
`frontier` (Frontier-Minus-N is the hinge). What: `models`, `platforms`. How: `proj_wiki`, `proj_voice`, `demo`,
`limits`. Fits none: Join In and the Sources slides, kept as the close.
- UPI and "500 million" lines: dropped from the opening slide by the author (2026-11-29).
- Talent and compute slides added to `ai_frugal_frontier.tex` (2026-11-29; sources S65, S66). The talent count and
  "largest outflow" are ThePrint's report of the AI Index, attributed on the slide. No GPU count is used: the
  Lok Sabha and PIB figures could not be read.
- "Below the Radar of Big Companies" slide added to `ai_frugal_platforms.tex`; the entrepreneurship point is shown
  as a hypothesis with no data.
- Section intro and summary slides merged into the first and last part file of each section (author, 2026-11-29: no
  separate file for one or two slides).

## Skill note: `/upgrade-deck`
Applied to the skill on 2026-11-29 (deck kind in Step 2, "Public-facing shape" in Task 3):
- Step zero: classify the deck as academic (syllabus-driven) or public-facing (seminar, talk, "AI for X").
- Public-facing: check for the Why, What, How shape; flag a missing Why or a How with no use case.
- Academic: follow the syllabus; at most suggest a short Why opening (a few slides on motivation).
