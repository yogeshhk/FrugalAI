# Recipe: offline wiki Q&A

> Status: built: yes | measured: retrieval yes, answer scoring run once, from `code/dhir-server/` (see its README) | reviewed-by-author: no (the question sets were drafted by Claude)
> | needs LM Studio: only for `ask`, embeddings and answer scoring; `index`, `search`, `eval` and the tests need none

Ask questions of a folder of markdown notes (an Obsidian or Logseq vault, or any folder of `.md` files)
using a small local model. No cloud, and no GPU needed (retrieval is pure Python; the small model runs on a
CPU). The model only sees the few note passages retrieved for each question.

How it differs from the other retrieval project: [`../quantum-wiki/`](../quantum-wiki/) answers questions over one
structured PDF (tables and a topic tree) with plain code first and retrieval only as a fallback, on a LangChain stack. This
recipe is the plain version for any folder of notes: hand-written BM25, no framework, nothing to install beyond the
standard scientific packages. Start here for text notes; start there when the answer sits in a table.

## How it works

1. **Index.** Notes are split by heading and paragraph into chunks of at most 800 characters. A manifest of
   file modification times means only new or changed notes are re-read. While running, `WikiRag.add_note` saves a
   new note and indexes it at once; `WikiRag.add_document` indexes pasted text without writing a file (it lasts as
   long as the index).
2. **Retrieve.** BM25 ranks chunks by word match. It is pure Python and needs no model, so it costs almost
   nothing on an old laptop. Optionally, embeddings from the backend (for example nomic-embed-text in LM
   Studio) are fused with BM25 by reciprocal rank fusion.
3. **Route.** Plain arithmetic goes to a safe calculator and never reaches the model. Everything else goes
   to retrieval.
4. **Answer.** The top chunks (capped at about 2400 characters) go to a small local model with the rule
   "answer only from the notes, else say you could not find it".

BM25 is the default, with no extra dependencies, because it is light, easy to test and works well for personal
notes. Dense search stays an option. Hindi and Marathi words are tokenised as whole words.

## Demo page
`streamlit run app.py` from `code/wiki-rag/`, in this project's conda environment, with LM Studio serving Qwen3 1.7B and
nomic-embed-text. The page works on a temporary copy of `sample_wiki/`: ask a question, see the notes it read, or add
a note and ask about it straight away. Arithmetic goes to the calculator route, not the model.

The page only draws: `wikirag/core.py` (class `WikiRag`) does the work, and `config.yaml` chooses the models
(`kind: http`, `llama_cpp` or `fake` for the answer model; `http`, `llama_cpp`, `hash` or `none` for embeddings), the
notes folder and top-k. `WIKIRAG_CONFIG` names another config file.

| File | Role |
|------|------|
| `config.yaml` | choices: notes folder, top-k, answer model, embedding model |
| `wikirag/config.py` | loads the config (env variables `FRUGALAI_*` still win) |
| `wikirag/core.py` | `WikiRag`, the one class the page and tests use |
| `../common/frugalai_common/embedder.py` | embedding kinds behind one callable (shared by every project) |
| `app.py` | Streamlit page |
| `wikirag/index.py`, `bm25.py`, `router.py`, `answer.py` | index, search, calculator route, prompt |

![A note added on the page and found at once](../../docs/images/frugal_wiki_newnote.png)
*Image file: ../../docs/images/frugal_wiki_newnote.png*

## Run it

From `code/wiki-rag/`. Only the train-ticket `ask` line needs a model server (LM Studio on port 1234, or `--backend ollama`):

```bash
python -m wikirag index sample_wiki
python -m wikirag search sample_wiki "mango watering" -k 2
python -m wikirag ask sample_wiki "Which coach and seat is my train ticket for?" --model qwen/qwen3-1.7b --no-think
python -m wikirag ask sample_wiki "What is 12 * (3 + 4)?" --model qwen/qwen3-1.7b   # calculator, no model call
python -m wikirag watch sample_wiki --interval 5           # re-indexes when notes change
python -m wikirag eval sample_wiki --questions eval/questions.json
```

Add `--embed-model <embedding model id>` to `index`, `search`, `ask` or `eval` to turn on fused dense search.
The index is stored in `<wiki>/.wikirag/index.json` and is safe to delete.

Caveat: `--backend ollama` has never been run against a live Ollama server. The Ollama backend is covered by offline
tests of its reply parsing only; treat it as untested until someone runs it (and reports back).

A question that is plain arithmetic goes to the calculator. A date or an ID written without spaces, such as
`2026-10-19` or `123-456-7890`, is looked up in the notes instead; write `2026 - 10 - 19` to subtract.

## Measured on 2026-10-19 (main PC, LM Studio, Qwen3 1.7B Q4_K_M; not a frugal-tier device)

That PC has a small NVIDIA GPU (GeForce MX570, 2 GB) which LM Studio used for part of the model, so any
speed figure from it is GPU-assisted and not a CPU-only result. The retrieval figures below do not depend on
the GPU.

