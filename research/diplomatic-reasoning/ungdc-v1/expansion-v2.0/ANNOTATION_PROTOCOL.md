# TACITUS annotation protocol 1.0 — evidence, attribution and scope

Frozen development specification, not independently reviewed. A claim is evaluated against supplied passages at its stated actor, object, time, attribution, modality, polarity, condition and scope. Preserve source identifiers and exact evidence in the audit record. Do not infer state continuity from a country code. Consult wider source context where needed and record that fact.

## Textual entailment labels
- **Supported:** supplied evidence establishes the claim at its stated scope, including attribution, tense, modality and conditions. An accurately attributed allegation may be supported even if its real-world truth is unknown.
- **Contradicted:** the evidence directly establishes an incompatible claim at the same actor, object, time and scope. Silence, a different topic and an incomplete record are not contradiction.
- **Not established:** neither supported nor directly contradicted, including missing conditions, uncertain coreference, omitted actor, unverified implementation and overgeneralization.
- **Invalid/ambiguous:** ill-posed or compound claim lacking a unique interpretation, or insufficient context for reliable adjudication. Exclude from scored sets; retain reason.

## Scope controls
Reported ratification is evidence of a speaker's report, not independent proof of deposit or implementation. An appeal does not establish compliance. A draft does not establish adoption. A legal assertion is not an authoritative legal ruling. Shared cues on different issues do not establish contradiction. A stated change is not proof of changed conduct or private preference.

## Review and release
Two authenticated independent reviewers assess evidence, label, scope and rationale; a separate adjudicator resolves disagreements. Retain original judgments, agreement statistics, rights, exact source spans, grouped splits, contamination checks and authorized release manifest. Keep public development diagnostics outside private evaluation. Never transfer deterministic exact-membership labels to semantic entailment tasks. Current records remain quarantined.
