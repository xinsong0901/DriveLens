"""Presentation only: execution history is separate from job and trust status."""
import streamlit as st

from artifact_validator import package_for, validate_package
from executors import LocalPrototypeExecutor, PROTOTYPE_LABEL, executions


def show_execution(job):
    if not job:
        return
    with st.container(border=True):
        st.markdown("**Execution**")
        st.caption(PROTOTYPE_LABEL)
        package = package_for(job)
        report = validate_package(package, job["job_id"])
        st.write("Executor: Local Prototype / Precomputed")
        st.badge("Package Status: " + ("Valid" if report.valid else "Invalid"), color="gray")
        st.caption("Package Digest: " + (report.package_digest or "Unavailable"))
        with st.expander("Evaluation Package · validation checklist"):
            for label, state in report.checks.items():
                st.text(label.replace("_", " ").title() + ": " + state)
            for message in report.errors + report.warnings:
                st.write("• " + message)
        history = [r for r in executions() if r["job_id"] == job["job_id"]]
        latest = history[-1] if history else None
        st.write("Execution Status: " + (latest["execution_status"].title() if latest else "Not Started"))
        if latest:
            st.caption("Latest execution ID: " + latest["execution_id"])
        for record in reversed(history):
            with st.expander(record["executor_type"] + " · " + record["execution_status"].replace("_"," ").title()):
                for key in ("execution_id","package_digest","started_at","completed_at","failure_reason","result_reference"):
                    if record.get(key):
                        st.text(f"{key}: {record[key]}")
                for log in record["logs"]:
                    st.text(f"{log['at']} · {log['status']} · {log['message']}")
        if report.valid and job["status"] == "ready_for_results":
            if st.button("Run Local Prototype Validation", key="local_"+job["job_id"]):
                LocalPrototypeExecutor().run(job["job_id"], package)
                st.rerun()
        if job["status"] == "completed":
            st.caption("Next step: consult the job's result verification status.")
        elif latest and latest["executor_type"] == "local_prototype" and latest["execution_status"] == "completed" and report.valid:
            st.caption("Next step: supply the external result bundle. Local validation produced no metrics.")
        elif not report.valid:
            st.caption("Next step: supply the missing reviewed package evidence before execution.")
        else:
            st.caption("Next step: validate locally or supply a precomputed result. Local completion alone does not enable comparison.")