| Check | Result |
|-------|--------|
| Retrieval, 10 sample questions, BM25 only | hit@1 = 1.00, hit@3 = 1.00 (`results/sample_retrieval.csv`, recomputed 2026-10-25) |
| Retrieval, same questions, BM25 + nomic embeddings | hit@1 = 1.00, hit@3 = 1.00 (rerun 2026-11-30 on the same PC, `results/sample_retrieval_fused_2026-11-30.txt`) |
| Retrieval time per question | under 1 ms (BM25, 6 small notes; the slowest of the 10 questions took 0.39 ms, `results/sample_retrieval.csv`) |
| Grounded answers checked by hand | pending (an earlier hand check; nothing was saved, so no count is given) |
| Dell and Raspberry Pi | not measured yet |

The sample wiki is small, made up and easy, so these numbers show the pipeline works. They do not show
how it performs on a real vault. Build a larger evaluation from your own notes before drawing conclusions.

## Harder evaluation (own questions, own vault)

`eval/build_eval.py` builds `eval/vault/` (8 notes, 32 made-up facts) and `eval/qa.json` (72 questions):
32 **lexical** questions that reuse the note's words, 32 **paraphrase** questions that ask the same thing in
other words, and 8 **unanswerable** ones whose right answer is "not in the notes". Everything is made up, so
the answers are known. Run it from `code/wiki-rag/`:

```bash
python eval/build_eval.py
python -m wikirag bench eval/vault --qa eval/qa.json --embed-model text-embedding-nomic-embed-text-v1.5
python -m wikirag bench eval/vault --qa eval/qa.json --embed-model text-embedding-nomic-embed-text-v1.5 --model qwen/qwen3-1.7b --no-think
```

The first form scores retrieval only (BM25, dense and fused). Adding `--model` also scores the answers: whether
the expected text appears, and whether an unanswerable question gets an honest refusal. Results go to
`results/bench.csv` and `results/bench_answers.json`.

Retrieval, measured on 2026-10-20 on the main PC (k = 3, embeddings from nomic-embed-text-v1.5 served by LM Studio):

| Mode | Lexical hit@1 | Paraphrase hit@1 | Paraphrase hit@3 | All questions MRR |
|------|---------------|------------------|------------------|-------------------|
| BM25 only | 1.00 | 0.22 | 0.34 | 0.64 |
| Dense only | 0.97 | 0.81 | 0.94 | 0.93 |
| BM25 + dense (fused) | 1.00 | 0.69 | 0.91 | 0.91 |

BM25 alone is perfect when the question shares words with the note and weak when it does not, which is the
case for dense search. On this vault, fusing did slightly worse than dense alone on paraphrases (the lexical
side adds noise there); with only 32 paraphrase questions the gap is small, so do not read much into it.
Retrieval time with embeddings was about 2.2 s per question, almost all of it the embedding call to the LM
Studio server while another job was using the CPU, so it is not a clean speed figure. BM25 took under 1 ms.

Rerun on 2026-11-30 (same PC, i7-1255U laptop, nothing else using LM Studio): the retrieval rows came out identical to
the table above, and retrieval with embeddings still took about 2.1 s per question, so that time is the embedding
call itself, not interference from another job. The same run also scored the answers (Qwen3 1.7B in LM Studio,
context 16384, `--no-think`, fused retrieval; one run; `results/bench.csv`, `results/bench_answers.json`):

| Question kind | n | Answer correct | Honest refusal | Generation seconds per question |
|---------------|---|----------------|----------------|---------------------------------|
| Lexical | 32 | 0.938 | n/a | 5.6 |
| Paraphrase | 32 | 0.344 | n/a | 6.2 |
| Unanswerable | 8 | n/a | 0.625 | 5.2 |

Paraphrased questions are the weak spot: retrieval finds the right note for most of them (fused hit@3 0.91), but the
1.7B model then misses the answer in about two of three. Three of the eight unanswerable questions got an invented
answer instead of "not in the notes".

## Limits

- Retrieval is word-based. A question that shares no words with the right note is missed unless dense
  search is on (the tests show this on a toy example).
- Answers are only as good as the retrieved passages and the small model. Always check the cited source.
- Qwen3 may spend its token budget on hidden "thinking" for open-ended prompts. In this recipe's short,
  grounded prompts we saw none, and `/no_think` made no difference (not reproduced in-repo: no log of that
  comparison), but the `--no-think` flag is there if your model does it. The flag appends `/no_think` to the
  prompt whatever the model is, so use it with Qwen3 only.
- No file watcher dependency: `watch` polls every few seconds, which is enough for notes.

## Tests

```bash
python -m pytest code/wiki-rag/tests -v     # from the repo root; fully offline
```

## Set up and extend
Environment: `environment.yml` here (conda, `frugalai-wiki-rag`; without conda, `requirements.txt`).

Ideas to build next: [docs/ideas.md](../../docs/ideas.md).
