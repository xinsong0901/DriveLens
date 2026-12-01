"""A concise product and creator story; no evaluation actions."""
import streamlit as st
from ui import BRAND_MARK_URL
from page_presentation import apply_about_styles
from reconstruction_view import SOURCE

apply_about_styles()
with st.container(key="about", gap="medium"):
    st.html(f'<header class="about-header"><div class="about-brand"><img src="{BRAND_MARK_URL}" alt="DriveLens lens mark">ABOUT</div><h1>About DriveLens</h1><p>A research project exploring clearer, more structured, and more transparent evaluation of driving world models.</p></header>')

    with st.container(border=True, gap="small"):
        st.subheader("What is DriveLens?")
        st.write("DriveLens is a cloud-based research platform for comparing, evaluating, and verifying driving world models.")
        st.write("It brings benchmark results, qualitative evidence, model research, evaluation workflows, and result provenance into one structured interface.")
        st.caption("Compare · Evaluate · Verify")

    with st.container(gap="small"):
        st.subheader("Why I Built DriveLens")
        st.write("Driving world model evaluation is often fragmented across research papers, benchmark tables, repositories, visual examples, and separate evaluation scripts.")
        st.write("This makes it difficult to understand where results come from, how models should be compared, and when a new model is actually ready for evaluation.")
        st.write("I built DriveLens to bring these pieces into one more structured and transparent workflow.")

    with st.container(border=True, key="about_creator", gap="small"):
        st.subheader("About the Creator")
        left,right=st.columns([3,2],gap="medium")
        with left:
            st.html('<h3 class="creator-name">Xinyue Song</h3><p class="creator-role">Researcher &amp; Developer</p>')
            st.write("I am an MSIT student at Clark University with a focus on cloud computing and AI systems. My research experience includes autonomous-driving research at Wayne State University, where I have worked with driving world models and model evaluation.")
            st.write("I designed and developed DriveLens to explore how world model evaluation can become more transparent, structured, and cloud-based.")
        with right:
            st.markdown("**What I Built**")
            st.markdown("- Platform architecture\n- Model comparison workflow\n- AI-assisted model research and onboarding\n- Evaluation and verification workflow\n- AWS cloud deployment")
        interests=['Cloud Computing','AI Evaluation','Driving World Models','Autonomous Systems','Model Evaluation Infrastructure']
        st.html('<div class="research-tags">'+''.join(f'<span>{tag}</span>' for tag in interests)+'</div>')

    with st.container(gap="small"):
        st.subheader("Current Focus")
        st.markdown("### Platform-Run WorldLens GPU Evaluation")
        st.write("The current DriveLens prototype can manage model research, evaluation planning, jobs, artifact validation, precomputed result ingestion, and result verification.")
        st.write("The next step is to run the WorldLens evaluation pipeline directly from DriveLens using cloud GPU resources.")
        with st.container(border=True):
            st.markdown("**Main Engineering Challenge**")
            st.caption("Building a reproducible GPU evaluation environment that can handle different model outputs while preserving consistent evaluation settings and trustworthy provenance.")

    st.divider()
    st.caption("Built with: Python · Streamlit · AWS EC2 · OpenAI API · Plotly · WorldLens")
    st.caption("Cloud-Deployed Research Prototype · Evaluation source: WorldLens")
    st.markdown(f"[WorldLens paper]({SOURCE})")
