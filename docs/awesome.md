# Awesome Frugal AI

A hand-curated list of AI efforts that run on hardware people already have: an old laptop, a Raspberry
Pi, a phone, a microcontroller or a browser. Free to use and open to all: public code, downloadable model
weights, no per-token charges. Only efforts that meet the [entry criteria](#what-gets-in) are listed, and
every entry says what it was run on.

Want your own effort here? See [How to add an entry](#how-to-add-an-entry).

## Contents

- [Tuning](#tuning)
- [Retrieval and serving](#retrieval-and-serving)
- [Small models](#small-models)
- [Devices](#devices)
- [What gets in](#what-gets-in)
- [How to add an entry](#how-to-add-an-entry)
- [Related lists](#related-lists)

No entries yet for open data, Raspberry Pi, phones, applications by sector (health, agriculture, education),
benchmarks or learning resources. Be the first: see [How to add an entry](#how-to-add-an-entry).

<!-- entries:start -->

## Tuning

Adapt a small model to one job or language without a GPU bill.

- [FrugalAI CPU fine-tuning study](../code/finetune-slm/) - LoRA on a laptop CPU for a narrow intent router and a Marathi question-answering study, each compared with prompting or retrieval.
  Hardware: a 10-core, 16 GB Windows PC, CPU only. Model: SmolLM2 135M Instruct (Apache-2.0) and Gemma 3 1B (Gemma terms of use). Licence: MIT. Measured: yes, one seed on one machine; results in the project README. Verified: 2026-12-23.
- [PEFT](https://github.com/huggingface/peft) - Hugging Face library for LoRA and related methods that train only a small set of extra parameters.
  Hardware: the page examples assume a GPU and do not mention CPU training; in this repo LoRA training ran on CPU on a 10-core, 16 GB Windows PC (see the CPU fine-tuning study). Model: any supported Transformers model (licence depends on the model). Licence: Apache-2.0. Measured: not measured here as a tool. Verified: 2026-12-23.

## Retrieval and serving

Answer from your own documents, and run models on an ordinary PC with no discrete GPU.

- [FrugalAI offline wiki Q&A](../code/wiki-rag/) - Ask questions of a folder of markdown notes: BM25 retrieval in pure Python, optional embeddings, and a small local model that answers only from the retrieved notes.
  Hardware: a 10-core, 16 GB Windows PC with GPU offload turned off in LM Studio; the old Dell and a Raspberry Pi are not measured yet. Model: Qwen3 1.7B Q4_K_M (Apache-2.0) and Gemma 2 2B Q5_K_M (Gemma terms of use), served by LM Studio (free); the Ollama path is untested. Licence: MIT. Measured: yes, CPU-only decode medians (n=15, one model loaded at a time) of 20.3 tokens/s for Qwen3 1.7B (thinking mode on) and 10.9 for Gemma 2 2B, from the shared benchmark command, not from this recipe itself. Verified: 2026-11-11.
- [llama.cpp](https://github.com/ggml-org/llama.cpp) - C/C++ inference for language models with no dependencies, running on plain CPUs and using 1.5-bit to 8-bit quantisation to cut memory use.
  Hardware: x86 CPUs (AVX, AVX2, AVX512) and Arm CPUs (NEON), with optional GPU backends that are not needed; the page does not mention Raspberry Pi. Model: any GGUF model (licence depends on the model). Licence: MIT. Measured: not measured here; see the FrugalAI wiki Q&A entry for a run that uses it. Verified: 2026-10-26.

## Small models

Open-weight models small enough for these devices. Indian-language models are especially welcome.

- [Dhir-2B GGUF](https://huggingface.co/zenteiq-ai/Dhir-2B-GGUF) - A 2B-parameter Indian-language and English model from ZenteiQ, quantised to 1.3 GB (Q4_K_M) or 2.2 GB (Q8_0); it needs the card's llama.cpp branch until support is merged upstream.
  Hardware: Intel Core i7-1255U, 15.7 GB RAM, CPU only, with llama-server (see code/dhir-server in this repo). Model: Dhir-2B (Apache-2.0). Licence: Apache-2.0. Measured: yes, median 21.38 tokens/s (Q4_K_M) and 16.12 (Q8_0), n=3, 2026-11-14. Verified: 2026-12-23.
- [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) - A 1.7B-parameter open-weight chat model with a switchable thinking mode and a stated 100+ languages and dialects (Hindi and Marathi are not named on the card).
  Hardware: the model card names none; in this repo it ran as Qwen3 1.7B Q4_K_M on a 10-core, 16 GB Windows PC (see the FrugalAI offline wiki Q&A entry). Model: Qwen3-1.7B (Apache-2.0), ungated download. Licence: Apache-2.0. Measured: not on the card; this repo measured it (see the wiki Q&A entry). Verified: 2026-10-26.

## Devices

Microcontrollers, browsers, single-board computers and phones. Language models do not fit in kilobytes of RAM, so
microcontroller entries are keyword spotting, sensor classification, small vision and the like.

- [TensorFlow Lite for Microcontrollers (tflite-micro)](https://github.com/tensorflow/tflite-micro) - Runs deep learning models on bare-metal systems, DSPs and microcontrollers with limited memory, with community ports for Arduino and ESP32.
  Hardware: Arm Cortex-M, Xtensa, RISC-V and others; the page gives memory use as tens to hundreds of kilobytes and lists no specific board. Model: none bundled on the page; bring your own TensorFlow Lite model (licence depends on the model). Licence: Apache-2.0. Measured: not measured here. Verified: 2026-10-26.
- [wllama](https://github.com/ngxson/wllama) - WebAssembly binding for llama.cpp that runs GGUF language models inside the browser with no backend and no GPU needed, with a live demo.
  Hardware: any browser with WebAssembly SIMD, CPU only; a single model file is limited to 2 GB, larger ones must be split. Model: any GGUF model (licence depends on the model). Licence: MIT. Measured: not measured here. Verified: 2026-10-26.

<!-- entries:end -->

## What gets in

An entry is listed when all of these are true:

1. **Free to use and open to all.** The code is public and free to use, and its licence is named. Open
   source is preferred, but a free tool that anyone can download (for example LM Studio) is fine.
2. **Downloadable model.** If a model is used, its weights can be downloaded for free and its licence is
   stated. Custom terms of use (for example Gemma's) are fine, as long as the entry says so.
3. **No per-token charges.** No paid API key, no cloud call needed at run time. Offline-capable is
   preferred.
4. **The right hardware.** For anything that runs on a PC: 8 to 16 GB of RAM and no discrete GPU needed. For a device
   entry: the board, phone, microcontroller or browser it names. An AI accelerator add-on is acceptable only if the entry
   names it and also reports the CPU-only result where there is one.
5. **It says what it was run on.** Hardware, RAM, runtime and, if measured, the number and how it was
   measured. Without a number, say "not measured".
6. **Something to run.** A working repository, demo or notebook. A paper or a blog post alone is not an
   entry (it may fit a Related list or Learning resources).

An entry is not listed when it needs a discrete GPU, a paid API or a model whose weights cannot be
downloaded, when it is marketing, or when the claim cannot be checked.

Health entries must say that they are decision support and not a diagnosis tool ([docs/safety.md](safety.md)).

Entries are checked by hand when added and re-checked when their "Verified" date is old. A broken link or a
changed licence removes an entry until fixed.

## How to add an entry

Either open an issue with the "Add an entry" form, or edit this file in a pull request. Use this exact shape,
at the bottom of the right section, with the second line indented by two spaces:

```
- [Name](https://example.org) - One sentence on what it does and why it is frugal.
  Hardware: what you ran it on. Model: name (licence). Licence: licence of the code. Measured: yes or no, and the number. Verified: 2026-10-19.
```

Then run `python _scripts/check_awesome.py` (add `--links` to check the URLs). It checks the format, the
required fields, duplicates and ASCII-only text. It does not judge whether an entry meets the criteria; the
maintainer does.

Repository-relative links are fine for efforts that live in this repository.

## Related lists

Broader lists that include GPUs, NPUs and papers. Our list is narrower on purpose.

- [awesome-tinyml](https://github.com/gauravfs-14/awesome-tinyml) - Libraries, projects, tutorials and papers for TinyML.
- [awesome-mobile-llm](https://github.com/stevelaskaridis/awesome-mobile-llm) - Mobile-first models, deployment infrastructure and benchmarks for LLMs on phones.
- [Awesome-Small-Language-Model](https://github.com/agi-templar/Awesome-Small-Language-Model) - Open-source small language models of roughly 13B parameters or fewer.
- [awesome-green-ai](https://github.com/samuelrince/awesome-green-ai) - Tools, papers and reports on the environmental footprint of AI.
- [awesome-green-software](https://github.com/Green-Software-Foundation/awesome-green-software) - Green software tooling, from the Green Software Foundation.

## Licence

The repository is MIT. If this list moves to its own repository to be submitted to the main awesome
index, it will carry CC0 as that index requires.
