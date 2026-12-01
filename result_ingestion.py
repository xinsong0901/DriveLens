"""Validate uploaded bytes and independently bind an operator's approval to those bytes."""
import json
import math
from hashlib import sha256

from readiness import known

METRICS = {"subject_fidelity", "subject_coherence", "temporal_consistency",
           "semantic_consistency", "geometric_discrepancy", "novel_view_quality"}
TEST_LABEL = "TEST / SIMULATED RESULT — NOT REAL WORLDLENS DATA"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result


def validate_bundle(raw, job, *, production=True):
    if len(raw) > 65536:
        raise ValueError("Result bundle exceeds 64 KiB.")
    try:
        obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    except (UnicodeError, RecursionError):
        raise ValueError("Expected a UTF-8 JSON object.") from None
    if not isinstance(obj, dict):
        raise ValueError("Expected a result object.")
    if "fixture_label" in obj:
        if production or obj["fixture_label"] != TEST_LABEL:
            raise ValueError("Test fixtures are not production evaluation data.")
        obj.pop("fixture_label")
    if set(obj) != {"model_id", "evaluation_profile", "metrics", "provenance"}:
        raise ValueError("Unexpected or missing result fields.")
    for key in ("model_id", "evaluation_profile"):
        if obj[key] != job[key]:
            raise ValueError(key + " does not match this job.")
    metrics = obj["metrics"]
    if not isinstance(metrics, dict) or set(metrics) != METRICS:
        raise ValueError("Exactly the six platform metrics are required.")
    for value in metrics.values():
        try:
            valid = type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("Every metric must be a finite number, not a boolean or string.")
    prov = obj["provenance"]
    fields = {"dataset", "evaluation_split", "model_version", "evaluation_method",
              "generation_run", "output_sha256"}
    if not isinstance(prov, dict) or set(prov) != fields or not all(known(prov[k]) for k in fields):
        raise ValueError("Incomplete provenance: require dataset, split, model version, evaluation method, generation run and output SHA-256.")
    for field in fields - {"evaluation_method"}:
        if prov[field] != job["inputs"].get(field):
            raise ValueError("Provenance does not match the reviewed plan: " + field)
    return obj, sha256(raw).hexdigest()


def approved(directory, job, digest):
    # This directory is operator-owned. No UI action can write an approval.
    path = directory / "operator_approvals" / (job["job_id"] + ".json")
    if not path.exists():
        return False
    entry = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    return isinstance(entry, dict) and entry.get("verified_compatible") is True and all(
        entry.get(k) == v for k, v in {"job_id": job["job_id"], "model_id": job["model_id"],
        "evaluation_profile": job["evaluation_profile"], "bundle_sha256": digest}.items()
    ) and known(entry.get("reviewer"))
