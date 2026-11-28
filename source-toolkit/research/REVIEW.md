# TACITUS v0.2.0 review

The development split selected features, thresholds, and margins. The final upstream test was used to report the quantized release models. Original civic examples provide a separate diagnostic exercise. They have no independent human review and are too small to establish domain quality.

## 1. Could repeated material inflate test results?

Yes. The first converter stopped at the first cross-split conflict and produced no complete audit. The release now keeps official partition precedence, removes conflicting groups and duplicate inputs, and publishes row manifests and exclusion counts. VitaminC checks page, case, FEVER identifier, normalized claim, and exact passage–claim hash. Few-NERD checks exact and normalized token sequences. Its public token version lacks article IDs, so the remaining possibility of article overlap is disclosed.

## 2. Does Evidence actually read its source?

The development macro-F1 of the claim-only ablation was 0.280, compared with 0.473 for the source-aware compact model. The source-aware model scored 0.479 on 54,668 test pairs. Temperature scaling and a development-selected review threshold yielded 14.4% coverage and 84.4% accepted accuracy on that test. The Space shows the score and a review flag and warns that the baseline is experimental. Calibration on VitaminC does not establish calibration for TACITUS source material.

## 3. Is the Evidence browser model sufficient for harder cases?

No. Its civic diagnostic score is substantially lower than the untouched DeBERTa baseline. The CPU neural adapter instead uses frozen quantized NLI scores with a learned head. On a matched sample of 1,400 VitaminC test pairs, its macro-F1 was 0.581, compared with 0.564 for unchanged DOXA and 0.518 for the untouched small encoder. The head and CPU loader are released separately from the browser model. This test supports evaluating the neural adapter further. Independent and broader domain testing is still needed.

## 4. Are actor boundaries reliable?

Context and BIO tags increased exact-span development F1 from 0.229 for token identity to 0.423. The quantized browser model scored 0.424 on test. Few-NERD offsets refer to source reconstructed with single spaces. The runtime retains original offsets on user text and uses Unicode code points. Python and browser logits were compared from the same quantized weights on accented and astral-character input. The untouched GLiNER baseline remains a stronger local option on the small civic diagnostic set.

## 5. Can Events identify what happened and who participated?

These models predict text mentions. Assertion status remains unknown, including reported and denied events. Trigger micro-F1 rose from 0.600 for token identity to 0.631 with context on development and scored 0.655 on the internally held-out test subset. Participant F1 was 0.095 with gold triggers and 0.072 with predicted triggers. The browser therefore leaves participants off by default. Experimental participant proposals are constrained to observed type-specific roles and an exact ±90-token window around each trigger.

## 6. Can someone run or reproduce this release?

The Space now analyzes new passages entirely in the browser, with independently identified model revisions, exact source highlighting, and JSON download. It retains the earlier saved examples. Model and dataset repositories publish evaluation artifacts, named input revisions, source checksums, reconstruction instructions, and original diagnostic rows. No paid compute was used.

## Follow-on experiments

Collect independently reviewed English civic and conflict passages by document and scenario before claiming domain performance. Keep that test frozen. Compare a trainable Evidence encoder against the frozen neural head with paired uncertainty estimates. For Actors, fine-tune a contextual span encoder with target labels and compare against untouched GLiNER on the same grouped domain benchmark. For Events, prioritize trigger-conditioned structured candidate extraction and a confusion analysis by type before promoting participant roles. Benchmark one bounded GPU compatibility pilot only when GPU capacity and a spending cap are confirmed. Size subsequent runs from observed throughput and validate reload before release.
