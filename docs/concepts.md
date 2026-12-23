# Concepts and limits

Short definitions used across the repo, then where small models fell short in our runs. Terms with a figure or a quotation link to the sources entry that supports it.

## Frugal AI
Getting the most useful outcome from the least compute, money, energy and data. The Frugal AI Hub glossary
defines it as an approach that "maximizes environmental and societal impact with minimal resources"
([S1](sources.md#s1)).

## Small language model (SLM)
A language model small enough to run on a laptop, single-board computer or phone. This repo works mainly
with models of roughly 0.5B to 4B parameters. The exact models used are recorded with each benchmark result,
not assumed here.

## Quantisation
Storing model weights in fewer bits (for example 4-bit instead of 16-bit) to cut memory and speed up CPU
inference, at some cost in quality. GGUF is the file format used by llama.cpp, Ollama and LM Studio (to verify).
Typical names such as `Q4_K_M` describe the scheme. How much quality is lost depends on the model and task,
so this repo measures it per recipe and does not assume it.

Reading a name ([S59](sources.md#s59)): `Q4` is about 4 bits per weight; `K` is the K-quant scheme (weights stored in
blocks, each with its own scale); `S`, `M`, `L` are small, medium and large mixes (the more sensitive layers keep more
bits as the letter grows); `IQ` is a newer family for 2 to 4 bits, with `XXS` and `XS` the smallest tiers. A name such as
`Q6_K_L` may be a vendor label (to verify).

Fewer bits means a smaller file, and CPU decoding is mostly limited by how fast the weights can be read from memory, so a
smaller file is usually faster and lighter, with some loss of quality. Measured here: Dhir 2B on the i7-1255U ran at
21.4 tokens per second as Q4_K_M and 16.1 as Q8_0 (`code/dhir-server/README.md`, 2026-11-14). Compare the same model only:
across models, size is not the whole story.

## BM25
A keyword-scoring method for retrieval, the successor of TF-IDF. A note scores higher when it contains the question's
words, rare words count for more than common ones, repeated words give a diminishing gain, and long notes are
normalised. It matches words, not meaning: no embeddings, no cosine similarity, so it misses a reworded question.
Here it is LangChain's `BM25Retriever` (`rank-bm25`), see `code/quantum-wiki/qwiki/retrieval.py`.

## Knowledge distillation
Training a small "student" model to imitate a larger "teacher". Example from the literature: MoScNet, which
transliterates Modi script to Devanagari; the authors claim a 163-fold reduction in parameters
([S4](sources.md#s4)). That is the authors' claim on their dataset, not a general rule.

## Pruning
Removing weights or structures that contribute little, to shrink a model. Mentioned for completeness; not a
focus of this repo.

## Retrieval-augmented generation (RAG)
Answering from a local document collection: split documents into chunks, embed them, store the vectors,
retrieve the closest chunks for a question, and give them to the model with the question. Lets a small model
answer from a large private corpus without retraining.

## Token and context window
A token is the unit of text a language model reads and writes (a word, part of a word or a symbol). The
context window is the amount of text, in tokens, the model can take into account at once. Token counts
matter for cost, speed and memory; the link to energy is to be measured here, see
[token_frugality.md](token_frugality.md). Sarvam reports Indian-language text needs more tokens for the same
question ([S3](sources.md#s3)).

## KV cache
Keys and values stored for tokens already processed, so the model need not recompute them for each new
token. It takes memory per request and grows with context length ([S16](sources.md#s16)).

## Speculative decoding, mixture of experts, state space models
Short definitions with the sourced figures are in [token_frugality.md](token_frugality.md)
([S15](sources.md#s15), [S18](sources.md#s18), [S17](sources.md#s17)).

## Frozen encoder plus small head (probe)
A large model (the encoder) is trained once and then kept frozen, so its weights do not change. A small
part is trained on top of its outputs for one task: a linear layer (a "linear probe") or a small attention
block (an "attentive probe"). Papers use this to evaluate how good the encoder's representations are
([S20](sources.md#s20), [S21](sources.md#s21)). Why it may suit frugal work: only the small head needs
training data and compute. The encoder itself still has to be run at inference, so it is not free on small
hardware (to measure).

## JEPA
Joint-Embedding Predictive Architecture: a self-supervised method that learns by predicting the
representation of hidden parts of an input from the visible parts, instead of predicting pixels. Examples
fetched for this repo: I-JEPA for images ([S19](sources.md#s19)), V-JEPA 2 for video ([S20](sources.md#s20))
and LeJEPA, a training objective with a theory for it ([S21](sources.md#s21)).

## Edge and offline
Running where the data is, without needing the internet at run time. The point is privacy, latency, cost and
resilience, not only speed.

## Runtimes used here
- Ollama and LM Studio: local servers that run GGUF models (both are built on llama.cpp-style runtimes; to verify).
- llama.cpp: the underlying CPU inference engine.
- Others to evaluate later: ONNX Runtime, LiteRT (the successor to TensorFlow Lite; to verify) for phones.

## Where small models fall short, and what to do

From our own runs (one machine, small samples: read as hints, not rules). Sources of the runs:
`code/workflow-agent/README.md`, `code/dhir-server/README.md`, `code/common/benchmarks/results/`.

| Limit seen | Evidence | What to do |
|------------|----------|------------|
| Gemma 2 2B never called a tool through the standard interface | 0 of 5 tries, 2026-10-19 | Use a model that does: Qwen3 1.7B called it 5 of 5; Dhir 2B called a tool when asked (2026-11-14). Or use a text ReAct loop, where the model writes an Action line and code runs the tool. Test your own model. |
| Wrong number comparison ("10.2 is higher than 11.4") | 5 of 5 tries, stub data | Let code compare; the model only words the result (right in 5 of 5). |
| Two-city comparison wrong with a text ReAct agent | 5 of 5 wrong | Use a fixed workflow: code decides the steps, the model words the answer (5 of 5 right). |
| Hidden thinking uses the token budget | Qwen3 1.7B spent 126 of 128 tokens | Turn thinking off (`/no_think` for Qwen3) or raise the budget. Dhir has no such switch. |
| Dhir 2B calls the same tool again after a tool result | Q4_K_M after every result, 2026-11-14 | Wrap the result as JSON and leave the tools out of that one turn. A handful of trials only. |
| Reworded questions are missed by keyword retrieval | 34 percent right on paraphrases, every model | Add embeddings or a hybrid retriever; compare them, do not assume the hybrid wins. |
| Evidence is thin | one machine, one day; nothing evaluated on real Hindi or Marathi speech | Repeat on your own device and report the median and range. |
