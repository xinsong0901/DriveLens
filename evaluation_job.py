"""Local, precomputed-results workflow. No executor, cloud client or GPU calls."""
from datetime import datetime, timezone
from uuid import uuid4

from evaluation_plan import build_plan, read_manifest, PROFILE_ID
from local_store import exclusive, atomic_json, read_jobs
from readiness import assess
from result_ingestion import validate_bundle, approved
from shared import PROJECT_ROOT, load_data, load_models

DATA = PROJECT_ROOT / "data"
LABELS = dict(not_submitted="Not Submitted", submitted="Submitted", validating="Validating",
              ready_for_results="Ready for Results", processing_results="Processing Results",
              completed="Completed", failed="Failed")


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def change(job, status):
    job.update(status=status, updated_at=stamp())
    job["history"].append({"status": status, "at": job["updated_at"]})


def context(directory, model_id):
    model = next((m for m in load_models(directory/"models.json", strict=True) if m["id"] == model_id), None)
    if not model:
        raise ValueError("Model is not registered.")
    profile = model.get("research_profile") or {}
    data = load_data(directory)
    manifest = read_manifest(model_id, directory/"evaluation_inputs")
    plan = build_plan(profile, model, assess(profile, model, data), manifest=manifest)
    if plan.plan_status != "Ready to Submit" or model["name"].casefold() in {str(n).casefold() for n in data["model"]}:
        raise ValueError("Submission requires a Ready to Submit plan and no existing benchmark record.")
    return model, manifest


def submit(model_id, directory=DATA):
    path = directory/"evaluation_jobs.json"
    with exclusive(path):
        jobs = read_jobs(directory)
        model, inputs = context(directory, model_id)
        if any(j["model_id"] == model_id and j["status"] != "failed" for j in jobs):
            raise ValueError("This model already has a job. Use its existing job ID.")
        now = datetime.now(timezone.utc)
        job = dict(job_id=now.strftime("eval-%Y%m%d-%H%M%S-")+uuid4().hex[:12], model_id=model_id,
                   model_name=model["name"], evaluation_profile=PROFILE_ID, execution_mode="precomputed_results",
                   created_at=stamp(), history=[], result_status="not_received", failure_reason=None, inputs=inputs)
        change(job, "submitted")
        jobs.append(job)
        atomic_json(path, jobs)
        return job


def find(jobs, job_id):
    for job in jobs:
        if job["job_id"] == job_id:
            return job
    raise ValueError("Unknown evaluation job.")


def recheck(directory, job):
    model, inputs = context(directory, job["model_id"])
    if inputs != job["inputs"] or model["name"] != job["model_name"]:
        raise ValueError("The model or reviewed plan inputs changed; submit a new job.")


def fail(job, reason):
    job.update(result_status="rejected", failure_reason=str(reason))
    change(job, "failed")


def validate_job(job_id, directory=DATA):
    path = directory/"evaluation_jobs.json"
    with exclusive(path):
        jobs = read_jobs(directory)
        job = find(jobs, job_id)
        if job["status"] not in ("submitted", "validating"):
            raise ValueError("Only a submitted job can validate its plan.")
        change(job, "validating")
        atomic_json(path, jobs)
        try:
            recheck(directory, job)
        except ValueError as error:
            fail(job, error)
        else:
            change(job, "ready_for_results")
        atomic_json(path, jobs)
        return job


def ingest(job_id, raw, directory=DATA):
    path = directory/"evaluation_jobs.json"
    with exclusive(path):
        jobs = read_jobs(directory)
        job = find(jobs, job_id)
        review = job["status"] == "completed" and job["result_status"] == "schema_valid"
        if not review and job["status"] not in ("ready_for_results", "processing_results"):
            raise ValueError("Job is not accepting a result.")
        if review:
            from hashlib import sha256
            if sha256(raw).hexdigest() != job["bundle_sha256"]:
                raise ValueError("Operator review must use the original exact bytes.")
        change(job, "processing_results")
        atomic_json(path, jobs)
        try:
            bundle, digest = validate_bundle(raw, job, production=directory.resolve() == DATA.resolve())
            recheck(directory, job)
            trusted = approved(directory, job, digest)
        except ValueError as error:
            fail(job, error)
        else:
            job.update(bundle_sha256=digest, result_status="verified_compatible" if trusted else "schema_valid",
                       failure_reason=None, provenance=bundle["provenance"])
            if trusted:
                job["result"] = bundle
            change(job, "completed")
        atomic_json(path, jobs)
        return job
