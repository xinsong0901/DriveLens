"""Local opt-in preferences only. No delivery, lookup UI, or external services."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from local_store import exclusive, atomic_json
from shared import PROJECT_ROOT

SUBSCRIBERS_PATH = PROJECT_ROOT / "data/subscribers.json"
TOPICS = {
    "new_models": "New Model Support",
    "benchmark_updates": "Benchmark & Evaluation Updates",
    "platform_updates": "DriveLens Platform Updates",
    "gpu_evaluation": "GPU Evaluation Progress",
}


def subscribe(email, topics, *, path=None):
    """Atomically create/update one opt-in. Return True for updated preferences.

    The runtime file is intentionally untracked. Preserve it across deployments.
    Empty/missing files represent no subscribers; malformed data is never replaced.
    """
    email = email.strip().casefold() if isinstance(email, str) else ""
    if len(email) > 254 or not re.fullmatch(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+", email):
        raise ValueError("Please enter a valid email address.")
    if not isinstance(topics, (list, tuple)) or not topics or any(t not in TOPICS for t in topics):
        raise ValueError("Please select at least one update topic.")
    chosen = [key for key in TOPICS if key in topics]
    target = Path(path) if path is not None else SUBSCRIBERS_PATH
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with exclusive(target):
            text = target.read_text(encoding="utf-8-sig") if target.exists() else ""
            records = json.loads(text) if text.strip() else []
            if not isinstance(records, list) or not all(
                isinstance(v, dict) and isinstance(v.get("email"), str)
                and isinstance(v.get("topics"), list) and isinstance(v.get("created_at"), str)
                and v.get("status") == "active" for v in records
            ):
                raise ValueError("Invalid stored subscriptions")
            matching = [v for v in records if v["email"].strip().casefold() == email]
            if len(matching) > 1:
                raise ValueError("Duplicate stored subscriptions")
            if matching:
                matching[0]["topics"] = chosen
            else:
                records.append({"email": email, "topics": chosen,
                                "created_at": datetime.now(timezone.utc).isoformat(), "status": "active"})
            atomic_json(target, records)
            return bool(matching)
    except (OSError, ValueError):
        raise ValueError("We couldn't save your preferences right now. Please try again later.") from None
