"""Original civic-domain challenge examples with exact source spans."""

import json
import sys
from pathlib import Path

SCENARIOS = [
    (
        "northbridge-vote",
        "Northbridge City Council scheduled its budget vote for Tuesday. The motion has not yet been voted on.",
        (
            "The council scheduled a budget vote for Tuesday.",
            "The council has already voted on the budget.",
            "The proposal would increase library funding.",
        ),
    ),
    (
        "riverside-count",
        "Riverside Clerk's Office confirmed that 42 ballots were accepted and another 11 were rejected.",
        (
            "The office accepted 42 ballots.",
            "The office accepted 11 ballots in total.",
            "The disputed ballots were mailed on Friday.",
        ),
    ),
    (
        "oak-library",
        "The Oak Lane Library reopened at 9 a.m. on Monday and stayed open all day.",
        (
            "The Oak Lane Library reopened Monday morning.",
            "The Oak Lane Library remained closed on Monday.",
            "The reopening followed a six-week renovation.",
        ),
    ),
    (
        "port-lease",
        "The Port Commission rejected a twelve-year lease. It approved a two-year extension to the existing agreement.",
        (
            "The commission approved a two-year extension.",
            "The commission approved the twelve-year lease.",
            "The extension includes a new cleanup provision.",
        ),
    ),
    (
        "map-hearing",
        "The Planning Board postponed Friday's hearing. The minutes identify no replacement date.",
        (
            "Friday's hearing was postponed.",
            "Friday's hearing went ahead as scheduled.",
            "The next hearing will be on November 14.",
        ),
    ),
    (
        "clinic-funding",
        "The committee authorized funding for the east clinic only. The west clinic's request was rejected.",
        (
            "The east clinic received authorization.",
            "The committee authorized the west clinic's request.",
            "The east clinic opens on April 6.",
        ),
    ),
    (
        "meter-contract",
        "The Transit Authority said it might order new fare meters. Its board explicitly declined to approve a purchase.",
        (
            "The board declined to approve a purchase.",
            "The board approved the purchase of new fare meters.",
            "The preferred supplier is Alder Systems.",
        ),
    ),
    (
        "festival",
        "The organizers cancelled the main concert but confirmed that three afternoon workshops would go ahead.",
        (
            "Three afternoon workshops were confirmed.",
            "The main concert will go ahead as planned.",
            "The workshops require advance registration.",
        ),
    ),
    (
        "inspection",
        "The Landmark Office inspected all six buildings. It issued notices for two and found no issues in four.",
        (
            "The office issued two notices.",
            "The office issued six notices.",
            "The notices included a deadline of 30 days.",
        ),
    ),
    (
        "council-report",
        "Chair Lena Ives said a consultant had recommended selling the building. The committee unanimously voted against selling it.",
        (
            "A consultant recommended selling the building.",
            "The committee voted to sell the building.",
            "The consultant charged 8,000 dollars.",
        ),
    ),
    (
        "morning-route",
        "Route 24 no longer stops at Oak Square. The service still stops at Market Street on weekdays.",
        (
            "Route 24 serves Market Street on weekdays.",
            "Route 24 still stops at Oak Square.",
            "Route 24 serves Market Street on Saturday.",
        ),
    ),
    (
        "union-statement",
        "The union said it would consider a revised proposal next week. Its statement explicitly denied announcing a strike.",
        (
            "The union denied announcing a strike.",
            "The union announced a strike.",
            "The revised proposal increases hourly pay.",
        ),
    ),
]

ACTORS_CASES = [
    (
        "municipal",
        "🗳️ Mayor Elena Mora met officials from the Northbridge Planning Department.",
        [
            ("Elena Mora", "politician"),
            ("Northbridge Planning Department", "government_institution"),
        ],
    ),
    (
        "party-publisher",
        "The Cedar Reform Party told the Westbank Gazette that delegates would meet Sunday.",
        [("Cedar Reform Party", "political_party"), ("Westbank Gazette", "media_organization")],
    ),
    (
        "civil-society",
        "The Riverside History Society and Alder Tools, Inc. opened a public exhibit.",
        [("Riverside History Society", "other_organization"), ("Alder Tools, Inc.", "company")],
    ),
    (
        "military",
        "Colonel Omar Vidal of the Army met officials in San Telmo.",
        [("Omar Vidal", "military_person"), ("San Telmo", "geopolitical_location")],
    ),
    (
        "accented",
        "Journalists at La Voz del Río spoke to Mayor Inés Álvarez in León.",
        [
            ("La Voz del Río", "media_organization"),
            ("Inés Álvarez", "politician"),
            ("León", "geopolitical_location"),
        ],
    ),
    (
        "long-agency",
        "The Office for Transit Safety and Public Infrastructure Oversight released the report.",
        [
            (
                "Office for Transit Safety and Public Infrastructure Oversight",
                "government_institution",
            )
        ],
    ),
    ("plain-negative", "A newspaper interviewed several elected officials in the capital.", []),
    (
        "company-agency",
        "The Department of Water Resources fined the firm Mossgate Glass Ltd.",
        [
            ("Department of Water Resources", "government_institution"),
            ("Mossgate Glass Ltd.", "company"),
        ],
    ),
    (
        "quoted-party",
        "“Our position is unchanged,” said River Alliance party leader Noah Ferra.",
        [("River Alliance", "political_party"), ("Noah Ferra", "politician")],
    ),
    (
        "organization-location",
        "The Lirio Bird Club registered a chapter in Minas Gerais.",
        [("Lirio Bird Club", "other_organization"), ("Minas Gerais", "geopolitical_location")],
    ),
]

