"""Source-relative inference using pinned upstream checkpoints."""

import hashlib
import json
import re
from pathlib import Path

SOURCES = json.loads(Path(__file__).with_name("sources.json").read_text())
LABELS = {
    "entailment": "supported",
    "neutral": "insufficient_information",
    "contradiction": "contradicted",
}
ACTORS = {
    "politician": "named politician or elected official",
    "military_person": "named military service member",
    "government_institution": "named government agency or institution",
    "political_party": "named political party",
    "company": "named commercial company",
    "media_organization": "named news outlet or publisher",
    "other_organization": "named organization outside the other categories",
    "geopolitical_location": "named city, country, or other geopolitical jurisdiction",
}
EVENTS = {
    "Attack": "the trigger word or phrase explicitly mentioning an attack",
    "Arrest": "the trigger word or phrase explicitly mentioning an arrest",
    "Protest": "the trigger word or phrase explicitly mentioning a public protest",
    "Request": "the trigger word or phrase explicitly mentioning a request",
    "Military_operation": "the trigger for a military operation",
    "Sign_agreement": "the trigger for signing an agreement",
    "Surrendering": "the trigger for surrendering",
    "Supporting": "the trigger for providing support",
}


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate(text, document_id, max_chars=12000):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter non-empty source text.")
    if len(text) > max_chars:
        raise ValueError(f"Source exceeds {max_chars:,} characters. Use a shorter excerpt.")
    if document_id is not None and (not isinstance(document_id, str) or not document_id.strip()):
        raise ValueError("Document ID must be a non-empty string.")


def source_span(text, start, end, expected):
    if not (0 <= start < end <= len(text)) or text[start:end] != expected:
        raise ValueError("Span does not match the original source.")
    return {"start": start, "end": end, "text": expected}


class _Model:
    def __init__(self, model, source):
        self.model = model
        self.source = source

    def envelope(self, task, text, document_id, warnings):
        digest = sha(text)
        return {
            "task": task,
            "schema_version": "0.1.0",
            "preprocessing_revision": "0.1.0",
            "document_id": document_id or digest,
            "text_sha256": digest,
            "model_id": self.source["repo"],
            "model_revision": self.source["revision"],
            "warnings": warnings,
        }


class Evidence(_Model):
    @classmethod
    def from_pretrained(cls, model_id=None, *, revision=None):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        source = _source("evidence", model_id, revision)
        params = {"revision": source["revision"], "trust_remote_code": False}
        instance = cls(
            AutoModelForSequenceClassification.from_pretrained(
                source["repo"], use_safetensors=True, **params
            ).eval(),
            source,
        )
        instance.tokenizer = AutoTokenizer.from_pretrained(source["repo"], **params)
        names = {
            i: LABELS.get(label.lower(), label.lower())
            for i, label in instance.model.config.id2label.items()
        }
        if set(names.values()) != set(LABELS.values()) or set(names) != {0, 1, 2}:
            raise ValueError(f"Unexpected NLI label mapping: {names}")
        instance.labels = names
        return instance

    def check(self, *, passage, claim, document_id=None):
        import torch

        validate(passage, document_id)
        if not isinstance(claim, str) or not claim.strip() or len(claim) > 1500:
            raise ValueError("Enter a claim of 1–1,500 characters.")
        batch = self.tokenizer(passage, claim, return_tensors="pt", truncation=False)
        limit = min(self.model.config.max_position_embeddings, 512)
        if batch.input_ids.shape[-1] > limit:
            raise ValueError(f"Source and claim exceed {limit} tokens. Use a shorter excerpt.")
        with torch.inference_mode():
            probabilities = self.model(**batch).logits[0].softmax(dim=-1).tolist()
        scores = {self.labels[i]: value for i, value in enumerate(probabilities)}
        return {
            **self.envelope("evidence", passage, document_id, ["Uncalibrated upstream baseline."]),
            "claim_sha256": sha(claim),
            "verdict": max(scores, key=scores.__getitem__),
            "scores": scores,
            "review_required": True,
            "review_reason": "Baseline lacks domain calibration.",
        }


