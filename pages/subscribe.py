"""Collect update preferences without exposing records or sending email."""
import streamlit as st
from ui import BRAND_MARK_URL
from page_presentation import apply_subscription_styles
from subscription_store import TOPICS, subscribe

apply_subscription_styles()
with st.container(key="subscribe", gap="medium"):
    st.html(f'<header class="subscribe-header"><div class="subscribe-brand"><img src="{BRAND_MARK_URL}" alt="DriveLens lens mark">STAY UPDATED</div><h1>Follow DriveLens Updates</h1><p>Get occasional updates on new models, evaluation capabilities, and the development of platform-run WorldLens GPU evaluation.</p></header>')
    with st.form("subscription", border=True):
        email = st.text_input("Email Address", placeholder="name@example.com", max_chars=254)
        st.markdown("**What would you like updates about?**")
        topics = [key for key, label in TOPICS.items() if st.checkbox(label, value=True, key="subscribe_"+key)]
        submitted = st.form_submit_button("Subscribe to Updates", type="primary", width="stretch")
    if submitted:
        try:
            updated = subscribe(email, topics)
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Subscription preferences updated." if updated else "You're subscribed.")
            st.caption("We'll only use this email for the DriveLens updates you selected.")
    st.caption("DriveLens stores your email only for the research and platform updates you select. Subscriber information is not displayed publicly.")
    st.info("This prototype does not currently send automated marketing emails.")
    st.subheader("What You'll Hear About")
    descriptions=[('NEW MODELS','New driving world models added to the DriveLens library.'),('BENCHMARKS','Updates to evaluation metrics and supported benchmark results.'),('PLATFORM','Major DriveLens research and platform milestones.'),('GPU EVALUATION','Progress toward platform-run WorldLens GPU evaluation.')]
    for start in (0,2):
        for col,(label,text) in zip(st.columns(2),descriptions[start:start+2]):
            with col,st.container(border=True,height="stretch"):
                st.caption(label)
                st.write(text)
    st.caption("No fixed schedule. Updates are only sent for meaningful DriveLens milestones. For now, this page records opt-in preferences only; automated delivery is not enabled.")
