"""Explicit model-proposed semantic review of 24 selected authentic passages.
No human adjudication. These are judgments about the supplied excerpt, not the truth of a statement.
"""

import gzip
import json
import pathlib

p = pathlib.Path(__file__).parent
specs = [
    (
        "IND:72:2017:reported_action:8840",
        "reported_action",
        "India",
        "Establishment of scientific and technical institutions",
        "The speaker reports establishment, not independent evidence of their quality.",
    ),
    (
        "KNA:65:2010:reported_action:2323",
        "reported_action",
        "Saint Kitts and Nevis / collective we",
        "Establishment of a solid foundation",
        "The reported foundation is abstract, not a specific institutional action.",
    ),
    (
        "MCO:72:2017:opposition:1137",
        "opposition",
        "Monaco",
        "Irresponsibility of those exposing humankind to disaster",
        "Condemnation is a public stance, not an announced enforcement measure.",
    ),
    (
        "CUB:72:2017:opposition:13637",
        "opposition",
        "Cuba",
        "Double standards in combating terrorism",
        "Explicit rejection of double standards; does not establish compliance.",
    ),
    (
        "GNQ:66:2011:conditionality:6599",
        "general_conditional_claim",
        "Equatorial Guinea",
        "Political development depends on economic development",
        "General causal/conditional assertion, not a conditional diplomatic promise.",
    ),
    (
        "MLT:68:2013:conditionality:13042",
        "general_conditional_claim",
        "Malta / collective we",
        "Achieving targets requires listening to and involving represented people",
        "Necessary condition asserted, not a negotiated commitment.",
    ),
    (
        "AND:70:2015:expressed_support:13336",
        "expressed_support",
        "Andorra",
        "President Hollande\u2019s appeal for outstanding COP contributions",
        "Explicit endorsement of an appeal; no new obligation follows from this cue.",
    ),
    (
        "ECU:70:2015:expressed_support:13523",
        "expressed_support",
        "Ecuador",
        "Recent agreements between Colombian Government and FARC",
        "Welcomes the agreements; does not imply that Ecuador is a signatory.",
    ),
    (
        "ESP:66:2011:attribution:14550",
        "attributed_claim",
        "UN Secretary-General (as reported by Spain)",
        "Valencia base facilitates UN work and safety",
        "Reported attribution; do not independently verify the predicted effects.",
    ),
    (
        "NIC:70:2015:attribution:811",
        "attributed_quotation",
        "Rubén Darío (as quoted by Nicaragua)",
        "Appeal for peace",
        "Quotation of a poet; not a new state negotiating commitment.",
    ),
    (
        "USA:72:2017:temporal_change:6402",
        "stated_position",
        "United States",
        "Rejection of one-sided deals perceived as disadvantageous",
        "Rhetorical shift marker; prior policy or actual change not established by this passage.",
    ),
    (
        "COD:66:2011:temporal_change:4423",
        "general_temporal_claim",
        "Democratic Republic of the Congo",
        "The world has changed greatly over 66 years",
        "General historical claim; not a change in a specific diplomatic position.",
    ),
    (
        "LBY:66:2011:normative_position:11488",
        "normative_position",
        "Libya",
        "Respect for international instruments, norms and principles",
        "Normative assertion; no determination of legal bindingness.",
    ),
    (
        "FRA:66:2011:normative_position:643",
        "negated_normative_position",
        "France / collective we",
        "No right to disappoint the hopes of Arab peoples",
        "Negation precedes the lexical cue; not an affirmative right.",
    ),
    (
        "MCO:66:2011:uncertainty:5027",
        "uncertainty",
        "Monaco / collective we",
        "Whether all nuclear energy risks can eventually be controlled",
        "Explicit epistemic uncertainty, not a prediction of impossibility.",
    ),
    (
        "MHL:67:2012:uncertainty:7131",
        "uncertainty",
        "Marshall Islands",
        "Whether distant-water fishing nations will continue cooperation",
        "Future behavior explicitly unresolved.",
    ),
    (
        "ZWE:67:2012:constraint:9121",
        "asserted_institutional_constraint",
        "Zimbabwe",
        "Absence of intergovernmental mandates for concepts criticized by speaker",
        "Attributed assertion; do not treat legal mandate status as independently verified.",
    ),
    (
        "JAM:71:2016:constraint:4323",
        "asserted_economic_constraint",
        "Jamaica",
        "Lack of spare capacity limits immediate growth effects of reforms",
        "Speaker\u2019s causal economic assessment, not independent evidence.",
    ),
    (
        "AZE:73:2018:commitment:6202",
        "reaffirmed_commitment",
        "Azerbaijan",
        "Strengthening democracy and protecting human rights",
        "Reaffirmation of a public commitment; does not establish performance or binding force.",
    ),
    (
        "MOZ:71:2016:commitment:5843",
        "reaffirmed_commitment",
        "Mozambique",
        "Purposes and principles of the UN Charter",
        "Reaffirmed political commitment; do not infer specific new obligations.",
    ),
    (
        "ECU:69:2014:announced_intention:12371",
        "announced_intention",
        "Ecuador",
        "Working with African partners for mutual benefit",
        "Intention to cooperate, not evidence of implementation.",
    ),
    (
        "GAB:69:2014:announced_intention:3719",
        "announced_intention",
        "Gabon",
        "Devoting greater efforts to education and training in the short term",
        "Prospective intention, not completed investment.",
    ),
    (
        "QAT:73:2018:request:9535",
        "request",
        "Qatar",
        "Other countries joining efforts to combat cholera in Yemen",
        "Appeal to others, not acceptance by those countries.",
    ),
    (
        "ATG:69:2014:request:13345",
        "request",
        "Antigua and Barbuda",
        "Collective rapid international action against Ebola",
        "Public request, not proof that the requested action occurred.",
    ),
]
with gzip.open(p / "review_candidates.jsonl.gz", "rt", encoding="utf-8") as f:
    rows = {r["id"]: r for r in map(json.loads, f)}
with (p / "semantic_seed.jsonl").open("w", encoding="utf-8") as f:
    for i, (suffix, label, actor, target, rationale) in enumerate(specs, 1):
        r = rows["ungdc-v14:" + suffix]
        r = {
            **r,
            "id": "ungdc-semantic-v1:" + str(i).zfill(3),
            "candidate_id": r["id"],
            "semantic_label": label,
            "actor_proposed": actor,
            "target_proposed": target,
            "rationale": rationale,
            "annotation_status": "model_proposed_contextual_review",
            "review_status": "pending_independent_review",
        }
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("24 contextual semantic proposals saved")
