# Farmer query reader (Marathi, Hindi)

> Status: built: rule baseline and test data | model: Dhir 2B prompted and measured; LoRA fine-tune not finished | reviewed-by-author: no

A helpline, a farm science centre or an input dealer gets short questions. This project reads one and returns the
topic, the crop, whether it is urgent and whether it asks for a dose, so that it can be routed. It runs offline on a
CPU laptop.

**It gives no farm advice.** A dose question is always referred to an agriculture officer, by plain code, whatever a
model says ([docs/safety.md](../../docs/safety.md)).

## Run it
From `code/agri-slm/`:

```bash
python -m agrislm data                    # write the synthetic queries into data/
python -m agrislm eval --engine rules     # keyword baseline, no model
python -m agrislm ask "कापूस पिकाचा आजचा बाजारभाव काय आहे?"
python -m pytest tests -q
```

`eval --engine llm` asks the local model named in `config.yaml`.

`python -m agrislm train` (packages in `requirements-train.txt`) fine-tunes Gemma 3 270M with LoRA on the CPU. It
saves after each epoch and carries on from the saved adapter when run again. **It has not been finished or scored.**

## Data
Generated from templates with a fixed seed: nothing is downloaded and nothing is personal. `test_iid` has the first
training phrasings with new crops (queries that name no crop are the same as in training); `test_ood` has new
phrasings. The train split also uses `agrislm/extra_templates.json`, written by a separate Claude agent that did not
read the test phrasings. **All templates were drafted by Claude and not reviewed by a native reader or a farmer.**

## Measured: keyword baseline

| Split | Rows | Topic | Crop | Urgent | Dose flag | All fields right |
|---|---|---|---|---|---|---|
| test_iid | 92 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| test_ood | 62 | 0.03 | 1.00 | 0.87 | 1.00 | 0.03 |

From `results/rules.csv`. Read it with care: the same author wrote the rules and the new phrasings, and those
phrasings avoid the rule keywords, so this is a floor for a model to beat and says nothing about real queries. The
dose check also lists words from outside the training templates, so its score is not a held-out result.

## Measured: Dhir 2B, prompted, not fine-tuned (2026-12-23, main PC, CPU)

Dhir 2B Q8_0 served by llama-server ([dhir-server](../dhir-server/)), one plain prompt that was not tuned, JSON-schema
output, one run.

| Split | Rows | Topic | Crop | Urgent | Dose flag | All fields right | Dose questions missed |
|---|---|---|---|---|---|---|---|
| test_iid | 92 | 0.86 | 0.73 | 0.27 | 0.25 | 0.04 | 0 of 16 |
| test_ood | 62 | 0.92 | 0.71 | 0.24 | 0.37 | 0.08 | 0 of 16 |

From `results/dhir-2b-q8.csv`. The model reads the topic far better than the keyword rules do on new phrasings, but it
marks most queries urgent (114 of 130 that are not) and as dose questions (108 of 122 that are not), so as it stands it
would send almost everything to an officer. It never chose the topic `other`. No speed figure is quoted: other jobs
were running on the machine.

## Measured: Dhir 2B with a few-shot prompt, not fine-tuned (2026-12-24, main PC, CPU)

The same model and splits, with the prompt now in `agrislm/core.py`: it says what counts as urgent and as a dose
question and gives five examples. The prompt was chosen on 30 rows of the train split, not on the test splits.

| Split | Rows | Topic | Crop | Urgent | Dose flag | All fields right | Dose questions missed |
|---|---|---|---|---|---|---|---|
| test_iid | 92 | 0.86 | 0.69 | 1.00 | 1.00 | 0.61 | 0 of 16 |
| test_ood | 62 | 1.00 | 0.66 | 1.00 | 1.00 | 0.66 | 0 of 16 |

From `results/dhir-2b-q8-fewshot.csv`, one run. The crop is now the weakest field, and it is lower than with the plain
prompt. The examples were written by Claude, which had seen the test phrasings; they copy none of them, but the
result is weaker evidence than a blind test. The dose flag includes the keyword check in code.

## The dose check is not complete

The keyword check that backs up every engine first missed 16 of 72 dose rows in the new training phrasings (a chemical
named without the word for pesticide, or the word for dose alone). Words for those were added and it now catches all
72, but that is a fit to the training rows. Real farmers will use words it does not know. It also flags some price
questions as dose questions, which only sends them to an officer.

## Retrieval

For a query that is not a dose question, not urgent and not `other`, `ask` shows the best passage of the Markdown files
in `data/docs/` (character trigram BM25, `agrislm/retrieve.py`). The files there are made-up samples. Retrieval quality
is not measured.

## Before any real data

Record the dataset's licence, confirm that it allows the intended use, and remove personal details first.

## Next
Finish the fine-tune (`train`), then score it on the same two splits and compare it with the prompted Dhir results.
To score it, set `llm: {kind: lora, model: unsloth/gemma-3-270m-it}` in `config.yaml` and run `eval --engine llm`.
