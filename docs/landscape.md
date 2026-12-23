# Landscape

What has been reported about frugal AI, limited to what we have read in the cited source.

## Confirmed from sources

### The Soliga text-to-speech project
Built by the Saving Voices Project with IIIT Dharwad for the Soliga community in southern India. It used
five hours of voice data and runs on low-powered hardware, with Raspberry Pi running Linux named in the
article. The models can run offline for long periods. Voice data stayed on community devices and community
ownership was prioritised. The article notes the word error rate is slightly high.
Source: [S2](sources.md#s2).

### Indian startups described as frugal
- Adalat AI (legal services) and Sarvam (voice AI) are described as taking a frugal approach in [S2](sources.md#s2).
- AI4Bharat, launched at IIT Madras, builds lightweight systems that run on low-end phones and
  low-bandwidth networks. Sarvam's work includes voice healthcare agents over WhatsApp and a 24-billion
  parameter model for ten Indian languages. Krutrim covers 22 Indian languages. Sarvam reports that the same
  question costs about five times more in an Indian language than in English because of token counts.
  Source: [S3](sources.md#s3). Note: 24B and 22-language models are not "small"; they are evidence of the
  Indian ecosystem, not of what runs on a Raspberry Pi.
- Watch: Sarvam Edge (speech recognition, translation and text to speech, under 1 GB in total) runs on the device,
  but its weights are not public and the edge runtime is offered through a commercial partnership
  ([S35](sources.md#s35)). A check on 2026-11-17 found no Edge model on the Sarvam Hugging Face page, and the small
  open `sarvam-1` is non-commercial and not a chat model ([S61](sources.md#s61)). Revisit when weights are published.

### Modi script transliteration
MoScNet and the MoDeTrans dataset (2,043 Modi images with Devanagari transliterations); the paper reports a
163-fold reduction in parameters. Source:
[S4](sources.md#s4). The dataset is on Hugging Face as `historyHulk/MoDeTrans`. A MoScNet model repository was not found, so do not plan on reusing the model;
check the dataset card for its licence before use.

### Energy and token-cost context
- The IEA reports data centres used around 415 TWh in 2024, about 1.5% of world electricity, and projects
  around 945 TWh by 2030 (more than double); its Base Case reaches about 1,200 TWh in 2035, with a 2035
  range of 700 to 1,700 TWh across cases. The US had 45% of global data centre consumption in 2024.
  Report year 2025. Source: [S5](sources.md#s5).
- LBNL's 2024 US report (19 December 2024) gives a scenario range of US data centre demand out to 2028; the
  catalogue page read does not state the figures, so none are repeated here. Source: [S6](sources.md#s6).
- Per-prompt measurement exists at cloud scale: median Gemini Apps text prompt 0.24 Wh within a full-stack
  boundary ([S8](sources.md#s8)); a benchmark of 30 commercial models reports over 29 Wh for a long prompt on
  the most energy-intensive ones ([S10](sources.md#s10)). Task-specific systems cost far less per 1,000
  inferences than multi-purpose generative ones in one study ([S9](sources.md#s9)).
- A local-versus-cloud efficiency metric, "intelligence per watt", is proposed with measurements across
  local models and accelerators ([S11](sources.md#s11)).

### JEPA-style small-head classification
- I-JEPA (2023) learns image representations by predicting representations of target blocks from a context
  block, with no hand-crafted augmentations, and reports results from linear classification to counting and
  depth prediction ([S19](sources.md#s19)).
- V-JEPA 2 (2025): the paper's evaluation freezes the encoder and trains a task-specific 4-layer attentive
  probe on its output, and reports 77.3% top-1 on Something-Something v2 ([S20](sources.md#s20)).
- LeJEPA (November 2025) is a training objective for JEPAs; with ImageNet-1k pretraining and linear
  evaluation on a frozen backbone, a ViT-H/14 reaches 79% as the authors report ([S21](sources.md#s21)).
- The frozen-encoder idea is not unique to JEPA: DINOv2 is described as producing features that "work across image
  distributions and tasks without finetuning" ([S22](sources.md#s22)).
- These encoders are large (V-JEPA 2 used over 1 million hours of video for pretraining). The small head is
  cheap to train, but running the encoder on an old laptop or a Pi has not been measured here.

### India: strategy and policy context
- The Hub's July 2026 report argues that frontier capability earns its cost "in a narrow band" of genuinely
  hard problems (advanced scientific research, long-horizon multi-step reasoning, cyber) and is "frequently
  the wrong tool" for most public-service and productivity problems. It coins "frontier-minus-N" for models
  "deliberately built several generations behind the absolute frontier", and says the idea is only useful as
  a decision rule (task, stakes, data, cost tolerance, auditability, connectivity, pace of change), not as a
  justification after the fact. Its authors belong to the Hub, so this is an advocacy report
  ([S23](sources.md#s23)).
- Minister Ashwini Vaishnaw said in an interview at Davos, published 21 January 2026, that AI's future will
  be shaped by "smaller, efficient models", that nearly 95 per cent of AI work worldwide is handled by small
  models, and that India is building 12 models of 50 to 120 billion parameters. The 95 per cent is his
  statement, not a measurement ([S24](sources.md#s24)).
- Diabetic retinopathy screening: Google's model, with Aravind Eye Hospital as a foundational research
  partner, had supported more than 600,000 screenings by October 2024. Partners aim for 6 million
  AI-supported screenings over 10 years.
  It is an imaging model, not a language model ([S26](sources.md#s26)).

## Gaps this repo can fill
1. Published frugal AI material is mostly narrative. Few sources give repeatable per-device measurements
   (tokens/s, RAM, power) for small models on old CPUs and a Raspberry Pi. That is this repo's main job.
2. Recipes for specific jobs, with an evaluation set, are rare. Health and Indian-language recipes need
   explicit safety and quality checks.