EVENT_CASES = [
    (
        "repeated",
        "Residents protested on Monday and protested again on Wednesday.",
        [
            ("protested", 0, "Protest", [("Residents", "Agent")]),
            ("protested", 1, "Protest", [("Residents", "Agent")]),
        ],
    ),
    (
        "research-request",
        "The council requested that the clerk revise the report.",
        [
            (
                "requested",
                0,
                "Request",
                [
                    ("The council", "Agent"),
                    ("the clerk", "Patient"),
                    ("revise the report", "Action"),
                ],
            )
        ],
    ),
    (
        "denial",
        "The police denied that they arrested Riley.",
        [("arrested", 0, "Arrest", [("they", "Agent"), ("Riley", "Patient")])],
    ),
    (
        "signing",
        "The councils signed the River Charter in Brindle.",
        [
            (
                "signed",
                0,
                "Sign_agreement",
                [
                    ("The councils", "Agent"),
                    ("the River Charter", "Agreement"),
                    ("Brindle", "Location"),
                ],
            )
        ],
    ),
    (
        "support",
        "The committee supported the library's proposal.",
        [("supported", 0, "Supporting", [("The committee", "Agent"), ("the library", "Patient")])],
    ),
    (
        "surrender",
        "The garrison surrendered to the commander.",
        [
            (
                "surrendered",
                0,
                "Surrendering",
                [("The garrison", "Agent"), ("the commander", "Patient")],
            )
        ],
    ),
    (
        "attack-report",
        "Witnesses reported that the group attacked the outpost.",
        [("attacked", 0, "Attack", [("the group", "Agent"), ("the outpost", "Patient")])],
    ),
    (
        "military-mention",
        "The troops launched a military operation near the border.",
        [
            (
                "military operation",
                0,
                "Military_operation",
                [("The troops", "Agent"), ("the border", "Location")],
            )
        ],
    ),
    ("lookalikes", "The support beam was made of oak. The request form is stored in a drawer.", []),
    (
        "unrelated",
        "🔔 The library stayed open throughout the storm, though attendance was low.",
        [],
    ),
]


def span(text, fragment, occurrence=0):
    left = -1
    for _ in range(occurrence + 1):
        left = text.index(fragment, left + 1)
    return {"text": fragment, "start": left, "end": left + len(fragment)}


def examples():
    common = {"annotation_status": "author_created_diagnostic", "split": "challenge"}
    return {
        "evidence": [
            {**common, "scenario_id": name, "text": text, "claim": claim, "label": label}
            for name, text, claims in SCENARIOS
            for claim, label in zip(
                claims, ("supported", "contradicted", "insufficient_information"), strict=True
            )
        ],
        "actors": [
            {
                **common,
                "scenario_id": name,
                "text": text,
                "mentions": [
                    {**span(text, fragment), "type": label} for fragment, label in entities
                ],
            }
            for name, text, entities in ACTORS_CASES
        ],
        "events": [
            {
                **common,
                "scenario_id": name,
                "text": text,
                "events": [
                    {
                        "trigger": span(text, fragment, nth),
                        "event_type": label,
                        "participants": [
                            {**span(text, argument), "role": role} for argument, role in roles
                        ],
                    }
                    for fragment, nth, label, roles in events
                ],
            }
            for name, text, events in EVENT_CASES
        ],
    }


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    directory.mkdir(parents=True, exist_ok=True)
    for task, cases in examples().items():
        (directory / f"{task}.jsonl").write_text(
            "".join(json.dumps(case, ensure_ascii=False) + "\n" for case in cases)
        )
