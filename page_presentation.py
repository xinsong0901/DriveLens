"""Shared presentation helpers with explicitly scoped page styles."""
from html import escape
import streamlit as st


# Compatibility: st-key-* classes come from explicit container keys.
# data-testid and button[kind] selectors depend on Streamlit DOM structure;
# keep them inside Overview/onboarding scopes and recheck after upgrades.
def apply_page_polish():
    st.html("""<style>
    .st-key-overview, .st-key-onboarding { color: #334155; }
    :is(.st-key-overview, .st-key-onboarding) [class*="st-key-polish_"] {
        background: white; border: 1px solid #E2E8F0; border-radius: 14px;
        box-shadow: 0 3px 14px rgba(15,23,42,.045); padding: 24px;
    }
    :is(.st-key-overview, .st-key-onboarding) .hero { border: 0; padding: 0; margin: 0; }
    .st-key-overview .st-key-polish_hero {background:linear-gradient(115deg,#EEF2FF,#F8FAFC 55%,#ECFEFF);}
    .st-key-overview .hero h1 { font-size: clamp(30px,3.5vw,46px); max-width: 800px; }
    :is(.st-key-overview, .st-key-onboarding) h3 { font-size: 22px; letter-spacing: -.02em; }
    :is(.st-key-overview, .st-key-onboarding) [data-testid="stCaptionContainer"] p { color: #64748B; }
    :is(.st-key-overview, .st-key-onboarding) button[kind="primary"] {
        background: #0F172A; color: white; border-color: #0F172A;
    }
    :is(.st-key-overview, .st-key-onboarding) button { border-radius: 8px; }
    :is(.st-key-overview, .st-key-onboarding) button:focus-visible { outline: 2px solid #6366F1; outline-offset: 3px; }
    .st-key-overview [data-testid="stMetric"] { box-shadow: 0 3px 14px rgba(15,23,42,.035); padding: 20px; }
    .st-key-overview [data-testid="stMetricValue"] { font-size: 28px; font-weight: 650; }
    .st-key-onboarding [data-testid="stForm"] { border: 0; padding: 0; }
    .st-key-onboarding [data-testid="stAlert"] { border-radius: 10px; }
    /* App-owned classes: limited to the AI research workflow. */
    .st-key-onboarding .research-workflow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:4px 0 16px}
    .st-key-onboarding .research-step{background:#FFFFFF;border:1px solid #CBD5E1;border-radius:10px;padding:18px;min-width:0}
    .st-key-onboarding .research-step-number{color:#4F46E5;font-size:23px;font-weight:700;line-height:1.2;margin-bottom:14px}
    .st-key-onboarding .research-step h4{color:#0F172A;font-size:17px;font-weight:650;line-height:1.3;margin:0 0 10px;padding:0}
    .st-key-onboarding .research-step p{color:#475569;font-size:14px;line-height:1.55;margin:0;overflow-wrap:anywhere}
    @media(max-width:1000px){.st-key-onboarding .research-workflow{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:640px){.st-key-onboarding .research-workflow{grid-template-columns:1fr}}

    </style>""")


def workflow(steps):
    """Present numbered title/description pairs without interactive behavior."""
    st.html('<div class="research-workflow">' + ''.join(
        f'<article class="research-step"><div class="research-step-number">{index:02d}</div>'
        f'<h4>{escape(title)}</h4><p>{escape(description)}</p></article>'
        for index, (title, description) in enumerate(steps, 1)
    ) + '</div>')


