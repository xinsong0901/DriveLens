"""DriveLens product story. Presentation only; all actions use existing routes."""
import streamlit as st
from shared import load_models, load_data, get_comparable_models, RADAR_METRICS, PROJECT_ROOT
from page_presentation import apply_page_polish, apply_overview_styles
from ui import BRAND_MARK_URL

apply_page_polish()
apply_overview_styles()
n = len(get_comparable_models(load_data(), load_models()))


def action(label, page, key, primary=False):
    if st.button(label, key=key, type="primary" if primary else "secondary"):
        st.switch_page("pages/" + page + ".py")


with st.container(key="overview", gap="medium"):
    with st.container(border=True, key="polish_hero", gap="small"):
        left,right=st.columns([3,2],gap="medium")
        with left:
            st.html(f'<div class="dl-brand"><img src="{BRAND_MARK_URL}" alt="DriveLens lens mark" width="42" height="42">DriveLens</div><p class="dl-subtitle">A Cloud-Based Evaluation Platform for Driving World Models</p><h1 class="dl-title">Evaluate driving world models<br>with evidence you can trace.</h1><p class="dl-subtitle">Compare benchmark performance, inspect reconstruction evidence, onboard new models, and manage the path from research to verified evaluation.</p>')
            with st.container(horizontal=True):
                action("Compare Models","compare_models","hero_compare",True)
                st.html('<a class="dl-explore" href="#platform">Explore the Platform</a>')
        with right:
            st.html(f'<div style="display:flex;justify-content:center;padding:40px"><img src="{BRAND_MARK_URL}" alt="DriveLens lens mark" width="180" height="180"></div>')
        for col,label,value in zip(st.columns(4),['WorldLens Models','Evaluation Metrics','Unique Model Pairs','Cloud Deployed'],[n,len(RADAR_METRICS)+1,n*(n-1)//2,'AWS']):
            with col: st.metric(label,str(value))

    st.html('<div id="platform" style="scroll-margin-top:70px"></div>')
    st.subheader("What DriveLens Does")
    pillars=[('COMPARE','See where models differ.','Compare benchmark profiles, reconstruction evidence, and model-specific strengths across a consistent evaluation view.','#6366F1'),('EVALUATE','Move models through a structured evaluation workflow.','Research models, assess readiness, prepare evaluation plans, submit jobs, and manage result ingestion.','#0891B2'),('VERIFY','Know where every result came from.','Track source information, compatibility, provenance, and verification before results become comparison-ready.','#8B5CF6')]
    st.html('<div class="dl-pillars">'+''.join(f'<article class="dl-pillar" style="--accent:{color}"><div class="dl-kicker">{title}</div><h3>{headline}</h3><p>{text}</p></article>' for title,headline,text,color in pillars)+'</div>')

    with st.container(gap="small"):
        st.subheader("More Than a Leaderboard")
        st.write("A leaderboard tells you the score. DriveLens also helps explain where the result came from, how it was evaluated, and whether it is ready to trust.")
        for col,title,text in zip(st.columns(3),['SOURCE-AWARE','EVIDENCE-BACKED','VERIFICATION-GATED'],['Paper, repository, benchmark, and model context stay connected to the model record.','Quantitative benchmark results are paired with official reconstruction evidence where available.','Registering a model does not automatically make it eligible for comparison.']):
            with col,st.container(border=True,height="stretch"):
                st.caption(title)
                st.write(text)
        with st.container(border=True):
            st.markdown("### Evidence Beyond Scores")
            st.write("Benchmark values explain how models differ numerically. Official reconstruction evidence helps users understand what geometric and novel-view differences can look like.")
            st.caption("OpenDWM · Official WorldLens Figure 5 example · Example annotations are not benchmark-wide scores")
            for col,row,label in zip(st.columns(3),['generated','novel','depth'],['Generated Frame','Novel View','Depth Map']):
                with col:
                    path=PROJECT_ROOT/'assets/reconstruction/worldlens_figure5'/f'opendwm_{row}.png'
                    if path.is_file(): st.image(str(path),caption=label,width="stretch")
                    else: st.info("Official preview unavailable.")
            action("View Model Comparison","compare_models","evidence_compare")

    st.subheader("How DriveLens Works")
    st.caption("From model discovery to verified comparison.")
    stages=[('Research','Discover model information'),('Register','Add reviewed model metadata'),('Evaluate','Prepare and execute evaluation work'),('Verify','Validate provenance and results'),('Compare','Unlock benchmark comparison')]
    st.html('<div class="dl-flow">'+''.join(f'<article class="dl-stage"><h4>{title}</h4><p>{text}</p></article>' for title,text in stages)+'</div>')
    st.caption("Review happens before registration. Current execution validates artifacts and ingests precomputed results; platform-run GPU evaluation is the next milestone.")

    st.subheader("From Current Platform to Full GPU Evaluation")
    left,right=st.columns(2)
    with left,st.container(border=True,height="stretch"):
        st.caption("CURRENT →")
        st.markdown("✓ Model comparison\n\n✓ Model research and onboarding\n\n✓ Evaluation readiness\n\n✓ Evaluation plans and jobs\n\n✓ Artifact validation\n\n✓ Precomputed result ingestion\n\n✓ Provenance verification")
    with right,st.container(border=True,height="stretch"):
        st.caption("NEXT MILESTONE")
        st.markdown("### Platform-Run WorldLens GPU Evaluation")
        st.write("Run the official evaluation pipeline directly from DriveLens using cloud GPU resources.")
        st.markdown("**Main Engineering Challenge**")
        st.caption("Reproducible GPU execution across heterogeneous model outputs while preserving consistent evaluation settings and trustworthy provenance.")

    st.subheader("Ready to evaluate the models?")
    with st.container(horizontal=True):
        action("Compare Models","compare_models","footer_compare",True)
        action("Research a Model","add_model","footer_research")
