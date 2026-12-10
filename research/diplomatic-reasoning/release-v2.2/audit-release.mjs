// Reproduce source integrity and quarantine checks with Node 20+; no dependencies.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

const roots = {
  contrast: new URL("../contrast-v1/", import.meta.url),
  votes: new URL("../unsc-votes-v1/", import.meta.url)
};
const pins = {
  contrast: {
    "part-01.jsonl": "f8f1b57f3047ef91075dea0388ecfd8db6e7af42",
    "part-02.jsonl": "0e73154d57e95b3ea8f44602db50917cd739f006",
    "part-03.jsonl": "c0ba89f6a7a38368ba0b1aec39108fd19d70aef4",
    "part-04.jsonl": "1b38a69c195aaa23b6c1837dc908ad0fbdef31be"
  },
  votes: {
    "part-000.jsonl": "44d1eb790c9d37c5d461189ef053c149fd8d2683",
    "part-050.jsonl": "e8e9f0812afea3922a44d74c730836bcc61a0ff0",
    "part-100.jsonl": "33545f966471605e6517248186f3f630bc60717d",
    "part-150.jsonl": "82b11ba94ca99834071326179c1d3333c6e971dd",
    "part-200.jsonl": "8cc47032acf2f8fea7238b1f2087367b78b8cba3"
  }
};
const hub = {
  contrast: "https://huggingface.co/datasets/tacitusme/diplomatic-contrast-diagnostics/resolve/5f02387a6167de7d0fed80df69071e105d064358/data/",
  votes: "https://huggingface.co/datasets/tacitusme/security-council-vote-diagnostics/resolve/ced888beb24f95e7417281f34d731eb11f51acb1/data/"
};
function require(ok, message) {
  if (!ok) throw new Error(message);
}
function blobHash(bytes) {
  return createHash("sha1").update("blob " + bytes.length + "\0").update(bytes).digest("hex");
}
function quarantine(row) {
  require(row.eligible_for_training === false && row.eligible_for_gold === false,
    "Unauthorized eligibility: " + row.id);
}
function unique(rows) {
  require(rows.length === new Set(rows.map(r => r.id)).size, "Duplicate record ID");
}
function auditContrast(rows) {
  require(rows.length === 1200, "Contrast count");
  unique(rows);
  const groups = new Map();
  for (const r of rows) {
    quarantine(r);
    require(r.partition === "quarantine" && r.source_type === "original_fictional_template",
      "Contrast provenance");
    require(["supported", "contradicted", "insufficient_context"].includes(r.label), "Label");
    if (r.label === "insufficient_context") {
      require(r.evidence === null && r.start === null && r.end === null, "Missing evidence span");
    } else {
      require(Number.isInteger(r.start) && Number.isInteger(r.end)
        && r.start >= 0 && r.end > r.start && typeof r.evidence === "string"
        && Array.from(r.text).slice(r.start, r.end).join("") === r.evidence, "Evidence span");
    }
    if (!groups.has(r.contrast_group)) groups.set(r.contrast_group, []);
    groups.get(r.contrast_group).push(r);
  }
  require(groups.size === 400 && new Set(rows.map(r => r.template_family)).size === 20,
    "Group or family count");
  for (const g of groups.values()) {
    require(g.length === 3 && new Set(g.map(r => r.label)).size === 3
      && new Set(g.map(r => r.claim)).size === 1
      && new Set(g.map(r => r.template_family)).size === 1, "Contrast group invariant");
  }
  return { rows: rows.length, groups: groups.size, families: 20 };
}
function auditVotes(rows) {
  require(rows.length === 210, "Document count");
  unique(rows);
  const annotations = rows.flatMap(r => r.annotations);
  require(annotations.length === 1656, "QA count");
  unique(annotations);
  let excluded = 0;
  for (const r of rows) {
    require(r.partition === "quarantine" && r.source_license_declared === "CC-BY-4.0"
      && r.upstream_revision_observed === "55bd5aa5bb317a942b9229de13dca985e642a40b",
      "Voting provenance");
    require(r.annotations.length === (r.vote_totals_eligible ? 8 : 5), "QA per document");
    if (!r.vote_totals_eligible) excluded++;
    for (const q of r.annotations) {
      quarantine(q);
      const actual = q.evidence_field.split(".").reduce((v, k) => v?.[k], r.metadata);
      require(actual !== undefined && JSON.stringify(actual) === JSON.stringify(q.answer),
        "QA metadata mismatch: " + q.id);
      require(r.vote_totals_eligible || !q.evidence_field.startsWith("reported_vote_totals."),
        "Unauthorized count QA");
    }
  }
  const groups = new Set(rows.map(r => r.group_key)).size;
  require(groups === 191 && excluded === 8, "Meeting group or exclusion count");
  return { documents: rows.length, annotations: annotations.length, groups, excluded };
}

const args = process.argv.slice(2);
require(args.length === 0 || (args.length === 1 && args[0] === "--hub"),
  "Usage: node audit-release.mjs [--hub]");
const remote = args.includes("--hub");
const results = {};
for (const family of Object.keys(roots)) {
  const rows = [];
  const shards = [];
  for (const [name, pin] of Object.entries(pins[family])) {
    const local = readFileSync(new URL(name, roots[family]));
    require(blobHash(local) === pin, "Source blob mismatch: " + name);
    if (remote) {
      const response = await fetch(hub[family] + name, { signal: AbortSignal.timeout(30000) });
      require(response.ok, "Hub HTTP " + response.status);
      const bytes = Buffer.from(await response.arrayBuffer());
      require(local.equals(bytes), "Hub byte mismatch: " + name);
    }
    const text = new TextDecoder("utf-8", { fatal: true }).decode(local);
    rows.push(...text.trim().split("\n").map(JSON.parse));
    shards.push({ name, git_blob_sha: pin, sha256: createHash("sha256").update(local).digest("hex") });
  }
  results[family] = { ... (family === "contrast" ? auditContrast(rows) : auditVotes(rows)), shards };
}
console.log(JSON.stringify({ mode: remote ? "pinned-hub-readback" : "local-source",
  results, training_eligible: 0, gold_eligible: 0 }, null, 2));
