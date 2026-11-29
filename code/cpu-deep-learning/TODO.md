# TODO (cpu-deep-learning)

Open actions only, one line each. Results live in `README.md`.

- [ ] LSTM parameter-count test fails (156,961 > 100,000), as it did in AIOOLL: shrink the model (for example
  `lstm.hidden_dim` in `config.yaml`) or raise the bar in `tests/test_dl.py`. Author's choice.
- [ ] Time `python cpudl.py` (training and peak RAM) on a named device, such as the old laptop; record it in the README.
