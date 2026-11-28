"""Original fictional civic scenarios. Tuple fields follow CIVIC_RUBRIC.md."""

# ID, passage, (entailed, contradicted, underdetermined), actors, events.
# Each event holds (trigger, occurrence, type, assertion status, [(source phrase, role)]).
SCENARIOS = [
    (
        "permit-hearing",
        "Mayor Elena Ives told the Brookmere Planning Office that the hearing had been postponed. Ives requested that the office publish a new notice. The clerk recorded no replacement date.",
        (
            "Elena Ives asked the planning office to publish a new notice.",
            "The hearing went ahead as scheduled.",
            "The next hearing will take place on May 9.",
        ),
        [("Elena Ives", "politician"), ("Brookmere Planning Office", "government_institution")],
        [
            (
                "requested",
                0,
                "Request",
                "asserted",
                [("Ives", "Agent"), ("the office", "Patient"), ("publish a new notice", "Action")],
            )
        ],
    ),
    (
        "duplicate-protest",
        "Residents protested outside the library on Monday. The teachers' union protested outside city hall on Wednesday. Neither gathering was organized by the library.",
        (
            "There was a protest outside the library on Monday.",
            "The library organized both gatherings.",
            "Police attended the Wednesday gathering.",
        ),
        [],
        [
            (
                "protested",
                0,
                "Protest",
                "asserted",
                [("Residents", "Agent"), ("the library", "Location")],
            ),
            (
                "protested",
                1,
                "Protest",
                "asserted",
                [("The teachers' union", "Agent"), ("city hall", "Location")],
            ),
        ],
    ),
    (
        "denied-arrest",
        "The Cedar Post reported that officers arrested Morgan Vale at the station. The Southbank Police Department denied making the arrest. The agency gave no account of Vale's location.",
        (
            "The police department denied making the arrest.",
            "The police department confirmed the arrest.",
            "Vale is at home now.",
        ),
        [
            ("Cedar Post", "media_organization"),
            ("Southbank Police Department", "government_institution"),
        ],
        [
            (
                "arrested",
                0,
                "Arrest",
                "reported",
                [("officers", "Agent"), ("Morgan Vale", "Patient"), ("the station", "Location")],
            ),
            ("arrest", 0, "Arrest", "denied", [("Southbank Police Department", "Agent")]),
        ],
    ),
    (
        "river-accord",
        "The Briar Council and the Wren Council signed the Estuary Accord in Mossford on Monday. The accord covers public access. A separate grant agreement was still being negotiated.",
        (
            "The Estuary Accord was signed in Mossford.",
            "The councils signed the Estuary Accord on Tuesday.",
            "The grant agreement will be signed next week.",
        ),
        [
            ("Briar Council", "government_institution"),
            ("Wren Council", "government_institution"),
            ("Mossford", "geopolitical_location"),
        ],
        [
            (
                "signed",
                0,
                "Sign_agreement",
                "asserted",
                [
                    ("The Briar Council", "Agent"),
                    ("the Wren Council", "Agent"),
                    ("the Estuary Accord", "Agreement"),
                    ("Mossford", "Location"),
                ],
            )
        ],
    ),
    (
        "budget-support",
        "The Meadow Reform Party supported the expansion of the north clinic. It gave no position on closing the south clinic. Its statement expressly opposed reducing emergency coverage.",
        (
            "The Meadow Reform Party backed the north clinic expansion.",
            "The Meadow Reform Party supported reducing emergency coverage.",
            "The party wants the south clinic to remain open.",
        ),
        [("Meadow Reform Party", "political_party")],
        [
            (
                "supported",
                0,
                "Supporting",
                "asserted",
                [
                    ("The Meadow Reform Party", "Agent"),
                    ("the expansion of the north clinic", "Content"),
                ],
            )
        ],
    ),
    (
        "non-events",
        "A timber support beam crossed the ceiling. An empty application form sat beside it. The Elm Historical Society had classified both as gifts.",
        (
            "The Elm Historical Society classified the objects as gifts.",
            "The application form was filled in.",
            "The support beam was made from pine.",
        ),
        [("Elm Historical Society", "other_organization")],
        [],
    ),
    (
        "two-requests",
        "🗳️ The Alder Council requested a feasibility study from Marlow Transit. Later, the transport union requested a meeting with the Alder Council. Marlow Transit had already issued a route map.",
        (
            "The transport union asked for a meeting.",
            "Marlow Transit had issued no route map.",
            "The feasibility study is due next month.",
        ),
        [("Alder Council", "government_institution"), ("Marlow Transit", "company")],
        [
            (
                "requested",
                0,
                "Request",
                "asserted",
                [
                    ("The Alder Council", "Agent"),
                    ("a feasibility study", "Action"),
                    ("Marlow Transit", "Patient"),
                ],
            ),
            (
                "requested",
                1,
                "Request",
                "asserted",
                [
                    ("the transport union", "Agent"),
                    ("a meeting", "Action"),
                    ("the Alder Council", "Patient"),
                ],
            ),
        ],
    ),
    (
        "review-count",
        "Río's election clerk accepted 48 provisional ballots and rejected 13. A newsletter said the total turnout was unavailable. The published minutes identified no counting error.",
        (
            "The clerk accepted 48 provisional ballots.",
            "The clerk accepted 13 provisional ballots.",
            "Total turnout exceeded 2,000.",
        ),
        [("Río", "geopolitical_location")],
        [],
    ),
    (
        "limited-grant",
        "The Eastmere Housing Agency approved the repairs grant for 6 Cedar Street only. Officials explicitly rejected the application for 8 Cedar Street. The approval letter did not publish a payment date.",
        (
            "The agency approved a repairs grant for 6 Cedar Street.",
            "The agency approved the application for 8 Cedar Street.",
            "The approved grant will be paid in June.",
        ),
        [("Eastmere Housing Agency", "government_institution")],
        [],
    ),
    (
        "military-report",
        "A public bulletin stated that the coast guard launched a military operation near Haven Port. A later note corrected the location to Reed Bay. Neither bulletin reported casualties.",
        (
            "A later note corrected the location to Reed Bay.",
            "Both bulletins reported casualties.",
            "The operation was authorized by parliament.",
        ),
        [("Haven Port", "geopolitical_location"), ("Reed Bay", "geopolitical_location")],
        [
            (
                "military operation",
                0,
                "Military_operation",
                "reported",
                [("the coast guard", "Agent"), ("Haven Port", "Location")],
            )
        ],
    ),
    (
        "market-report",
        "Reports in the Norvale Ledger said an armed group attacked an empty checkpoint outside Brindle. The paper later corrected its headline to read Tuesday, rather than Wednesday.",
        (
            "The newspaper changed the day in its headline to Tuesday.",
            "The revised headline named Wednesday.",
            "The attack was also reported by a second outlet.",
        ),
        [("Norvale Ledger", "media_organization"), ("Brindle", "geopolitical_location")],
        [
            (
                "attacked",
                0,
                "Attack",
                "reported",
                [
                    ("an armed group", "Agent"),
                    ("an empty checkpoint", "Patient"),
                    ("Brindle", "Location"),
                ],
            )
        ],
    ),
    (
        "conditional-protest",
        "Union stewards said mechanics might protest at the depot if the operator changed the shift schedule. The operator said the schedule was unchanged.",
        (
            "Stewards described a protest as possible if the shift schedule changed.",
            "The operator said the shift schedule had changed.",
            "The depot has 30 mechanics.",
        ),
        [],
        [
            (
                "protest",
                0,
                "Protest",
                "uncertain",
                [("mechanics", "Agent"), ("the depot", "Location")],
            )
        ],
    ),
    (
        "library-plans",
        "The Juniper Library told the Ashford Review it would close at noon Friday. Staff requested that visitors return books by Thursday. Friday's opening time was not listed.",
        (
            "The library announced a noon Friday closing.",
            "The library announced it would stay open past noon Friday.",
            "The library opens Friday at 9 a.m.",
        ),
        [("Juniper Library", "other_organization"), ("Ashford Review", "media_organization")],
        [
            (
                "requested",
                0,
                "Request",
                "asserted",
                [
                    ("Staff", "Agent"),
                    ("visitors", "Patient"),
                    ("return books by Thursday", "Action"),
                ],
            )
        ],
    ),
    (
        "arrest-two",
        "City officers arrested Ellis Dane inside the station. County officers arrested Rowan Ling at a different site. Officials said the incidents were unrelated.",
        (
            "Officials described the two incidents as unrelated.",
            "County officers arrested Ellis Dane.",
            "Rowan Ling was arrested before noon.",
        ),
        [],
        [
            (
                "arrested",
                0,
                "Arrest",
                "asserted",
                [
                    ("City officers", "Agent"),
                    ("Ellis Dane", "Patient"),
                    ("the station", "Location"),
                ],
            ),
            (
                "arrested",
                1,
                "Arrest",
                "asserted",
                [
                    ("County officers", "Agent"),
                    ("Rowan Ling", "Patient"),
                    ("a different site", "Location"),
                ],
            ),
        ],
    ),
    (
        "surrender-accounts",
        "The evening bulletin reported that the garrison surrendered to the regional command. The garrison later denied surrendering. The bulletin offered no time for the reported event.",
        (
            "The garrison denied surrendering.",
            "The garrison publicly confirmed the surrender.",
            "The reported surrender was at dawn.",
        ),
        [],
        [
            (
                "surrendered",
                0,
                "Surrendering",
                "reported",
                [("the garrison", "Agent"), ("the regional command", "Patient")],
            ),
            ("surrendering", 0, "Surrendering", "denied", [("The garrison", "Agent")]),
        ],
    ),
    (
        "company-agency",
        "Candlemere Transit Authority fined Oriole Signal Ltd. The authority published the penalty amount but withheld the name of the officer who set it. The penalty was 12,000 dollars.",
        (
            "The penalty amounted to 12,000 dollars.",
            "The penalty amounted to 1,200 dollars.",
            "The named officer has worked for the authority for ten years.",
        ),
        [
            ("Candlemere Transit Authority", "government_institution"),
            ("Oriole Signal Ltd.", "company"),
        ],
        [],
    ),
    (
        "mixed-announcement",
        "At a meeting in Birchford, Mayor Alina Ferra endorsed a cooling center and requested that the municipal board issue a timetable. The Birchford Mornings editorial team opposed the proposal.",
        (
            "Alina Ferra requested a timetable.",
            "The editorial team backed the proposal.",
            "The board plans to issue a timetable next Friday.",
        ),
        [
            ("Birchford", "geopolitical_location"),
            ("Alina Ferra", "politician"),
            ("Birchford Mornings", "media_organization"),
        ],
        [
            (
                "endorsed",
                0,
                "Supporting",
                "asserted",
                [("Mayor Alina Ferra", "Agent"), ("a cooling center", "Content")],
            ),
            (
                "requested",
                0,
                "Request",
                "asserted",
                [
                    ("Mayor Alina Ferra", "Agent"),
                    ("the municipal board", "Patient"),
                    ("issue a timetable", "Action"),
                ],
            ),
        ],
    ),
    (
        "collective-voice",
        "The Willow Tenants Association protested a rent increase at the plaza. Its spokesperson said two buildings would be affected. The association did not name the building owners.",
        (
            "The association protested a rent increase.",
            "The spokesperson said only one building would be affected.",
            "The owners have filed a response.",
        ),
        [("Willow Tenants Association", "other_organization")],
        [
            (
                "protested",
                0,
                "Protest",
                "asserted",
                [
                    ("The Willow Tenants Association", "Agent"),
                    ("a rent increase", "Issue"),
                    ("the plaza", "Location"),
                ],
            )
        ],
    ),
    (
        "agreement-pending",
        "The parties agreed to continue negotiations. They explicitly declined to sign the proposed Harbor Pact. Bairn mayor Aisha Norden left the meeting with no date for the next session.",
        (
            "The parties declined to sign the proposed Harbor Pact.",
            "The parties signed the proposed Harbor Pact during the meeting.",
            "The next session will take place on Thursday.",
        ),
        [("Bairn", "geopolitical_location"), ("Aisha Norden", "politician")],
        [
            (
                "sign",
                0,
                "Sign_agreement",
                "denied",
                [("They", "Agent"), ("the proposed Harbor Pact", "Agreement")],
            )
        ],
    ),
    (
        "public-record",
        "The Borough Records Unit posted the audit on 3 March. Corrections were posted on 10 March. The original audit remains available. The unit did not list a publication time.",
        (
            "Corrections were posted on 10 March.",
            "The original audit was taken offline.",
            "The audit was posted at 8 a.m.",
        ),
        [("Borough Records Unit", "government_institution")],
        [],
    ),
    (
        "support-shift",
        "The Finnet Civic Party backed the rail extension in April. Councillor Joana Reis opposed that position, citing a lack of funding. Neither speaker said how much it would cost.",
        (
            "Joana Reis opposed the party's position.",
            "The Finnet Civic Party opposed the extension in April.",
            "The extension would cost 40 million dollars.",
        ),
        [("Finnet Civic Party", "political_party"), ("Joana Reis", "politician")],
        [
            (
                "backed",
                0,
                "Supporting",
                "asserted",
                [("The Finnet Civic Party", "Agent"), ("the rail extension", "Content")],
            )
        ],
    ),
    (
        "service-request",
        "Linden Disability Network asked Violet Mobility Co. to publish accessible route maps. The company promised to review its website. No deadline was given for publishing the maps.",
        (
            "The company promised to review its website.",
            "The company declined to review its website.",
            "The maps will be posted in five days.",
        ),
        [("Linden Disability Network", "other_organization"), ("Violet Mobility Co.", "company")],
        [
            (
                "asked",
                0,
                "Request",
                "asserted",
                [
                    ("Linden Disability Network", "Agent"),
                    ("Violet Mobility Co.", "Patient"),
                    ("publish accessible route maps", "Action"),
                ],
            )
        ],
    ),
    (
        "attack-denial",
        "The Lark Register initially quoted a witness who said the convoy was attacked near Dulwich. A transport spokesperson later denied an attack had occurred. No independent examination was described.",
        (
            "The transport spokesperson denied an attack had occurred.",
            "The transport spokesperson confirmed an attack had occurred.",
            "The convoy will return to Dulwich tomorrow.",
        ),
        [("Lark Register", "media_organization"), ("Dulwich", "geopolitical_location")],
        [
            (
                "attacked",
                0,
                "Attack",
                "reported",
                [("the convoy", "Patient"), ("Dulwich", "Location")],
            ),
            ("attack", 0, "Attack", "denied", []),
        ],
    ),
    (
        "plan-and-support",
        "Representatives from Cortel and New Alvey signed the Civic Water Compact. The independent Field Research Guild supported the compact. The representatives declined to release the annex.",
        (
            "The Field Research Guild supported the compact.",
            "The representatives released the annex.",
            "The annex sets a limit on water consumption.",
        ),
        [
            ("Cortel", "geopolitical_location"),
            ("New Alvey", "geopolitical_location"),
            ("Field Research Guild", "other_organization"),
        ],
        [
            (
                "signed",
                0,
                "Sign_agreement",
                "asserted",
                [
                    ("Representatives from Cortel and New Alvey", "Agent"),
                    ("the Civic Water Compact", "Agreement"),
                ],
            ),
            (
                "supported",
                0,
                "Supporting",
                "asserted",
                [("The independent Field Research Guild", "Agent"), ("the compact", "Content")],
            ),
        ],
    ),
]
