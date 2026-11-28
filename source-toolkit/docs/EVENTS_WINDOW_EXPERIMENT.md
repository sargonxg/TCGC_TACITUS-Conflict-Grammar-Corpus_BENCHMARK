# Events span-window experiment

The released ranker can score contiguous spans up to eight tokens within 40 tokens of each trigger. We trained a second ranker with a 110-token radius and a 12-token maximum. Both use the same audited MAVEN-ARG train partition and fixed trigger detector. The broader profile samples background spans by distance. Both profiles select the threshold and span cap on development.

| Measure | Released profile | Wider profile |
|---|---:|---:|
| Development candidate coverage with known triggers | 33.7% | 56.1% |
| Development exact participant F1 with known triggers | **0.127** | 0.123 |
| Internal holdout candidate coverage with known triggers | 39.0% | 60.5% |
| Internal holdout exact participant F1 with known triggers | **0.138** | 0.126 |
| Internal holdout exact participant F1 with detected triggers | **0.096** | 0.087 |

Coverage is the share of annotated participant spans the generator can offer to the scorer. The wider candidate exposed more relevant spans and more distractors. The released profile stayed ahead on the development selection metric and remains the one used in the Space. The internal holdout is a reused regression split.

The [released-profile metrics](events-ranker-v0.3.json) and [wider-profile metrics](events-ranker-long-window.json) include per-role counts. To retrain with the same reconstructed source and baseline directories, run:

```sh
python -m research.role_ranker PROCESSED/events TRAINED OUTPUT \
  --candidate-profile long-window
```

A future candidate can retrieve distant spans selectively, using repeated entity mentions and clause or sentence cues before ranking.
