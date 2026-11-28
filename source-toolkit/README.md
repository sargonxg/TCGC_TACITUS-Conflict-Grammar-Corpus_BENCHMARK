# TACITUS Source Toolkit

Analyze an English passage in three ways. **Evidence** scores how the passage relates to a claim. **Actors** marks exact named spans. **Events** finds trigger mentions and proposes participants for individual triggers.

[Source Lab](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab) · [Model and dataset collection](https://huggingface.co/collections/Giuliocc/tacitus-source-toolkit-6b0b0d1caaaa15fadc889d78) · [Civic benchmark](https://huggingface.co/datasets/Giuliocc/tacitus-civic-benchmark)

## Try it

The Source Lab runs compact models in your browser. User passages stay in the tab. When you know which event matters, select its trigger words in Events and choose the type to focus participant suggestions on that occurrence. Use the [local setup](LOCAL.md) for the higher-capacity Evidence and Actors baselines. For an offline Events CLI, download the Events bundle. Node 20 or later runs the published quantized weights.

```sh
hf download Giuliocc/tacitus-events-base \
  --revision 50526d0b154d5476ddf5b9be5553bf34793824be \
  --include model.json role-ranker.json inference.js role_cli.cjs \
  --local-dir build/events
echo '{"text":"Residents protested and the council requested a review."}' \
  | node build/events/role_cli.cjs
```

Event participant spans are experimental. On the internal MAVEN-ARG holdout, span-and-role F1 went from 0.072 to 0.096 with detected triggers. Precision remained near 8%. The civic benchmark is provisional and separate from training. Event assertion status is unknown in the model output.

## Reproduce or extend

The [local setup](LOCAL.md) describes environment and training commands. Use pinned [model and corpus revisions](tacitus_nlp/sources.json), the [civic rubric](research/civic/CIVIC_RUBRIC.md), and [role evaluation](docs/events-ranker-v0.3.json) to compare results. The [window experiment](docs/EVENTS_WINDOW_EXPERIMENT.md) records the measured coverage and scoring tradeoff. The [roadmap](research/ROADMAP.md) specifies which experiments need better span coverage or annotation before promotion.

Run `python -m unittest discover -s tests -v` after installing the project requirements. Release weights and upstream corpora are distributed through the linked Hub repositories and their respective terms.
