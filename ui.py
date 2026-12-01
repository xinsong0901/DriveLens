import streamlit as st
from urllib.parse import quote

BRAND_MARK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="none" stroke="#4F46E5" stroke-width="2.5"/><path d="M13 38L21 17M35 38L27 17" fill="none" stroke="#0891B2" stroke-width="2"/><circle cx="24" cy="23" r="4" fill="#4F46E5"/></svg>'
BRAND_MARK_URL = "data:image/svg+xml," + quote(BRAND_MARK)



# These narrowly scoped data-testid selectors and aria-current depend on
# Streamlit navigation DOM; verify active/hover/collapse after upgrades.
NAVIGATION_STYLE = """<style>
/* Streamlit main-menu trigger only. Confirmed span DOM locally; recheck on upgrades.
   Keep the header, toolbar, status indicators and sidebar controls intact. */
span[data-testid="stMainMenu"] { display: none !important; }
[data-testid="stSidebar"] {background:#F1F5F9; border-right:1px solid #CBD5E1;}
[data-testid="stSidebarNav"] {padding-top:.5rem;}
/* Streamlit-owned navigation container: recheck this selector on upgrades. */
[data-testid="stSidebarNav"]::before {content:"DriveLens";display:block;color:#0F172A;font-size:25px;font-weight:700;padding:0 24px 4px 60px;background:url("BRAND_MARK_URL") 22px 0/30px 30px no-repeat;}
[data-testid="stSidebarNav"]::after {content:none;}
[data-testid="stSidebarNavItems"]::before {content:"World Model Evaluation";display:block;color:#475569;font-size:12px;padding:0 12px 16px;}
[data-testid="stSidebarNav"] li {margin:2px 0;}
[data-testid="stSidebarNav"] a {
    color:#475569; background:transparent; border-left:3px solid transparent;
    border-radius:6px; padding:8px 10px; font-weight:400;
}
[data-testid="stSidebarNav"] a span {color:inherit; font-weight:inherit;}
[data-testid="stSidebarNav"] a:hover {background:#E2E8F0; color:#0F172A;}
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background:#E0E7FF; color:#3730A3; border-left-color:#6366F1; font-weight:600;
}
[data-testid="stSidebarNav"] a:focus-visible {outline:2px solid #6366F1; outline-offset:2px;}
</style>"""


def apply_styles():
    st.markdown('<style>\n.stApp { background: #F8FAFC; color: #334155; }\n[data-testid="stHeader"] { background: #F8FAFC; }\nh1, h2, h3, h4 { color: #0F172A; }\n[data-testid="stCaptionContainer"] { color: #64748B; }\nhr { border-color: #E2E8F0; }\n[data-testid="stMetric"] { background: white; border: 1px solid #E2E8F0;\n    border-radius: 10px; padding: 16px; }\n[data-testid="stMetricValue"] { color: #0F172A; }\n.hero { padding: 0 0 24px; border-bottom: 1px solid #E2E8F0; margin-bottom: 24px; }\n.hero .eyebrow { color: #64748B; font-size: 12px; letter-spacing: .16em;\n    font-weight: 650; margin-bottom: 10px; }\n.hero h1 { font-size: clamp(26px, 3vw, 38px); line-height: 1.2;\n    font-weight: 650; letter-spacing: -.025em; padding: 0; margin: 0 0 12px; }\n.hero .subtitle { color: #334155; font-size: 16px; margin: 0 0 12px; }\n.hero .metadata { color: #64748B; font-size: 12px; margin: 0; }\n.model-label { border-left: 3px solid var(--model-color); padding-left: 10px;\n    color: #0F172A; font-weight: 600; font-size: 19px; margin: 6px 0 12px; }\n.recommendation-card { background: white; border: 1px solid #E2E8F0;\n    border-top: 3px solid var(--model-color); border-radius: 10px;\n    padding: 16px; min-height: 112px; margin-bottom: 12px; }\n.recommendation-card .priority { color: #64748B; font-size: 13px; margin-bottom: 12px; }\n.recommendation-card .winner { color: #0F172A; font-size: 19px; font-weight: 600; }\n\n[data-testid="stSidebar"] { background: #F1F5F9; border-right: 1px solid #E2E8F0; }\n[data-testid="stSidebarNav"] a { color: #334155; }\n.summary-card { background: white; border: 1px solid #E2E8F0; border-radius: 10px;\n    padding: 18px 14px; color: #0F172A; font-weight: 600; margin: 8px 0 20px; }\n</style>', unsafe_allow_html=True)
    st.html(NAVIGATION_STYLE.replace("BRAND_MARK_URL", BRAND_MARK_URL))


def page_header(title, subtitle):
    st.markdown(f'''<div class="hero"><div class="eyebrow">DRIVELENS · WORLD MODEL EVALUATION</div><h1>{title}</h1><p class="subtitle">{subtitle}</p><p class="metadata">WorldLens Benchmark · Prototype V2</p></div>''', unsafe_allow_html=True)
