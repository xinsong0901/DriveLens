# Precomputed evaluation jobs (local prototype)

There is no GPU executor. In Model Library, a Ready to Submit plan can submit one job. Validate Job Inputs rechecks the plan against its frozen input manifest. A failed job keeps its history; correct the issue and submit a new job. An active or completed job cannot be duplicated. Existing ready models do not require jobs.

The job ledger is data/evaluation_jobs.json. Each record contains a UTC timestamp + random job ID, model identity, profile ID, execution mode, timestamps, status history, result status, optional failure reason, and reviewed plan snapshot. Submission and ingestion repeat plan checks on the server. A job moves through Submitted, Validating, Ready for Results, Processing Results, and Completed or Failed. Not Submitted is a derived state. Completion describes processing, not scientific verification.

## Upload contract

UTF-8 JSON object (64 KiB maximum); duplicate keys and extra fields are rejected:
- model_id: exact job model ID
- evaluation_profile: job profile ID (worldlens-platform-six-v1)
- metrics: exactly subject_fidelity, subject_coherence, temporal_consistency, semantic_consistency, geometric_discrepancy, novel_view_quality; finite JSON numbers only
- provenance: dataset, evaluation_split, model_version, evaluation_method, generation_run, output_sha256. The method must identify the evaluation method/version; the remaining fields must match the reviewed input manifest.

The upload handler never executes files, downloads references, or accepts a trust flag. An ordinary valid upload retains the digest and provenance, not publishable metrics. The UI reports Schema Valid. A structurally invalid or mismatched upload fails the job without changing comparison eligibility.

## Operator review (outside the app)

Only a trusted local operator with filesystem access may approve a bundle. Independently check the result producer, evaluation version/method, six metric definitions and scales, model/checkpoint identity, output integrity, dataset and split. An approval is an attestation, not automatic proof of those facts. Protect filesystem access to both the ledger and approval directory.

After review, place a JSON object in data/operator_approvals/<job_id>.json with job_id, model_id, evaluation_profile, bundle_sha256 (SHA-256 of the exact uploaded bytes), reviewer, and verified_compatible set to true. No UI endpoint writes this file. Re-upload the same bytes to recheck approval. Changing the bundle requires a new review; an upload cannot approve itself.

## Atomic publication and recovery

The job ledger is the single commit point. A successful verified publication stores the result, provenance, and digest together with the Completed status. The model registry and metrics readers derive Ready for Comparison and the benchmark row from that same record. The original models.json and worldlens_metrics.csv are never rewritten by ingestion. Duplicate records are rejected; the existing compatibility gate still applies. Removal of an approval file alone does not revoke an already published record.

Writes use an exclusive lock, same-directory temporary file, flush, fsync, and atomic replacement. On a failed final write, the previous ledger survives; retry Processing Results rather than resubmitting. After an abrupt process exit, only an operator who confirms no writer is active should clear a stale lock. Keep a filesystem backup before operator maintenance.

The clearly labeled tests/simulated_result.json is only for isolated automated tests. Production ingestion rejects the fixture label even when a matching approval exists. No real result bundles or approvals ship with this prototype.
