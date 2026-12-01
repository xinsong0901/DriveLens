import streamlit as st
from ui import apply_styles

st.set_page_config(page_title="DriveLens | World Model Evaluation", layout="wide", initial_sidebar_state="expanded")
apply_styles()
page = st.navigation([
    st.Page("pages/overview.py", title="Overview", default=True),
    st.Page("pages/compare_models.py", title="Compare Models", url_path="compare-models"),
    st.Page("pages/model_library.py", title="Model Library", url_path="model-library"),
    st.Page("pages/add_model.py", title="Add / Research Model", url_path="add-model"),
    st.Page("pages/methodology.py", title="Methodology", url_path="methodology"),
    st.Page("pages/about.py", title="About", url_path="about"),
    st.Page("pages/subscribe.py", title="Subscribe", url_path="subscribe"),
], position="sidebar")
page.run()
st.set_page_config(page_title="DriveLens | World Model Evaluation")
