import streamlit as st
from shared import load_models, load_data, model_label, status_label, has_compatible_benchmark
from readiness_view import show_readiness
from evaluation_job import DATA, read_jobs
from evaluation_job_view import show_job
from ui import page_header

page_header("Model Library", "Browse driving world models registered in the evaluation platform and check their evaluation readiness.")
st.caption("Only models with compatible benchmark results are available for direct comparison. Newly registered models may remain in Needs Evaluation status until evaluation results are available.")
models = load_models()
data = load_data()
jobs = read_jobs(DATA)
if not models:
    st.info("No registered models are available.")
for start in range(0, len(models), 3):
    for col, model in zip(st.columns(3), models[start:start + 3]):
        with col, st.container(border=True):
            model_label(model["name"])
            if model.get("year"):
                st.caption(str(model["year"]))
            st.write(model["description"])
            st.caption(" · ".join(model["focus"]))
            st.markdown(f"**{status_label(model['status'])}**")
            available = has_compatible_benchmark(model, data)
            availability = "WorldLens results available" if available else "No compatible benchmark results available"
            st.caption(availability)
            with st.expander("Model details"):
                st.write("Research focus: " + (", ".join(model["focus"]) or "Not specified"))
                st.write("Benchmark: " + availability)
                st.write("Evaluation status: " + status_label(model["status"]))
                if model.get("paper_url"):
                    st.link_button("Paper", model["paper_url"])
                if model.get("repository_url"):
                    st.link_button("Repository", model["repository_url"])
                job = next((j for j in reversed(jobs) if j["model_id"] == model["id"]), None)
                plan = None
                if model["status"] == "needs_evaluation":
                    plan = show_readiness(model.get("research_profile") or {}, model, data,
                                          pending=bool(job and job["status"] not in ("failed", "completed")))
                elif model["status"] == "ready" and available:
                    st.caption("Evaluation complete — no new evaluation plan required.")
                show_job(model, job, bool(plan and plan.plan_status == "Ready to Submit"))
