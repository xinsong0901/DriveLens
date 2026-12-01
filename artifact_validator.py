"""Validate a single-output evaluation package against the persisted job, never a caller's job copy."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import re

from evaluation_job import DATA, find
from local_store import read_jobs
from readiness import known
from result_ingestion import unique_object


def package_for(job):
    inputs = job["inputs"]
    return dict(package_id="pkg-" + job["job_id"], job_id=job["job_id"], model_id=job["model_id"],
                model_name=job["model_name"], model_version=inputs.get("model_version"),
                evaluation_profile=job["evaluation_profile"], dataset=inputs.get("dataset"),
                dataset_split=inputs.get("evaluation_split"), generated_outputs=inputs.get("output_ref"),
                output_manifest=inputs.get("output_manifest"), provenance=inputs.get("generation_run"),
                artifact_digests={"generated_outputs": inputs.get("output_sha256"),
                                  "output_manifest": inputs.get("manifest_sha256")},
                created_at=job["created_at"])


@dataclass
class Validation:
    package_digest: str
    checks: dict
    errors: list
    warnings: list

    @property
    def valid(self):
        return not self.errors


def artifact_path(directory, ref):
    # Use one portable relative-path syntax. Block drive/UNC paths, Windows
    # alternate streams, device names, dot components and outgoing links.
    if not known(ref) or len(ref) > 500:
        raise ValueError("Missing or invalid artifact reference.")
    parts = ref.split("/")
    if any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]*", p) or p.endswith(".")
           or PureWindowsPath(p).is_reserved() for p in parts):
        raise ValueError("Unsafe artifact reference; use a relative path inside evaluation_artifacts.")
    root = directory.resolve() / "evaluation_artifacts"
    path = root.joinpath(*parts)
    if root.resolve() != root or not path.resolve().is_relative_to(root):
        raise ValueError("Artifact path escapes the approved directory.")
    if not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError("Artifact unavailable or not a single local regular file.")
    return path


def reject_constant(value):
    raise ValueError("Invalid numeric constant in output manifest.")


def inspect(directory, ref, digest, *, manifest=False):
    path = artifact_path(directory, ref)
    h = sha256()
    content = bytearray()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
            if manifest:
                content.extend(block)
                if len(content) > 65536:
                    raise ValueError("Output manifest exceeds 64 KiB.")
        if f.tell() == 0:
            raise ValueError("Artifact is empty.")
    if h.hexdigest() != digest.lower():
        raise ValueError("SHA-256 mismatch.")
    return bytes(content)


def validate_package(package, job_id, directory=DATA):
    report = Validation("", {}, [], [])
    def check(label, ok, message):
        report.checks[label] = "Available" if ok else "Invalid"
        if not ok:
            report.errors.append(label + ": " + message)
        return ok

    if not isinstance(package, dict):
        check("Package", False, "Expected a JSON object.")
        return report
    try:
        report.package_digest = sha256(json.dumps(package, sort_keys=True, separators=(",", ":"),
                                           allow_nan=False).encode()).hexdigest()
        job = find(read_jobs(directory), job_id)
    except (ValueError, TypeError, OSError) as e:
        check("Job / package", False, str(e))
        return report
    expected = package_for(job)
    for field in ("package_id", "job_id", "model_id", "model_name", "model_version", "evaluation_profile",
                  "dataset", "dataset_split", "generated_outputs", "output_manifest", "provenance", "created_at"):
        value = package.get(field)
        check(field, known(value) and value == expected[field], "Missing or different from the job snapshot.")
    if set(package) != set(expected):
        check("Package fields", False, "Unexpected or missing package fields.")
    digests = package.get("artifact_digests")
    for field in ("generated_outputs", "output_manifest"):
        label = field + " SHA-256"
        d = digests.get(field) if isinstance(digests, dict) else None
        if not check(label, isinstance(d, str) and re.fullmatch("[0-9a-fA-F]{64}", d)
                     and d == expected["artifact_digests"][field], "Missing, malformed, or not bound to the job."):
            continue
        report.checks[label] = "Supplied · not verified"
        if any(report.checks.get(k) != "Available" for k in ("job_id", "model_id", "evaluation_profile", field)):
            report.errors.append(label + ": inspection blocked by package identity or reference.")
            continue
        try:
            content = inspect(directory, package[field], d, manifest=field == "output_manifest")
            report.checks[label] = "Verified"
            if field == "output_manifest":
                obj = json.loads(content.decode("utf-8-sig"), object_pairs_hook=unique_object,
                                 parse_constant=reject_constant)
                if not isinstance(obj, dict) or any(obj.get(k) != v for k,v in {
                        "model_id":job["model_id"], "generated_output":package["generated_outputs"],
                        "output_sha256":expected["artifact_digests"]["generated_outputs"]}.items()):
                    raise ValueError("Invalid manifest or output binding.")
        except (OSError, ValueError, RuntimeError) as e:
            report.checks[field] = "Invalid / unavailable"
            report.errors.append(field + ": " + str(e))
    return report
