# Evaluation planning

Plans are derived on demand and never saved to the registry. The six planned metrics describe the platform profile, not the full WorldLens suite. "Ready to Submit" means the specification has enough evidence for future handoff; it neither starts a job nor enables comparison.

Research facts use the same primary-source and cited-input/output rules as readiness. A dataset mentioned by a paper can satisfy background information, but does not establish which dataset split was used for a particular output bundle.

For a prospective evaluation, the planner optionally reads an **operator-curated** local manifest at `data/evaluation_inputs/<model_id>.json`. No manifests are supplied for real models in this task. The AI and registration workflow do not write these files. Their contract is:

| Field | Meaning |
| --- | --- |
| model_id, profile_id | Exact model ID and profile ID (`worldlens-platform-six-v1`). |
| output_ref, output_sha256 | Reference to a generated driving output bundle and its 64-digit hexadecimal SHA-256 digest. |
| compatibility_reviewed | Boolean true only after a trusted reviewer has checked bundle compatibility with this profile. |
| dataset, evaluation_split | Evaluation dataset and split used for the bundle. |
| generation_run, model_version | Originating run and reproducible release or checkpoint reference. |

The planner checks the completeness and binding of this evidence. It does **not** download or open the bundle, recompute its checksum, or certify the reviewer's claims. Visual comparison GIFs and AI-generated benchmark mentions do not satisfy artifact requirements. Incomplete, absent, malformed, or mismatched manifests cannot produce a ready-to-submit plan.

Existing comparable models need no plan. An actual executor would still need to resolve and independently validate artifacts, configure the evaluation runtime, and produce verified results through a separate workflow.
