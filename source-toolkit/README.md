# TACITUS Source Toolkit

Analyze an English passage in three ways. **Evidence** scores how the passage relates to a claim. **Actors** marks exact named spans. **Events** finds trigger mentions and proposes participants for individual triggers.

[Source Lab](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab) · [Model and dataset collection](https://huggingface.co/collections/Giuliocc/tacitus-source-toolkit-6b0b0d1caaaa15fadc889d78) · [Civic benchmark](https://huggingface.co/datasets/Giuliocc/tacitus-civic-benchmark)

## Try it

The Source Lab runs compact models in your browser. User passages stay in the tab. When you know which event matters, select its trigger words in Events and choose the type to focus participant suggestions on that occurrence. Use the [local setup](LOCAL.md) for the higher-capacity Evidence and Actors baselines. The offline runner uses Python 3.12 to fetch weights and Node 20 or later to run them. The downloader verifies all four files against a [pinned manifest](contracts/models.lock.json). After download, inference needs no network.

```sh
python -m research.fetch_models
python -m research.fetch_models --check
echo '{"task":"evidence","text":"The council postponed the hearing.","claim":"The hearing was postponed."}' | node tacitus.cjs
echo '{"task":"actors","text":"Angela Merkel spoke in Berlin."}' | node tacitus.cjs
echo '{"task":"events","text":"Residents protested and the council requested a review.","include_participants":true}' | node tacitus.cjs
```

Use `node tacitus.cjs --jsonl < requests.jsonl > results.jsonl` for batch use. Blank lines are skipped. Errors include their one-based input line numbers. A batch with invalid rows exits with code 2 after processing the remaining rows. See the [request](contracts/request.schema.json) and [result](contracts/result.schema.json) schemas. Event participant scan status distinguishes disabled, scored, and capped. Span offsets are Unicode code points, with an exclusive end.

Event participant spans are experimental. On the internal MAVEN-ARG holdout, span-and-role F1 went from 0.072 to 0.096 with detected triggers. Precision remained near 8%. The civic benchmark is provisional and separate from training. Event assertion status is unknown in the model output.

## Reproduce or extend

The [local setup](LOCAL.md) describes environment and training commands. Use pinned [model and corpus revisions](tacitus_nlp/sources.json), the [civic rubric](research/civic/CIVIC_RUBRIC.md), and [role evaluation](docs/events-ranker-v0.3.json) to compare results. The [window experiment](docs/EVENTS_WINDOW_EXPERIMENT.md) records the measured coverage and scoring tradeoff. The [selective retrieval report](docs/SELECTIVE_ROLES.md) records a small recall improvement and its precision cost. The [roadmap](research/ROADMAP.md) specifies which experiments need better span coverage or annotation before promotion.

Run `python -m unittest discover -s tests -v` after installing the project requirements. Verify the public release with `python -m research.civic.verify_release` and `python -m research.smoke_release` after fetching the compact models and installing `jsonschema`. Release weights and upstream corpora are distributed through the linked Hub repositories and their respective terms.
