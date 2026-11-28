# Selective distant participant retrieval

The released local model scores spans near each event trigger. This experiment kept those predictions and let the wider ranker propose up to one additional distant span per role. Only spans whose normalized text also appeared within the local window were eligible. We chose the score threshold and maximum additions on development. The trigger detector and gold references were fixed.

| MAVEN-ARG detected-trigger roles | Released local | Selective additions |
|---|---:|---:|
| Development F1 | 0.0814 | 0.0864 |
| Internal holdout precision | 8.39% | 7.99% |
| Internal holdout recall | 11.14% | 12.64% |
| Internal holdout F1 | 0.0957 | 0.0979 |
| Internal holdout predictions | 8,317 | 9,915 |

The extra predictions improved recall at a precision cost. The Space keeps the local ranker. This comparison reuses the same internal holdout and needs new independently reviewed data before any deployment decision.

Use the [primary Events model](https://huggingface.co/Giuliocc/tacitus-events-base) to get the trigger detector `model.json`, local `role-ranker.json`, and experimental `experiments/role-ranker-long-window.json`. Reconstruct `PROCESSED/events` with the dataset card. Then run:

```sh
python -m research.selective_roles PROCESSED/events model.json \
  role-ranker.json experiments/role-ranker-long-window.json selective.json
```

[Per-role metrics and development profiles](events-selective-distant.json)
