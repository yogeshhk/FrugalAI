# Fine-tuning a small language model on a CPU

Goal: adapt a small open model to one narrow job without a GPU or a cloud bill. Frugal AI asks for the least
compute that does the job, and a LoRA fine-tune of a model under about 2 billion parameters on a laptop CPU is
a realistic way to meet that for a narrow task.

The working project is [code/finetune-slm/](../code/finetune-slm/): a measured example on one machine. This page is the
background and the checklist. Claims here come from the sources in [sources.md](sources.md) or are tagged
"to verify". Results are kept in the [project README](../code/finetune-slm/README.md).

## Why LoRA

LoRA (low-rank adaptation) freezes the base weights and trains small added matrices. In the project's first
run, the trainable share was under 1 percent of the model ([results](../code/finetune-slm/README.md)). Less to update means less
memory for gradients and optimiser state, which is what makes CPU training possible at all.

## Base models worth trying

Rows without a source are to verify against the model card before use.

| Model | Size | Note |
|-------|------|------|
| Qwen3.5 | 0.8B, 2B | Apache 2.0, 201 languages and dialects stated, include a vision encoder; the 0.8B card warns of thinking loops [S77](sources.md#s77). Not yet tried here |
| Dhir 2B | 2B | Apache 2.0, Indian languages, needs its own llama.cpp branch to serve [S57](sources.md#s57). Not tried for training |
| SmolLM2 | 135M, 360M, 1.7B | Hugging Face's small models, built for devices; 135M is used in the project |
| Qwen2.5 | 0.5B, 1.5B | open weights, multilingual; check the licence of the size you use |
| Llama 3.2 | 1B | Meta's small model; the licence has conditions, read it |
| Phi-3-mini and Phi-4-mini | about 3.8B | Phi-4-mini is 3.8B and MIT-licensed [S46](sources.md#s46); at the upper limit for a CPU, needs plenty of RAM (measure it) |
| DistilGPT-2, GPT-Neo-125M | 82M, 125M | tiny; fine for learning the workflow, weak for real tasks |

Memory rule of thumb (to verify on your machine): full-precision training needs the weights plus gradients and
optimiser state for the trainable part plus activations. Measure peak memory instead of trusting a rule; the
project script records it.

## Tools

| Tool | Status found on 2026-10-20 |
|------|----------------------------|
| Hugging Face Transformers + PEFT | the route used in the project; works on CPU in plain PyTorch |
| bitsandbytes | not checked as a CPU training option here; whether 4-bit (QLoRA) training works on a CPU was not confirmed |
| Unsloth | per its requirements page, CPU is for chat and data recipes only; training needs an NVIDIA, AMD, Intel or Apple device [S28](sources.md#s28). The claim of a native CPU training backend was not supported |
| llama.cpp `finetune` | the old tool was removed in July 2024 [S29](sources.md#s29); the current `llama-finetune` README calls finetuning "technically functional" for FP32 models but "very much WIP", and does not mention LoRA. LoRA training there is to verify |
| MLX | built for Apple silicon; not checked as an option for this Windows PC |

## Settings that matter on a CPU

1. **Small rank.** LoRA rank 8 or 16 with alpha 16 or 32 is a common starting point (to verify for your task).
   The project uses rank 8, alpha 16 on the attention projections.
2. **Small batches.** A batch of 1 to 8 keeps memory down. Gradient accumulation gives a larger effective batch
   without the memory cost. The project uses a batch of 8 on short sequences, so it did not need accumulation.
3. **Match threads to physical cores.** Extra threads beyond physical cores can slow PyTorch down on some CPUs
   (to verify on yours). The project sets the thread count to the physical core count and records it.
4. **Short sequences.** Cost grows with sequence length. Truncate to what the task needs (the project uses 64
   tokens).
5. **WSL2 is optional.** Native Windows PyTorch works for this scale; the project ran natively. Claims that WSL2
   is faster for training are to verify.
6. **Measure, then claim.** Record training seconds, peak RAM and adapter size, and evaluate on messages the
   model never saw, with phrasings it never saw, against the un-tuned model and a larger prompted model.

## Check the base model before you train

Before any training, run a cheap gate on the base model: with the right passage in the prompt, can it read your language
and answer? A model that cannot will not be fixed by training on your text. Also:

- A closed-book model cannot be tested on text it never saw. Test with new wordings of facts it was trained on, plus a
  control group of withheld material.
- Compare with retrieval. In our study, retrieval beat fine-tuning on facts; fine-tuning changed the style and the
  cost ([results](../code/finetune-slm/README.md#part-2-marathi-question-answering-on-the-sahaj-jeevan-book)).
- On the main PC use float32: bfloat16 inference was far slower in one unrecorded trial (timing pending).
- The Google repositories for Gemma 3 are gated; the Unsloth mirrors are not, and carry the same Gemma licence. The
  Gemma terms count models made from its weights as Model Derivatives and require passing on the terms and use
  restrictions when you distribute one; outputs alone are not derivatives ([S32](sources.md#s32)). Read the terms before
  sharing an adapter.
