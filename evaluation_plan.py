"""Read-only planning for the platform's six metrics; never submit a job."""
from dataclasses import dataclass
import json
import re

from readiness import known, url
from registry import model_id_from_name
from shared import PROJECT_ROOT, RADAR_METRICS

PROFILE = "WorldLens-compatible evaluation profile used by this platform"
PROFILE_ID = "worldlens-platform-six-v1"
METRICS = (*(label for key, label in RADAR_METRICS.items() if key != "novel_view_quality"),
          "Geometric Discrepancy", RADAR_METRICS["novel_view_quality"])
ENVIRONMENT = "GPU evaluation environment — not configured"


@dataclass(frozen=True)
class Requirement:
    label: str
    evidence: str = ""


@dataclass(frozen=True)
class EvaluationPlan:
    model_id: str
    model_name: str
    evaluation_profile: str
    planned_metrics: tuple
    required_information: tuple
    required_artifacts: tuple
    execution_environment: str
    plan_status: str
    next_step: str

    @property
    def satisfied_requirements(self):
        return tuple(r for r in self.required_information + self.required_artifacts if r.evidence)

    @property
    def missing_requirements(self):
        return tuple(r for r in self.required_information + self.required_artifacts if not r.evidence)


def read_manifest(model_id, directory=None):
    """Only operator-curated local manifests are trusted; no URLs are fetched."""
    if not re.fullmatch(r"[\w-]+", model_id):
        return {}
    directory = directory or PROJECT_ROOT / "data" / "evaluation_inputs"
    try:
        manifest = json.loads((directory / (model_id + ".json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return manifest if isinstance(manifest, dict) else {}


def text(value):
    return value.strip() if known(value) else ""


def build_plan(profile, registered, report, *, manifest=None):
    """Separate curated execution evidence from AI/profile claims and comparison status."""
    record = registered or {}
    name = text(record.get("name", profile.get("name")))
    model_id = record.get("id") or model_id_from_name(name)
    header = (model_id, name, PROFILE, METRICS)
    if report.eligibility == "Available":
        return EvaluationPlan(*header, (), (), ENVIRONMENT, "Not Required",
                              "Evaluation complete — no new evaluation plan required.")

    source_map = {s["id"]: s["url"] for s in (profile.get("sources") or [])
                  if isinstance(s, dict) and known(s.get("id")) and url(s.get("url"))
                  and s.get("type") in ("paper", "project", "conference", "repository")}
    def cited_values(field):
        refs = (profile.get("field_sources") or {}).get(field, [])
        values = profile.get(field) or []
        if isinstance(values, str):
            values = [values]
        if not any(ref in source_map for ref in refs):
            return ""
        return ", ".join(text(v) for v in values if text(v))

    evidence = read_manifest(model_id) if manifest is None else manifest
    if not isinstance(evidence, dict) or not model_id or evidence.get("model_id") != model_id or evidence.get("profile_id") != PROFILE_ID:
        evidence = {}
    dataset = text(evidence.get("dataset"))
    split = text(evidence.get("evaluation_split"))
    info = (
        Requirement("Model identity", name if model_id else ""),
        Requirement("Description", text(record.get("description", profile.get("description")))),
        Requirement("Primary source", "; ".join(source_map.values())),
        Requirement("Documented inputs or outputs", "; ".join(filter(None, (
            "Inputs: " + cited_values("inputs") if cited_values("inputs") else "",
            "Outputs: " + cited_values("outputs") if cited_values("outputs") else "")))),
        Requirement("Dataset or evaluation context", cited_values("datasets") or dataset),
    )
    ref = text(evidence.get("output_ref"))
    digest = text(evidence.get("output_sha256"))
    artifacts = (
        Requirement("Compatible generated driving outputs",
                    ref if ref and evidence.get("compatibility_reviewed") is True and
                    re.fullmatch(r"[a-fA-F0-9]{64}", digest) else ""),
        Requirement("Output provenance", ("SHA-256 " + digest + "; " + text(evidence.get("generation_run")))
                    if re.fullmatch(r"[a-fA-F0-9]{64}", digest) and text(evidence.get("generation_run")) else ""),
        Requirement("Evaluation dataset and split", f"{dataset} / {split}" if dataset and split else ""),
        Requirement("Model version or checkpoint reference", text(evidence.get("model_version"))),
    )
    gaps = [r.label for r in info + artifacts if not r.evidence]
    ready = report.readiness == "Ready for Evaluation" and not gaps
    if ready:
        step = "Retain this specification for a future executor. No job has been submitted or run."
    elif report.readiness == "Evaluation Complete":
        step = "Resolve registry approval or its benchmark link before considering another evaluation."
    elif report.readiness == "Evaluation Pending":
        step = "Await the existing evaluation; do not submit a second plan."
    else:
        step = "Confirm the missing information and artifacts before preparing a job specification."
    return EvaluationPlan(*header, info, artifacts, ENVIRONMENT, "Ready to Submit" if ready else "Blocked", step)
