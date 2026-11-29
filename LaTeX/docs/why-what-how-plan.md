# Plan: restructure the Frugal AI deck as Why, What, How

Status: planned, not started. Author's idea; analysis drafted by Claude. Every figure below is "to verify" until it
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

## TODO for the deck (do in this order)
- [ ] Map every live frame to Why, What or How; list frames that fit none.
- [ ] Add three section dividers (Why, What, How) in `seminar_ai_frugal_content.tex`; keep part files, regroup the
  `\input` lines.
- [ ] Write a new Why opening on the author's argument: group talent and brain drain, money and infrastructure
  dependence, the size of the need. Source each figure first.
- [ ] Add a counter-arguments slide (big providers, quality gap, "second-best" framing).
- [ ] Write the What part: SLMs, low connectivity, below-the-radar use cases, entrepreneurship over services.
  Phrase employment as a hypothesis unless sourced.
- [ ] Keep the existing "What Is Frugal AI?" and "Three Levers" slides as the bridge into What.
- [ ] How: keep the existing project and demo parts; one use case end to end.
- [ ] Add new sources to `docs/sources.md`; update `docs/seminar_outline.md`.
- [ ] Compile both drivers once, verify the PDF, deliver per the repo rules.

## Skill note: `/upgrade-deck`
Proposal for the skill (not yet edited):
- Step zero: classify the deck as academic (syllabus-driven) or public-facing (seminar, talk, "AI for X").
- Public-facing: check for the Why, What, How shape; flag a missing Why or a How with no use case.
- Academic: follow the syllabus; at most suggest a short Why opening (a few slides on motivation).
