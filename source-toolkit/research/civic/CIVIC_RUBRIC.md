# TACITUS Civic Benchmark rubric

This pilot contains 24 original fictional civic passages. It is separate from training. Reference labels were authored with the passages and are provisional. Independent annotation and adjudication are pending. Scores on these examples are diagnostic.

## Evidence

Judge the claim against the supplied passage. Use **supported** when the passage states or entails the claim, **contradicted** for explicit disagreement, and **insufficient information** when the passage leaves the claim open. A source reporting an allegation can support a claim about the report. Judging the underlying allegation requires evidence for the allegation itself. Dates, quantities, planned actions, and the party attributed to a statement matter.

## Actors

Return exact named spans for the eight TACITUS classes. Include the full name and institutional suffix when the source makes it part of the name. Exclude titles and surrounding determiners unless part of the formal name. Record each occurrence separately. Generic roles or pronouns may be event participants. They are outside this named actor task.

## Events

Record the shortest source span identifying an occurrence of one of the eight target event types. Keep same-type triggers separate. Include asserted, denied, reported, and uncertain mentions. Assertion status describes how the passage presents the mention. Use **asserted** when stated directly, **denied** when explicitly negated or rejected, **reported** for an attributed allegation or account, and **uncertain** for a conditional or possible event. Skip purely nominal lookalikes that do not refer to a relevant occurrence.

Participants are explicit source phrases attached to the specific trigger. Use the allowed roles from the Events data audit. Prefer the full referential noun phrase, including its determiner, where it is present. Use a verb phrase for an explicitly requested action and the source's exact noun phrase for a location. Record multiple participants in a role when the text gives each separately. Mark difficult boundaries and ambiguity in review notes. The provisional references omit some valid alternative spans.

## Review and eligibility

1. Assign every passage a persistent scenario ID. Keep multiple claims, paraphrases, and passages about the same story together.
2. Give two reviewers the corresponding `review-*.jsonl` files without reference labels or model outputs. Use lowercase snake-case labels for Evidence, the task labels in the model card for Actors, and canonical MAVEN-ARG event type and role strings for Events.
3. Have each reviewer annotate independently and record ambiguities. Validate that spans slice the immutable source using zero-based Unicode code-point offsets and an exclusive end.
4. Keep the two annotation sets and written adjudication. Measure agreement before adjudication. Preserve unresolved cases as such.
5. Freeze a reviewed file checksum before testing model candidates. Keep test scenarios out of model training and threshold tuning.
6. For non-fiction expansions, record source URL, publisher, publication date, reuse terms, and access restrictions. Use redistributable text or publish a reconstruction manifest.

The supplied benchmark records and reviewer forms contain original fictional text. They do not provide real-world performance guarantees.
