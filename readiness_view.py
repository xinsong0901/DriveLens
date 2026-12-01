"""Shared, read-only readiness panel for research drafts and library records."""
from dataclasses import asdict

import streamlit as st

from evaluation_plan import build_plan
from readiness import assess
from shared import load_data, load_models


def show_readiness(profile, model, data, *, draft_preview=False, pending=False):
    report = assess(profile, model, data)
    plan_report = report
    if pending:
        report = assess(profile, model, data, pending=True)
    with st.container(border=True):
        st.markdown("**Evaluation Readiness**")
        st.caption("Registry Status: " + report.registry)
        with st.container(horizontal=True):
            st.badge(report.readiness, color="gray")
            st.badge("Comparison: " + report.eligibility, color="green" if report.eligibility == "Available" else "gray")
        for label, state in report.checklist.items():
            st.text(f"{label}: {state}")
        st.markdown("**Missing for Comparison**")
        if report.missing:
            for requirement in report.missing:
                st.write("• " + requirement)
        else:
            st.caption("All comparison requirements are satisfied.")
        st.caption("Local visual examples are optional for metric comparison. Unknown means the available evidence does not confirm the item.")
        st.markdown("**Next Step**")
        st.write(report.next_step)

    if not draft_preview or report.readiness == "Ready for Evaluation" or report.eligibility == "Available":
        plan = build_plan(profile, model, plan_report)
        show_plan(plan)
        return plan


def show_plan(plan):
    if plan.plan_status == "Not Required":
        st.caption(plan.next_step)
        return
    with st.container(border=True):
        st.markdown("**Evaluation Plan**")
        st.badge("Plan Status: " + plan.plan_status, color="gray")
        st.caption("Evaluation Profile")
        st.write(plan.evaluation_profile)
        st.caption("This is the platform's six-metric profile, not the complete WorldLens suite.")
        st.markdown("**Planned Metrics**")
        st.write(" · ".join(plan.planned_metrics))
        st.markdown("**Required Inputs / Artifacts**")
        for item in plan.required_information + plan.required_artifacts:
            st.text(item.label + ": " + (item.evidence or "Not confirmed"))
        st.caption("Visual examples support qualitative review; they do not verify generated evaluation inputs or benchmark results.")
        st.markdown("**Missing Requirements**")
        st.write("; ".join(r.label for r in plan.missing_requirements) or "None for the job specification.")
        st.markdown("**Execution Environment**")
        st.write(plan.execution_environment)
        st.markdown("**Next Step**")
        st.write(plan.next_step)


def show_draft_readiness(draft):
    registered = next((m for m in load_models() if m["name"] == draft.name), None)
    show_readiness(asdict(draft), registered, load_data(), draft_preview=True)
    if registered is None:
        st.caption("This draft is not registered. After review and registration, its registry status will be Needs Evaluation.")
