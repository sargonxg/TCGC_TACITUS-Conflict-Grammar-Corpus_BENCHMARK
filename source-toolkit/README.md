# TACITUS Source Toolkit

Analyze an English passage in three ways. **Evidence** scores how the passage relates to a claim. **Actors** marks exact named spans. **Events** finds trigger mentions and proposes participants for individual triggers.

[Source Lab](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab) · [Model and dataset collection](https://huggingface.co/collections/Giuliocc/tacitus-source-toolkit-6b0b0d1caaaa15fadc889d78) · [Civic benchmark](https://huggingface.co/datasets/Giuliocc/tacitus-civic-benchmark)

## Try it

The Source Lab runs compact models in your browser. User passages stay in the tab. When you know which event matters, select its trigger words in Events and choose the type to focus participant suggestions on that occurrence. Use the [local setup](LOCAL.md) for the higher-capacity Evidence and Actors baselines. The offline runner uses Python 3.12 to fetch weights and Node 20 or later to run them. The downloader verifies all four files against a [pinned manifest](contracts/models.lock.json). After download, inference needs no network.

From `source-toolkit/`, run the same commands on Linux, macOS, or Windows:

```sh
python -m research.fetch_models
python -m research.fetch_models --check
node tacitus.cjs --input fixtures/request.json
```

The sample checks whether a passage supports the claim that a hearing was postponed. Try a different task by saving a request as a UTF-8 JSON file. The runner accepts `--input FILE` or stdin. There are no npm dependencies. `npm run analyze -- --input fixtures/request.json` runs the same example.

Use `node tacitus.cjs --jsonl --input requests.jsonl > results.jsonl` for batch use. Each request is limited to 64 KiB before parsing, excluding its line ending in JSONL. Blank lines are skipped. Errors include their one-based input line numbers. A batch with invalid or oversized rows exits with code 2 after processing the remaining rows. See the [request](contracts/request.schema.json) and [result](contracts/result.schema.json) schemas. Event participant scan status distinguishes disabled, scored, and capped. Span offsets are Unicode code points, with an exclusive end.

Event participant spans are experimental. On the internal MAVEN-ARG holdout, span-and-role F1 went from 0.072 to 0.096 with detected triggers. Precision remained near 8%. The civic benchmark is provisional and separate from training. Event assertion status is unknown in the model output.

## Reproduce or extend

The [local setup](LOCAL.md) describes environment and training commands. Use pinned [model and corpus revisions](tacitus_nlp/sources.json), the [civic rubric](research/civic/CIVIC_RUBRIC.md), and [role evaluation](docs/events-ranker-v0.3.json) to compare results. The [window experiment](docs/EVENTS_WINDOW_EXPERIMENT.md) records the measured coverage and scoring tradeoff. The [selective retrieval report](docs/SELECTIVE_ROLES.md) records a small recall improvement and its precision cost. The [roadmap](research/ROADMAP.md) specifies which experiments need better span coverage or annotation before promotion.

### Replay the compact civic pilot

From `source-toolkit/`, fetch the models above, then run:

```sh
python -m research.civic.compact_eval --output build/civic-compact.json
npm test
```

The replay downloads and verifies the six pinned [civic reference files](contracts/civic.lock.json), scores both cohorts separately, and records exact model and dataset revisions. It reports Evidence accuracy and macro-F1, exact Actor and trigger F1, and participant F1 for detected and supplied triggers. Use `--directory PATH` to replay a local copy of the pinned dataset with network access disabled. The references are provisional and neither cohort supports deployment claims.

Run `python -m unittest discover -s tests -v` after installing the project requirements. Verify only the dataset with `python -m research.civic.verify_release`, or check the schema contracts with `python -m research.smoke_release` after fetching compact models and installing `jsonschema`. Release weights and upstream corpora are distributed through the linked Hub repositories and their respective terms.
