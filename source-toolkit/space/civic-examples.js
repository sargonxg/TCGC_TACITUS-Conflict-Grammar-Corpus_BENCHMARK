const civicBenchmark = {
  "dataset": "Giuliocc/tacitus-civic-benchmark",
  "revision": "795d978ec6cf034172762e852efd6f920db10f6b",
  "cases": {
    "evidence": [
      {
        "scenario_id": "permit-hearing",
        "text": "Mayor Elena Ives told the Brookmere Planning Office that the hearing had been postponed. Ives requested that the office publish a new notice. The clerk recorded no replacement date.",
        "source_type": "original_fictional_civic",
        "annotation_status": "author_provisional",
        "text_sha256": "789c6037f1f5ff5035f854ad5920387e0a4a9f7781903525b56ffd7527134231",
        "claim_id": "permit-hearing:1",
        "claim": "The hearing went ahead as scheduled.",
        "label": "contradicted",
        "title": "Fictional · Hearing notice"
      },
      {
        "scenario_id": "govuk-northwest-city-deal",
        "text": "Secretary of State Brandon Lewis, alongside Northern Ireland Executive ministers, and local partners, will sign the Heads of Terms for the Derry/Londonderry and Strabane City Deal later today (Wednesday 24 February).",
        "source_type": "gov_uk_press_release",
        "annotation_status": "author_provisional",
        "text_sha256": "80ca275f149a760be052a14d2e251356c1e2b00bf4789386f6c4ab4c04a8369e",
        "source_url": "https://www.gov.uk/government/news/uk-government-signs-agreement-for-250m-investment-in-the-north-west",
        "source_title": "UK Government signs agreement for £250m investment in the North West",
        "source_publisher": "Northern Ireland Office",
        "source_published_at": "2021-02-24T09:51:10+00:00",
        "licence_url": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
        "attribution": "Contains public sector information licensed under the Open Government Licence v3.0. UK Government signs agreement for £250m investment in the North West, Northern Ireland Office, GOV.UK.",
        "claim_id": "govuk-northwest-city-deal:1",
        "claim": "The release says Brandon Lewis already signed the Heads of Terms the previous day.",
        "label": "contradicted",
        "title": "GOV.UK · Announced signing"
      }
    ],
    "actors": [
      {
        "scenario_id": "two-requests",
        "text": "🗳️ The Alder Council requested a feasibility study from Marlow Transit. Later, the transport union requested a meeting with the Alder Council. Marlow Transit had already issued a route map.",
        "source_type": "original_fictional_civic",
        "annotation_status": "author_provisional",
        "text_sha256": "bb56a5b5c3c05da5401a40969675f823c741b8042fc91b558b38a9f9560427e9",
        "mentions": [
          {
            "text": "Alder Council",
            "start": 7,
            "end": 20,
            "type": "government_institution"
          },
          {
            "text": "Marlow Transit",
            "start": 56,
            "end": 70,
            "type": "company"
          }
        ],
        "title": "Fictional · Two requests"
      },
      {
        "scenario_id": "govuk-bradford-flood-plan",
        "text": "The Environment Agency, in partnership with Wiltshire Council, Bradford-on-Avon Town Council and Wessex Water, has concluded that a permanent flood scheme for Bradford-on-Avon is currently unviable.\n\nA review of a proposed flood scheme from 2017, which involved low walls and pumping stations, found that costs have risen significantly, increasing from £4.5 million to over £11 million. This is not possible with the current central government funding available.\n\nEfforts to find more cost-effective alternatives—such as replacing permanent surface water pumping with temporary pumps—would still require around £1.7 million in additional partnership funding.\n\nAfter discussions with partners, no funding opportunities have been identified to bridge this gap.",
        "source_type": "gov_uk_press_release",
        "annotation_status": "author_provisional",
        "text_sha256": "c4eea6994135b62f941af7095c0b3cb9a2be9e242993601615c4faba2a87fccb",
        "source_url": "https://www.gov.uk/government/news/update-on-bradford-on-avon-flood-alleviation-scheme",
        "source_title": "Update on Bradford-on-Avon flood alleviation scheme",
        "source_publisher": "Environment Agency",
        "source_published_at": "2025-07-10T16:55:28+01:00",
        "licence_url": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
        "attribution": "Contains public sector information licensed under the Open Government Licence v3.0. Update on Bradford-on-Avon flood alleviation scheme, Environment Agency, GOV.UK.",
        "mentions": [
          {
            "text": "Environment Agency",
            "start": 4,
            "end": 22,
            "type": "government_institution"
          },
          {
            "text": "Wiltshire Council",
            "start": 44,
            "end": 61,
            "type": "government_institution"
          },
          {
            "text": "Bradford-on-Avon Town Council",
            "start": 63,
            "end": 92,
            "type": "government_institution"
          },
          {
            "text": "Wessex Water",
            "start": 97,
            "end": 109,
            "type": "company"
          },
          {
            "text": "Bradford-on-Avon",
            "start": 159,
            "end": 175,
            "type": "geopolitical_location"
          }
        ],
        "title": "GOV.UK · Flood planning"
      }
    ],
    "events": [
      {
        "scenario_id": "duplicate-protest",
        "text": "Residents protested outside the library on Monday. The teachers' union protested outside city hall on Wednesday. Neither gathering was organized by the library.",
        "source_type": "original_fictional_civic",
        "annotation_status": "author_provisional",
        "text_sha256": "e115b1b9bebde24b87c5cc583903fc44b00b8ec14f635299d37c0e90e8a3ca2e",
        "events": [
          {
            "event_id": "duplicate-protest:0",
            "trigger": {
              "text": "protested",
              "start": 10,
              "end": 19
            },
            "event_type": "Protest",
            "assertion_status": "asserted",
            "participants": [
              {
                "text": "Residents",
                "start": 0,
                "end": 9,
                "role": "Agent"
              },
              {
                "text": "the library",
                "start": 28,
                "end": 39,
                "role": "Location"
              }
            ]
          },
          {
            "event_id": "duplicate-protest:1",
            "trigger": {
              "text": "protested",
              "start": 71,
              "end": 80
            },
            "event_type": "Protest",
            "assertion_status": "asserted",
            "participants": [
              {
                "text": "The teachers' union",
                "start": 51,
                "end": 70,
                "role": "Agent"
              },
              {
                "text": "city hall",
                "start": 89,
                "end": 98,
                "role": "Location"
              }
            ]
          }
        ],
        "title": "Fictional · Repeated protests"
      },
      {
        "scenario_id": "govuk-local-ethics-review",
        "text": "The Committee on Standards in Public Life has today called for evidence about how local councils are supporting good ethical standards in local government in light of changes over the past ten years.",
        "source_type": "gov_uk_press_release",
        "annotation_status": "author_provisional",
        "text_sha256": "7693aff5f6bf174509f3eaf627531de2bd18d4dbea703e014a6cc5bd82a4494e",
        "source_url": "https://www.gov.uk/government/news/local-government-ethical-standards-committee-calls-for-evidence",
        "source_title": "Local government ethical standards: Committee calls for evidence",
        "source_publisher": "Committee on Standards in Public Life",
        "source_published_at": "2018-01-29T12:00:00+00:00",
        "licence_url": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
        "attribution": "Contains public sector information licensed under the Open Government Licence v3.0. Local government ethical standards: Committee calls for evidence, Committee on Standards in Public Life, GOV.UK.",
        "events": [
          {
            "event_id": "govuk-local-ethics-review:0",
            "trigger": {
              "text": "called for",
              "start": 52,
              "end": 62
            },
            "event_type": "Request",
            "assertion_status": "asserted",
            "participants": [
              {
                "text": "The Committee on Standards in Public Life",
                "start": 0,
                "end": 41,
                "role": "Agent"
              },
              {
                "text": "evidence about how local councils are supporting good ethical standards in local government in light of changes over the past ten years",
                "start": 63,
                "end": 198,
                "role": "Action"
              }
            ]
          },
          {
            "event_id": "govuk-local-ethics-review:1",
            "trigger": {
              "text": "supporting",
              "start": 101,
              "end": 111
            },
            "event_type": "Supporting",
            "assertion_status": "uncertain",
            "participants": [
              {
                "text": "local councils",
                "start": 82,
                "end": 96,
                "role": "Agent"
              },
              {
                "text": "good ethical standards in local government",
                "start": 112,
                "end": 154,
                "role": "Content"
              }
            ]
          }
        ],
        "title": "GOV.UK · Call for evidence"
      }
    ]
  }
};
