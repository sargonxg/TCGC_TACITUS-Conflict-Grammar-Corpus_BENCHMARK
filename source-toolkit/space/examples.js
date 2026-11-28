window.tacitusExamples = {
  "evidence": {
    "text": "Maya Torres announced that Northbridge City Council would vote next Tuesday. The Civic Ledger requested the agenda. Residents protested on Monday and protested again on Wednesday.",
    "claim": "The council has already voted.",
    "result": {
      "task": "evidence",
      "schema_version": "0.1.0",
      "preprocessing_revision": "0.1.0",
      "document_id": "ebee7ded136124e6bbb3829bd0604cdd5c8fb667a0fa7891634ed24f2a807181",
      "text_sha256": "ebee7ded136124e6bbb3829bd0604cdd5c8fb667a0fa7891634ed24f2a807181",
      "model_id": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
      "model_revision": "6f5cf0a2b59cabb106aca4c287eed12e357e90eb",
      "warnings": [
        "Uncalibrated upstream baseline."
      ],
      "claim_sha256": "d80139c843f89b294a60132ea9ac0ab4c33bab814081280a56eee102a80b3704",
      "verdict": "contradicted",
      "scores": {
        "supported": 0.00034367493935860693,
        "insufficient_information": 0.0013294948730617762,
        "contradicted": 0.99832683801651
      },
      "review_required": true,
      "review_reason": "Baseline lacks domain calibration."
    }
  },
  "actors": {
    "text": "Maya Torres announced that Northbridge City Council would vote next Tuesday. The Civic Ledger requested the agenda. Residents protested on Monday and protested again on Wednesday.",
    "claim": "",
    "result": {
      "task": "actors",
      "schema_version": "0.1.0",
      "preprocessing_revision": "0.1.0",
      "document_id": "ebee7ded136124e6bbb3829bd0604cdd5c8fb667a0fa7891634ed24f2a807181",
      "text_sha256": "ebee7ded136124e6bbb3829bd0604cdd5c8fb667a0fa7891634ed24f2a807181",
      "model_id": "fastino/gliner2.5-base-v1",
      "model_revision": "07d99c0ba5d15cb3b24e0a236fa99bdd4ef87a5c",
      "warnings": [
        "Zero-shot upstream baseline."
      ],
      "mentions": [
        {
          "start": 0,
          "end": 11,
          "text": "Maya Torres",
          "type": "politician",
          "score": 0.9981634020805359,
          "mention_id": "de9f3867d9f5496ced285067afe5e489bf5460fe9a492a6a7ba463c618a88b40",
          "canonical_actor_id": null
        },
        {
          "start": 27,
          "end": 38,
          "text": "Northbridge",
          "type": "geopolitical_location",
          "score": 0.6417320370674133,
          "mention_id": "beaaf4f102aece388bbfa6d57b6825179e7c8e5ee707a9f9647d913e7ce8897a",
          "canonical_actor_id": null
        },
        {
          "start": 27,
          "end": 51,
          "text": "Northbridge City Council",
          "type": "government_institution",
          "score": 0.9966896772384644,
          "mention_id": "da1d37384039bd5c19d2ba9837cf62909456d46e1ced01740fb6a7d404eebe63",
          "canonical_actor_id": null
        },
        {
          "start": 81,
          "end": 93,
          "text": "Civic Ledger",
          "type": "media_organization",
          "score": 0.9732202887535095,
          "mention_id": "43904d97874a58990419c8a0c1c984400bed7e581a5cdc264fe6561003b89125",
          "canonical_actor_id": null
        }
      ]
    }
  },
  "events": {
    "text": "The Civic Ledger requested the agenda. Residents protested on Monday and protested again on Wednesday.",
    "claim": "",
    "result": {
      "task": "events",
      "schema_version": "0.1.0",
      "preprocessing_revision": "0.1.0",
      "document_id": "531c1440dbe55371f02228abe21460caf9d92ee7b7156ef7c6adb51a0515f7ba",
      "text_sha256": "531c1440dbe55371f02228abe21460caf9d92ee7b7156ef7c6adb51a0515f7ba",
      "model_id": "fastino/gliner2.5-base-v1",
      "model_revision": "07d99c0ba5d15cb3b24e0a236fa99bdd4ef87a5c",
      "warnings": [
        "Zero-shot trigger proposals. Assertion status has not been assessed.",
        "Participant extraction requires a per-event role schema."
      ],
      "events": [
        {
          "event_mention_id": "d6cf0d97b309c32711b11ec25511d7ae1a338d411fda471f9d1f04513295f977",
          "event_type": "Request",
          "trigger": {
            "start": 31,
            "end": 37,
            "text": "agenda",
            "type": "Request",
            "score": 0.982642650604248
          },
          "assertion_status": "unknown",
          "participants": []
        },
        {
          "event_mention_id": "53eb04400403e59bd3e277fc1c5e0d620dd2777f47049c8e5d198c46859cc0f5",
          "event_type": "Arrest",
          "trigger": {
            "start": 62,
            "end": 68,
            "text": "Monday",
            "type": "Arrest",
            "score": 0.9338197112083435
          },
          "assertion_status": "unknown",
          "participants": []
        },
        {
          "event_mention_id": "bc9a7cc9091d04735004315b9e7051ee75c1b6a0fb5656679150167cb2bab597",
          "event_type": "Protest",
          "trigger": {
            "start": 62,
            "end": 68,
            "text": "Monday",
            "type": "Protest",
            "score": 0.774868369102478
          },
          "assertion_status": "unknown",
          "participants": []
        },
        {
          "event_mention_id": "9b7abc4058c93495bf71df3e73076d9236c16a40f3882282340c79ff0170d5de",
          "event_type": "Arrest",
          "trigger": {
            "start": 92,
            "end": 101,
            "text": "Wednesday",
            "type": "Arrest",
            "score": 0.9109458327293396
          },
          "assertion_status": "unknown",
          "participants": []
        },
        {
          "event_mention_id": "f022fe37cb7f3a05d9c8564f376966291244fc16636365ea6ae3fc13e8cac5d8",
          "event_type": "Protest",
          "trigger": {
            "start": 92,
            "end": 101,
            "text": "Wednesday",
            "type": "Protest",
            "score": 0.9368264079093933
          },
          "assertion_status": "unknown",
          "participants": []
        }
      ]
    }
  }
};
