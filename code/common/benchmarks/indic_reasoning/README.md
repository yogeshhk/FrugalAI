# Marathi and Hindi reasoning check

Short word problems, eight in Marathi and eight in Hindi (`questions.json`, drafted by Claude, not reviewed by a native
reader), asked of whichever model the `reasoning` role names. Scoring is mechanical. From `code/common`:

```
python benchmarks/indic_reasoning/run.py --tag <name>
```

Measured 2026-12-25 on the main PC (Windows, CPU only), one run each, llama-server (ZenteiQ's CPU build), 8 threads.
Files in `results/`.

| Model | Marathi (of 8) | Hindi (of 8) | Note |
|---|---|---|---|
| Dhir 2B (Q8_0), not a reasoning model | 7 | 8 | best of the three |
| Qwen3 1.7B (Q4_K_M), thinking on | 5 | 7 | some long, repeating replies |
| Qwen3 1.7B (Q4_K_M), thinking off (what `models.json` gets today) | 3 | 6 | |
| Gemma 2 2B it (Q5_K_M), no thinking mode | 2 | 6 | weak in Marathi |

Sixteen questions are few: a difference of one or two is noise. Other jobs ran beside some of this, so seconds are
not speed figures. ZenteiQ also publishes `Dhir-2B-think` (Apache 2.0; GGUF Q4_K_M 1.29 GB, Q8_0 2.16 GB); it was not
on this machine and has not been run here.

The shared client sends `/no_think` to any model id containing "qwen". To let Qwen think, serve it under an alias
without that word and name the alias in the `reasoning` role (this run used `q3-think`).
