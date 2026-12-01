"""Synchronous prototype orchestration; the only result writer is Task 6 ingest()."""
from abc import ABC, abstractmethod
import json
from uuid import uuid4

from artifact_validator import validate_package
from evaluation_job import DATA, find, ingest, recheck, stamp
from local_store import atomic_json, exclusive, read_jobs

PROTOTYPE_LABEL = "Prototype Executor — No WorldLens GPU Execution"


def executions(directory=DATA):
    path = directory / "evaluation_executions.json"
    if not path.exists():
        return []
    records = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(records, list):
        raise ValueError("Invalid execution registry.")
    return records


class Executor(ABC):
    executor_type = None

    @abstractmethod
    def collect(self, job_id, bundle, directory):
        """Return (result reference or None, human-readable outcome)."""

    def run(self, job_id, package, directory=DATA, *, bundle=None):
        path = directory / "evaluation_executions.json"
        with exclusive(path):
            records = executions(directory)
            record = dict(execution_id="exec-" + uuid4().hex, job_id=job_id,
                          package_id=package.get("package_id") if isinstance(package, dict) else None,
                          executor_type=self.executor_type, execution_status="queued",
                          started_at=stamp(), completed_at=None, package_digest=None,
                          logs=[], failure_reason=None, result_reference=None)
            records.append(record)

            def transition(status, message):
                record["execution_status"] = status
                record["logs"].append(dict(at=stamp(), status=status, message=message))
                if status in ("failed", "completed"):
                    record["completed_at"] = stamp()
                atomic_json(path, records)

            transition("queued", "Evaluation package received.")
            try:
                transition("preparing", "Checking package, job, and local artifact evidence.")
                report = validate_package(package, job_id, directory)
                record["package_digest"] = report.package_digest
                if not report.valid:
                    raise ValueError("; ".join(report.errors))
                job = find(read_jobs(directory), job_id)
                review = self.executor_type == "precomputed" and job["status"] == "completed" and job["result_status"] == "schema_valid"
                if job["status"] != "ready_for_results" and not review and not (
                    self.executor_type == "precomputed" and job["status"] == "processing_results"
                ):
                    raise ValueError("Job is not accepting execution.")
                recheck(directory, job)
                transition("running", "Job identity and profile confirmed; manifest inspected and both SHA-256 digests verified.")
                if self.executor_type == "precomputed":
                    transition("collecting_results", "Handing supplied bundle to Task 6 validation and verification.")
                ref, outcome = self.collect(job_id, bundle, directory)
                record["result_reference"] = ref
            except Exception as e:
                record["failure_reason"] = str(e) or type(e).__name__
                transition("failed", record["failure_reason"])
            else:
                transition("completed", outcome)
            return record


class LocalPrototypeExecutor(Executor):
    executor_type = "local_prototype"

    def collect(self, job_id, bundle, directory):
        if bundle is not None:
            raise ValueError("Local validation does not accept a result bundle.")
        return None, "Package validated and artifacts inspected. No GPU benchmark computation performed; a precomputed result bundle is still required."


class PrecomputedExecutor(Executor):
    executor_type = "precomputed"

    def collect(self, job_id, bundle, directory):
        if not isinstance(bundle, bytes):
            raise ValueError("A precomputed result bundle is required.")
        job = ingest(job_id, bundle, directory)
        if job["status"] != "completed":
            raise ValueError(job["failure_reason"] or "Task 6 rejected this result.")
        return ({"job_id":job_id, "bundle_sha256":job["bundle_sha256"], "result_status":job["result_status"]},
                "Task 6 processed the external result: " + job["result_status"] + ". No GPU computation performed here.")