# Methodology uses app-owned .meth classes only, not Streamlit DOM selectors.
METHODOLOGY_STYLE = """
<style>
.meth {color:#334155; line-height:1.55; max-width:1100px; margin:auto; overflow-wrap:anywhere}
.meth h1,.meth h2,.meth h3 {color:#0F172A; line-height:1.2; letter-spacing:-.02em}
.meth h1 {font-size:clamp(1.9rem,4vw,2.8rem); margin:.4rem 0 1rem}
.meth h2 {font-size:1.5rem; margin:0 0 1rem}.meth h3 {font-size:1.07rem; margin:0 0 .65rem}
.meth section {margin:2.1rem 0; scroll-margin-top:5rem}
.meth p {margin:.55rem 0}.meth .eyebrow {font-size:.76rem; font-weight:700; letter-spacing:.13em; color:#475569}
.meth .mc,.meth header {background:white; padding:clamp(1rem,2vw,1.55rem); border:1px solid #E2E8F0; border-radius:12px}
.meth .mg {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
.meth .badges,.meth nav {display:flex;flex-wrap:wrap;gap:.4rem .65rem}
.meth .badges span {color:#334155;background:#F1F5F9;border-radius:1rem;padding:.2rem .65rem;font-size:.77rem}
.meth .note {background:#F1F5F9;border-left:3px solid #64748B;padding:.8rem 1rem;border-radius:4px}
.meth .low,.meth .badges .low {background:#FFF7ED;color:#7C2D12;border-color:#C2410C}
.meth a {color:#334E83;text-decoration:underline}.meth nav {margin:1rem 0}
.meth table {width:100%;border-collapse:collapse;background:white}.meth th,.meth td {padding:.55rem;text-align:left;border-bottom:1px solid #E2E8F0}
.meth th {color:#0F172A;background:#F1F5F9}.meth ol,.meth ul {padding-left:1.35rem}
.meth li {margin:.28rem 0}.meth code {white-space:normal;color:#0F172A}
.meth .summary-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.6rem}
.meth .three-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.75rem;margin-bottom:.75rem}
.meth details {border-top:1px solid #E2E8F0;margin-top:.65rem;padding:.65rem 0}
.meth summary {cursor:pointer;color:#3730A3;font-weight:600}
.meth summary:focus-visible {outline:2px solid #6366F1;outline-offset:3px}
.meth #guide-reconstruction .mc {border-top:2px solid #C4B5FD}
.meth #guide-sources h2 {font-size:1.05rem}
@media(max-width:640px){.meth .summary-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.meth .three-grid{grid-template-columns:1fr}}
@media(max-width:640px){.meth .mg {grid-template-columns:1fr}.meth th,.meth td {padding:.35rem .22rem;font-size:.82rem}}
</style>
"""


def apply_methodology_styles():
    st.html(METHODOLOGY_STYLE)


def methodology_card(title, body):
    """Trusted, developer-authored methodology content only."""
    return f'<article class="mc"><h3>{title}</h3>{body}</article>'


def methodology_details(title, body):
    """Native keyboard-accessible disclosure, collapsed by default."""
    return f'<details><summary>{title}</summary>{body}</details>'



