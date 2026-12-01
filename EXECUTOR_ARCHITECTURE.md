# Prototype Executor — No WorldLens GPU Execution

Evaluation planner → job manager → evaluation package validator → executor → Task 6 result ingestion → independent verification → comparison.

**Input contract.** The validator builds a deterministic package from the persisted job and its frozen, operator-reviewed inputs. The package ID is scoped to the job. The package contains the job/model IDs, model name and release/checkpoint, platform profile, dataset and split, generation-run provenance, job creation time, and two artifact references with SHA-256 hashes. No binaries or result metrics belong in it.

For a new execution-enabled job, place immutable files in **data/evaluation_artifacts/** and include these references in the reviewed Task 5B input manifest **before submission**:

| Input field | Evidence |
| --- | --- |
| output_ref / output_sha256 | A relative path to one generated output file or bundle, and its SHA-256. |
| output_manifest / manifest_sha256 | A relative path to a UTF-8 JSON manifest (max 64 KiB), and the hash of its exact bytes. |
| Manifest contents | An object binding model_id, generated_output (same relative path), and output_sha256 to the package. |

Keep the existing Task 5B dataset, split, model version, generation run and compatibility review fields. The package digest is the SHA-256 of canonical JSON metadata (sorted keys, compact separators); it is not proof that an artifact was read. Each artifact is separately opened and hashed in chunks. Missing files, unsafe paths, wrong hashes, malformed manifests, or identity mismatches block execution. A manifest can have a valid file hash but invalid contents. A hash establishes byte identity, not scientific validity or actual WorldLens compatibility.

Only relative paths with portable filename components are accepted. Absolute, drive, network, traversal, alternate-stream and device paths, links outside the approved tree, and multiply linked files are rejected. The artifact directory and its ancestors must be operator-controlled, immutable to uploaders during validation. No remote references are fetched. Historical jobs without the new manifest evidence keep their Task 6 records but cannot run through this executor. Do not silently change an existing job snapshot.

**Contract.** Executor.run(job_id, package, directory, bundle=...) revalidates against the stored job and local files, rechecks the plan, and persists an attempt with its own unique execution ID. The subclass implements collect(). Every attempt is appended to data/evaluation_executions.json using Task 6 locking and atomic replacement. Logs use UTC timestamps. The lifecycle is Queued → Preparing → Running → [Collecting Results] → Completed, or Failed with a reason. Not Started is derived when there is no history. A crash can leave an interrupted attempt in its last persisted state; the synchronous prototype does not provide automatic recovery. A later attempt receives a new ID.

- **LocalPrototypeExecutor:** inspects the inputs only. Success records that the result bundle is still required. It does not change the job status, compute scores or enable comparison.
- **PrecomputedExecutor:** passes externally supplied bytes and the actual job ID to the existing Task 6 ingest function. Its result reference contains the job ID, exact result digest and verification status. Only Task 6 may accept an operator's independent approval or publish comparable results. Execution completion alone is not verification. If execution-log persistence is interrupted after ingestion, the Task 6 ledger is authoritative for result status.

The fixtures under tests/fixtures/evaluation_package are **TEST / SIMULATED RESULT — NOT REAL WORLDLENS DATA**. Tests copy them into disposable storage and use the existing labeled Task 6 synthetic bundle with a digest bound to the test output. Nothing installs those artifacts, scores or records into application data.

**Future executor.** A GPU worker would need authenticated submission, immutable staged artifacts, format/context checks, a versioned WorldLens runtime, resource limits, cancellation and recovery, and auditable output provenance. It could implement the executor contract and return a compatible result bundle to Task 6. No AWS adapter, infrastructure or WorldLens runtime is implemented here.