def _source(key, model_id, revision):
    from huggingface_hub import model_info

    source = SOURCES[key]
    if model_id in (None, source["repo"]) and revision in (None, source["revision"]):
        return source
    model_id = model_id or source["repo"]
    commit = model_info(model_id, revision=revision).sha
    return {"repo": model_id, "revision": commit}


class _Extractor(_Model):
    @classmethod
    def from_pretrained(cls, model_id=None, *, revision=None, **options):
        from gliner2 import AutoExtractor
        from huggingface_hub import snapshot_download

        source = _source("extractor", model_id, revision)
        path = snapshot_download(
            source["repo"],
            revision=source["revision"],
            allow_patterns=["*.json", "*.safetensors", "*.model"],
        )
        model = AutoExtractor.from_pretrained(path, map_location="cpu")
        model.eval()
        instance = cls(model, source)
        for name, value in options.items():
            if name != "role_schema" or not isinstance(instance, Events):
                raise TypeError(f"Unexpected option: {name}")
            instance.role_schema = value
        return instance

    def _extract(self, text, schema):
        import torch

        with torch.inference_mode():
            groups = self.model.extract_entities(
                text, schema, include_confidence=True, include_spans=True
            )["entities"]
        spans = []
        for label, values in groups.items():
            for item in values:
                span = source_span(text, item["start"], item["end"], item["text"])
                spans.append({**span, "type": label, "score": float(item["confidence"])})
        return sorted(spans, key=lambda span: (span["start"], span["end"], span["type"]))

    def _windows(self, text, schema):
        words = list(re.finditer(r"\S+", text))
        unique = {}
        for i in range(0, len(words), 160):
            start, end = words[i].start(), words[min(i + 191, len(words) - 1)].end()
            for span in self._extract(text[start:end], schema):
                span["start"] += start
                span["end"] += start
                key = (span["start"], span["end"], span["type"])
                if key not in unique or unique[key]["score"] < span["score"]:
                    unique[key] = span
            if i + 192 >= len(words):
                break
        return [unique[key] for key in sorted(unique)]


def _identity(result, span):
    identity = [
        result["document_id"],
        result["text_sha256"],
        span["start"],
        span["end"],
        span["type"],
        result["schema_version"],
    ]
    return sha(json.dumps(identity, ensure_ascii=False))


class Actors(_Extractor):
    def extract(self, text, document_id=None):
        validate(text, document_id)
        result = self.envelope("actors", text, document_id, ["Zero-shot upstream baseline."])
        result["mentions"] = [
            {**span, "mention_id": _identity(result, span), "canonical_actor_id": None}
            for span in self._windows(text, ACTORS)
        ]
        return result


class Events(_Extractor):
    role_schema = None

    def extract(self, text, document_id=None):
        validate(text, document_id, max_chars=4000)
        result = self.envelope(
            "events",
            text,
            document_id,
            ["Zero-shot trigger proposals. Assertion status has not been assessed."],
        )
        if not self.role_schema:
            result["warnings"].append("Participant extraction requires a per-event role schema.")
        result["events"] = [
            {
                "event_mention_id": _identity(result, trigger),
                "event_type": trigger["type"],
                "trigger": trigger,
                "assertion_status": "unknown",
                "participants": self._roles(text, trigger),
            }
            for trigger in self._windows(text, dict(list(EVENTS.items())[:4]))
        ]
        return result

    def _roles(self, text, trigger):
        schema = (self.role_schema or {}).get(trigger["type"])
        if not schema:
            return []
        start, end = trigger["start"], trigger["end"]
        opening, closing = " [TARGET] ", " [/TARGET] "
        marked = text[:start] + opening + text[start:end] + closing + text[end:]
        regions = [
            (0, start, 0),
            (start + len(opening), end + len(opening), len(opening)),
            (end + len(opening) + len(closing), len(marked), len(opening) + len(closing)),
        ]
        roles = []
        for span in self._windows(marked, schema):
            for left, right, shift in regions:
                if left <= span["start"] < span["end"] <= right:
                    clean = source_span(
                        text, span["start"] - shift, span["end"] - shift, span["text"]
                    )
                    roles.append(
                        {
                            **clean,
                            "role": span["type"],
                            "score": span["score"],
                            "status": "proposed",
                        }
                    )
                    break
        return roles
