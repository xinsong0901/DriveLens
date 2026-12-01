import streamlit as st

from evaluation_job import LABELS, submit, validate_job
from artifact_validator import package_for
from execution_view import show_execution
from executors import PrecomputedExecutor


def show_job(model, job, can_submit):
    if not job and not can_submit:
        return
    status = job["status"] if job else "not_submitted"
    with st.container(border=True):
        st.markdown("**Evaluation Job**")
        st.caption("Prototype execution mode: Precomputed Evaluation Results")
        st.write("Evaluation Profile: WorldLens-compatible platform six-metric profile")
        st.badge(LABELS[status], color="gray")
        if job:
            st.text("Job ID: " + job["job_id"])
            st.text("Last updated (UTC): " + job["updated_at"])
        try:
            if status in ("not_submitted", "failed"):
                if job:
                    st.error(job["failure_reason"] or "Validation failed.")
                st.caption("Next step: submit a local job record after the plan is ready.")
                if can_submit and st.button("Submit Evaluation Job", key="submit_"+model["id"]):
                    submit(model["id"])
                    st.rerun()
            elif status in ("submitted", "validating"):
                st.caption("Next step: recheck the reviewed model and plan inputs.")
                if st.button("Validate Job Inputs", key="validate_"+job["job_id"]):
                    validate_job(job["job_id"])
                    st.rerun()
            elif job["result_status"] == "verified_compatible":
                st.success("Verified Compatible Result")
                st.caption("Next step: compare the verified precomputed result. No GPU execution occurred here.")
            else:
                if job["result_status"] == "schema_valid":
                    st.info("Schema Valid · Not verified for comparison")
                    st.caption("Next step: an operator must independently review the exact bundle. Recheck the same file after that review.")
                else:
                    st.caption("Next step: upload the precomputed result JSON for this job.")
                raw = st.file_uploader("Precomputed result bundle (JSON, up to 64 KiB)", type=["json"], key="upload_"+job["job_id"])
                if raw and st.button("Validate Precomputed Result", key="ingest_"+job["job_id"]):
                    if raw.size > 65536:
                        st.error("Result bundle exceeds 64 KiB.")
                    else:
                        PrecomputedExecutor().run(job["job_id"], package_for(job), bundle=raw.getvalue())
                        st.rerun()
        except (OSError, ValueError) as error:
            st.error(str(error))
    if job and status not in ("submitted", "validating"):
        try:
            show_execution(job)
        except (ValueError, OSError) as error:
            st.error(str(error))
