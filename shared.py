import json
import math
from html import escape
from urllib.parse import urlparse
from pathlib import Path
import streamlit as st
import pandas as pd
from local_store import published

PROJECT_ROOT = Path(__file__).resolve().parent

MODEL_COLORS = {
    "OpenDWM": "#14B8A6",
    "DiST-4D": "#6366F1",
    "DriveDreamer-2": "#F59E0B",
    "MagicDrive": "#0284C7",
    "DreamForge": "#BE185D",
    "X-Scene": "#4D7C0F",
}

def model_label(name):
    color = MODEL_COLORS.get(name, "#64748B")
    st.markdown(
        f'<div class="model-label" style="--model-color:{color}">{escape(name)}</div>',
        unsafe_allow_html=True,
    )


def load_data(directory=None):
    directory = directory or PROJECT_ROOT / "data"
    base = pd.read_csv(directory / "worldlens_metrics.csv")
    rows = []
    seen = set(base["model"])
    for job in published(directory):
        name = job["model_name"]
        if name in seen:
            raise ValueError("Duplicate published benchmark model; refusing to overlay results.")
        seen.add(name)
        rows.append({"model": name, "venue": "Verified precomputed result", **job["result"]["metrics"]})
    return pd.concat([base, pd.DataFrame(rows)], ignore_index=True) if rows else base


RADAR_METRICS = {
    "subject_fidelity": "Subject Fidelity",
    "subject_coherence": "Subject Coherence",
    "temporal_consistency": "Temporal Consistency",
    "semantic_consistency": "Semantic Consistency",
    "novel_view_quality": "Novel View Quality",
}


def normalize_metrics(data):
    """Normalize against every model in the dataset, without changing raw data."""
    normalized = data.set_index("model")[list(RADAR_METRICS)].copy()
    for metric in RADAR_METRICS:
        values = normalized[metric]
        minimum, maximum = values.min(), values.max()
        normalized[metric] = (
            100.0 if maximum == minimum
            else (values - minimum) / (maximum - minimum) * 100
        )
    return normalized


def model_strengths(model, other):
    strengths = [
        f"Stronger {label}"
        for metric, label in RADAR_METRICS.items()
        if model[metric] > other[metric]
    ]
    if model["geometric_discrepancy"] < other["geometric_discrepancy"]:
        strengths.append("Lower Geometric Discrepancy")
    return strengths


def quick_takeaway(first, second):
    """Compare only the five profile metrics; ties are not wins."""
    first_wins = sum(first[key] > second[key] for key in RADAR_METRICS)
    second_wins = sum(second[key] > first[key] for key in RADAR_METRICS)
    total = len(RADAR_METRICS)
    ties = total - first_wins - second_wins
    text = (
        f"Quick takeaway: {first['model']} leads on {first_wins} of {total} profile metrics, "
        f"while {second['model']} leads on {second_wins} of {total}."
    )
    if ties:
        text += f" They tie on {ties} {'metric' if ties == 1 else 'metrics'}."
    if first_wins and second_wins:
        text += " The models show complementary strengths rather than one model dominating every dimension."
    elif ties == total:
        text += " Neither model leads on the profile metrics."
    else:
        leader = first['model'] if first_wins else second['model']
        text += (
            f" {leader} leads on all five profile metrics."
            if not ties else f" {leader} leads on the remaining metrics."
        )
    return text



STATUS_LABELS = {
    "ready": "Ready for Comparison",
    "needs_evaluation": "Needs Evaluation",
    "draft": "Draft",
}


def status_label(status):
    return STATUS_LABELS.get(status, "Draft")


def load_models(path=None, *, strict=False):
    """Read the small registry on each rerun; skip invalid records with a warning."""
    path = Path(path) if path is not None else PROJECT_ROOT / "data" / "models.json"
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise ValueError("Expected a list of model records")
    except (OSError, UnicodeError, ValueError):
        if strict:
            raise ValueError("The model registry is missing or malformed; no changes were saved.")
        st.warning("The model registry is missing or malformed. Please check data/models.json.")
        return []
    models, ids, names = [], set(), set()
    for record in records:
        valid = isinstance(record, dict)
        if valid:
            valid = all(isinstance(record.get(k), str) and record[k].strip() for k in ("id", "name", "description"))
        if valid:
            valid = (
                isinstance(record.get("status"), str) and record["status"] in STATUS_LABELS
                and isinstance(record.get("focus"), list)
                and all(isinstance(tag, str) for tag in record["focus"])
                and (record.get("year") is None or type(record["year"]) is int)
                and all(record.get(k) is None or isinstance(record[k], str) for k in ("benchmark", "paper_url", "repository_url", "venue", "why_included"))
                and record["id"] not in ids and record["name"] not in names
            )
        if not valid:
            if strict:
                raise ValueError("The model registry contains invalid or duplicate records; no changes were saved.")
            st.warning("An invalid or duplicate model registry record was skipped.")
            continue
        model = record.copy()
        for key in ("paper_url", "repository_url"):
            url = model.get(key)
            if url:
                try:
                    parsed = urlparse(url)
                    if parsed.scheme not in ("http", "https") or not parsed.netloc:
                        model[key] = None
                except ValueError:
                    model[key] = None
        models.append(model)
        ids.add(model["id"])
        names.add(model["name"])
    if not strict and (path.parent / "evaluation_jobs.json").is_file():
        verified = {(j["model_id"], j["model_name"]) for j in published(path.parent)}
        for model in models:
            if (model["id"], model["name"]) in verified:
                model.update(status="ready", benchmark="WorldLens", result_source="verified_precomputed")
    return models


def get_model(model_id, models=None):
    return next((model for model in (load_models() if models is None else models) if model["id"] == model_id), None)


def get_ready_models(models=None):
    return [model for model in (load_models() if models is None else models) if model["status"] == "ready"]


def has_compatible_benchmark(model, data):
    """Require one complete numeric WorldLens row, not just a ready label."""
    metrics = list(RADAR_METRICS) + ["geometric_discrepancy"]
    if model.get("benchmark") != "WorldLens" or not {"model", *metrics}.issubset(data.columns):
        return False
    rows = data.loc[data["model"] == model["name"], metrics]
    if len(rows) != 1:
        return False
    try:
        return all(math.isfinite(float(value)) for value in rows.iloc[0])
    except (TypeError, ValueError):
        return False


def get_comparable_models(data, models=None):
    return [model for model in get_ready_models(models) if has_compatible_benchmark(model, data)]
