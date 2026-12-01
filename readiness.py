"""Read-only assessment. The platform's registry, benchmark CSV and media are authoritative."""
import json
from dataclasses import dataclass
from pathlib import Path

from registry import validate_url
from shared import PROJECT_ROOT, get_comparable_models, has_compatible_benchmark, status_label


def known(value):
    return isinstance(value, str) and value.strip().casefold() not in {"", "unknown", "n/a", "not specified"}


def url(value):
    try:
        return known(value) and bool(validate_url(value, "Source"))
    except ValueError:
        return False


def visual_state(name, directory=PROJECT_ROOT / "assets" / "comparisons"):
    """Report only local comparison examples, not the existence of videos elsewhere."""
    manifests = list(directory.glob("*/metadata.json"))
    uncertain = not manifests
    for manifest in manifests:
        try:
            for asset in json.loads(manifest.read_text(encoding="utf-8"))["assets"]:
                if asset["model_name"] == name:
                    filename = asset["file"]
                    if Path(filename).name == filename:
                        path = manifest.parent / filename
                        if path.is_file() and path.stat().st_size == asset["bytes"] > 0:
                            return "Available"
        except (KeyError, OSError, ValueError, TypeError):
            uncertain = True
    return "Unknown" if uncertain else "Missing"


@dataclass(frozen=True)
class Assessment:
    registry: str
    readiness: str
    eligibility: str
    checklist: dict
    missing: tuple
    next_step: str


def assess(profile, registered, data, *, pending=False):
    """pending is reserved for trusted platform execution evidence, never AI metadata."""
    model = registered if registered is not None else {}
    name = model.get("name", profile.get("name"))
    description = model.get("description", profile.get("description"))
    has_profile = known(name) and known(description)
    sources = {s["id"]: s for s in (profile.get("sources") or []) if isinstance(s, dict)
               and known(s.get("id")) and url(s.get("url"))
               and s.get("type") in ("paper", "project", "repository", "conference")}
    refs = profile.get("field_sources") or {}

    def cited(key):
        values = profile.get(key)
        values = values if isinstance(values, list) else [values]
        return any(known(v) for v in values) and any(ref in sources for ref in refs.get(key, []))

    io = cited("inputs") or cited("outputs")
    repo = (cited("repository_url") and url(profile.get("repository_url"))) or any(
        s["type"] == "repository" for s in sources.values())
    results = has_compatible_benchmark({"name": name, "benchmark": "WorldLens"}, data)
    eligible = registered is not None and bool(get_comparable_models(data, [registered]))
    registry = status_label(model.get("status", "draft"))
    checklist = {
        "Model profile": "Available" if has_profile else "Missing",
        "Primary paper / authoritative source": "Available" if sources else "Unknown",
        "Repository": "Available" if repo else "Unknown",
        "Inputs or outputs": "Available" if io else "Unknown",
        "Dataset information": "Available" if cited("datasets") else "Unknown",
        "Existing benchmark information": "Available" if results else "Unknown",
        "WorldLens-compatible results": "Available" if results else "Missing",
        "Visual outputs (local examples)": visual_state(name),
    }
    missing = []
    if not results:
        missing.append("Compatible WorldLens results with verified metric provenance and evaluation context.")
    elif model.get("benchmark") != "WorldLens":
        missing.append("Link the registered model to its verified WorldLens results.")
    if model.get("status") != "ready":
        missing.append("Registry approval as Ready for Comparison.")
    if results:
        readiness = "Evaluation Complete"
        next_step = ("Open Compare Models to inspect the verified results." if eligible else
                     "Verify the registry link and readiness status before enabling comparison.")
    elif pending:
        readiness = "Evaluation Pending"
        next_step = "Await verified results from the evaluation already in progress."
    elif has_profile and sources and io:
        readiness = "Ready for Evaluation"
        next_step = "This model has enough information to begin evaluation, but compatible WorldLens results are still required before direct comparison."
    else:
        readiness = "Blocked"
        next_step = "More model information is required before an evaluation plan can be created. Confirm the profile, a primary source, and at least one input or output."
    return Assessment(registry, readiness, "Available" if eligible else "Not Available",
                      checklist, tuple(missing), next_step)
