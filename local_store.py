"""Atomic local JSON storage shared by model registration and prototype jobs."""
import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def exclusive(path):
    lock = path.with_suffix(path.suffix + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError("The registry is being updated. Please try again shortly.") from None
    try:
        yield
    finally:
        os.close(fd)
        lock.unlink()


def atomic_json(path, value):
    tmp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as f:
            tmp = Path(f.name)
            json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def read_jobs(directory):
    items = json.loads((directory / "evaluation_jobs.json").read_text(encoding="utf-8-sig"))
    if not isinstance(items, list) or not all(isinstance(j, dict) and j.get("job_id") for j in items):
        raise ValueError("Invalid evaluation job registry.")
    return items


def published(directory):
    return [j for j in read_jobs(directory) if j.get("result_status") == "verified_compatible"
            and j.get("status") == "completed"]
