# Farmer query reader (Marathi, Hindi)

> Status: built: rule baseline and test data | model: not trained, not run | reviewed-by-author: no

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

`eval --engine llm` asks the local model named in `config.yaml` (not run yet).

## Data
Generated from templates with a fixed seed: nothing is downloaded and nothing is personal. `test_iid` has the training
phrasings with new crops; `test_ood` has new phrasings. **The templates were drafted by Claude and not reviewed by a
native reader or a farmer.**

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

## Before any real data

Record the dataset's licence, confirm that it allows the intended use, and remove personal details first.

## Next
Try a better prompt (say what counts as urgent and as a dose question, with examples), then fine-tune, on the same two
splits.
