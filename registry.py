"""Manual registration and atomic local registry persistence (standard library only)."""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from local_store import exclusive, atomic_json
from shared import PROJECT_ROOT, load_models


def normalized_name(name):
    return " ".join(unicodedata.normalize("NFKC", name).split()).casefold()


def model_id_from_name(name):
    return re.sub(r"[^\w]+", "-", normalized_name(name), flags=re.UNICODE).strip("-_")


def validate_url(value, label):
    value = value.strip()
    if not value:
        return None
    try:
        parsed = urlparse(value)
        valid = parsed.scheme in ("http", "https") and parsed.hostname and not any(c.isspace() for c in value)
        _ = parsed.port
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f"{label} must be a valid HTTP or HTTPS URL.")
    return value


def register_model(name, description, year="", focus="", paper_url="", repository_url="", *, path=None, research_profile=None):
    """Validate, reread under an exclusive lock, and atomically append one model."""
    name = " ".join(unicodedata.normalize("NFKC", name).split())
    description = description.strip()
    if not name:
        raise ValueError("Model Name cannot be empty.")
    if not description:
        raise ValueError("Short Description cannot be empty.")
    model_id = model_id_from_name(name)
    if not model_id:
        raise ValueError("Model Name must contain at least one letter or number.")
    year_text = str(year).strip() if year is not None else ""
    if year_text and (not re.fullmatch(r"[0-9]{4}", year_text) or not 1900 <= int(year_text) <= date.today().year + 1):
        raise ValueError(f"Year must be an integer between 1900 and {date.today().year + 1}, or left blank.")
    record = dict(
        id=model_id, name=name, year=int(year_text) if year_text else None,
        description=description, focus=list(dict.fromkeys(tag.strip() for tag in focus.split(",") if tag.strip())),
        status="needs_evaluation", benchmark=None,
        paper_url=validate_url(paper_url, "Paper URL"),
        repository_url=validate_url(repository_url, "Repository URL"),
    )
    if research_profile is not None:
        if not isinstance(research_profile, dict):
            raise ValueError("Research profile must be a structured draft.")
        record["research_profile"] = json.loads(json.dumps(research_profile, allow_nan=False))
    path = Path(path) if path is not None else PROJECT_ROOT / "data" / "models.json"
    with exclusive(path):
        # Strict validation prevents overwriting or silently dropping damaged records.
        load_models(path, strict=True)
        records = json.loads(path.read_text(encoding="utf-8"))
        for existing in records:
            if normalized_name(existing["name"]) == normalized_name(name):
                raise ValueError("A model with this name is already registered.")
            if existing["id"].casefold() == model_id or model_id_from_name(existing["name"]) == model_id:
                raise ValueError("This name generates an existing model ID. Please use a distinct model name.")
        records.append(record)
        atomic_json(path, records)
        return record