def apply_overview_styles():
    """Scoped to Overview keys and app-owned classes; no other page changes."""
    st.html("""<style>
    .st-key-overview .dl-brand{display:flex;align-items:center;gap:10px;font-size:34px;font-weight:750;color:#0F172A}
    .st-key-overview .dl-brand img{width:42px;height:42px}
    .st-key-overview .dl-title{font-size:clamp(28px,3vw,38px);line-height:1.12;letter-spacing:-.035em;color:#0F172A;margin:16px 0}
    .st-key-overview .dl-subtitle{color:#475569;font-size:15px;line-height:1.55}
    .st-key-overview .dl-preview{background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:18px;color:#334155;font-size:13px}
    .st-key-overview .dl-preview svg{display:block;height:138px;width:100%}
    .st-key-overview .dl-kicker{color:#64748B;font-size:11px;font-weight:650;letter-spacing:.1em}
    .st-key-overview .dl-preview footer{margin-top:12px;color:#475569;font-size:10px;letter-spacing:.06em}
    .st-key-overview .dl-explore{display:inline-block;padding:9px 14px;border:1px solid #CBD5E1;border-radius:8px;color:#334155;background:white;text-decoration:none;font-size:14px}
    .st-key-overview .dl-explore:focus-visible{outline:2px solid #6366F1}
    .st-key-overview .dl-pillars{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
    .st-key-overview .dl-pillar{background:white;border:1px solid #E2E8F0;border-top:3px solid var(--accent);border-radius:12px;padding:20px}
    .st-key-overview .dl-pillar h3{font-size:19px;margin:12px 0;line-height:1.3}
    .st-key-overview .dl-pillar p{font-size:14px;color:#475569;margin:0}
    .st-key-overview .dl-flow{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));margin:18px 0}
    .st-key-overview .dl-stage{border-top:2px solid #C7D2FE;padding:16px 12px 0 0;position:relative}
    .st-key-overview .dl-stage:before{content:"";position:absolute;top:-5px;left:0;width:8px;height:8px;border-radius:50%;background:#6366F1}
    .st-key-overview .dl-stage h4{font-size:16px;margin:0 0 8px}.st-key-overview .dl-stage p{font-size:13px;color:#64748B;margin:0}
    .st-key-overview [data-testid="stMetric"]{padding:10px 14px;box-shadow:none;background:transparent;border:0;border-right:1px solid #E2E8F0}
    .st-key-overview [data-testid="stMetricValue"]{font-size:24px}
    @media(max-width:640px){.st-key-overview .dl-pillars{grid-template-columns:1fr}.st-key-overview .dl-flow{grid-template-columns:1fr}.st-key-overview .dl-stage{border-top:0;border-left:2px solid #C7D2FE;padding:0 0 22px 18px}.st-key-overview .dl-stage:before{top:3px;left:-5px}}
    </style>""")



def apply_about_styles():
    """About-only product styling; explicit keys avoid Streamlit DOM selectors."""
    st.html("""<style>
    .st-key-about .about-header{border-bottom:1px solid #E2E8F0;padding-bottom:20px}
    .st-key-about .about-brand{display:flex;align-items:center;gap:10px;color:#4F46E5;font-size:12px;font-weight:700;letter-spacing:.12em}
    .st-key-about .about-brand img{width:36px;height:36px}
    .st-key-about h1{font-size:clamp(30px,4vw,42px);letter-spacing:-.035em}
    .st-key-about .about-header p{max-width:760px;color:#475569;line-height:1.6}
    .st-key-about_creator{background:#FFFFFF;border-top:3px solid #6366F1!important;box-shadow:0 3px 14px rgba(15,23,42,.035)}
    .st-key-about .creator-name{font-size:30px;letter-spacing:-.025em;margin:0;color:#0F172A}
    .st-key-about .creator-role{color:#4F46E5;font-size:14px;font-weight:600;margin:4px 0 12px}
    .st-key-about .research-tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
    .st-key-about .research-tags span{background:#F1F5F9;border:1px solid #E2E8F0;border-radius:20px;padding:5px 10px;font-size:12px;color:#475569;max-width:100%;overflow-wrap:anywhere}
    </style>""")



def apply_subscription_styles():
    """Subscribe-only layout. Form button testid depends on Streamlit DOM."""
    st.html("""<style>
    .st-key-subscribe{max-width:760px;margin:0 auto}
    .st-key-subscribe .subscribe-brand{display:flex;align-items:center;gap:10px;color:#4F46E5;font-size:12px;font-weight:700;letter-spacing:.12em}
    .st-key-subscribe .subscribe-brand img{width:34px;height:34px}
    .st-key-subscribe h1{font-size:clamp(28px,4vw,38px);letter-spacing:-.03em}
    .st-key-subscribe .subscribe-header p{color:#475569;line-height:1.6}
    .st-key-subscribe [data-testid="stForm"]{background:#FFFFFF;box-shadow:0 3px 14px rgba(15,23,42,.035)}
    .st-key-subscribe [data-testid="stFormSubmitButton"] button{background:#4F46E5;color:white;border-color:#4F46E5}
    .st-key-subscribe [data-testid="stFormSubmitButton"] button:focus-visible{outline:2px solid #0891B2;outline-offset:3px}
    </style>""")
