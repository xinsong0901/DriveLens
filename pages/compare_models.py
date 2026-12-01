from html import escape

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from shared import PROJECT_ROOT, MODEL_COLORS, RADAR_METRICS, load_data, model_label, normalize_metrics, model_strengths, quick_takeaway, load_models, get_comparable_models
from ui import page_header

page_header("Compare Models", "Select two world models to compare benchmark performance, strengths, recommendations, and visual outputs.")

df = load_data()
models = load_models()
comparable = get_comparable_models(df, models)
model_names = [model["name"] for model in comparable]
precomputed_names = {m["name"] for m in comparable if m.get("result_source") == "verified_precomputed"}

st.subheader("1. Select Models")
selected = st.multiselect(
    "Choose two models to compare",
    model_names,
    default=model_names[:2],
    max_selections=2
)

for start in range(0, len(comparable), 3):
    for col, row in zip(st.columns(3), comparable[start:start + 3]):
        with col:
            model_label(row["name"])
            st.write(row.get("venue") or "")
            st.caption("WorldLens benchmarked driving world model" if row["name"] not in precomputed_names else "Operator-verified precomputed result")

with st.expander("About the Models", expanded=False):
    for start in range(0, len(comparable), 3):
        for col, model in zip(st.columns(3), comparable[start:start + 3]):
            with col:
                model_label(model["name"])
                st.write(model["description"])
                if model.get("why_included"):
                    st.markdown("**Why included**")
                    st.caption(model["why_included"])
    if len(comparable) == 3:
        st.caption(
            "Why these three? They represent different strengths in current driving world-model research: "
            "openness and reproducibility, geometric and 4D consistency, and controllable scenario generation."
        )

st.divider()

if len(selected) != 2:
    st.info("Please select exactly two models.")
else:
    comparison = df.set_index("model").loc[selected].reset_index()

    st.subheader(f"2. Evaluation Dashboard: {selected[0]} vs {selected[1]}")

    st.caption(f"Metric cards show {selected[0]}; deltas compare against {selected[1]}.")
    metric_cols = st.columns(4)
    m1 = comparison.iloc[0]
    m2 = comparison.iloc[1]

    with metric_cols[0]:
        st.metric(
            "Subject Fidelity ↑",
            f"{m1['subject_fidelity']:.2f}",
            f"{m1['subject_fidelity'] - m2['subject_fidelity']:+.2f} vs {m2['model']}"
        )
    with metric_cols[1]:
        st.metric(
            "Temporal Consistency ↑",
            f"{m1['temporal_consistency']:.2f}%",
            f"{m1['temporal_consistency'] - m2['temporal_consistency']:+.2f} pts"
        )
    with metric_cols[2]:
        st.metric(
            "Semantic Consistency ↑",
            f"{m1['semantic_consistency']:.2f}%",
            f"{m1['semantic_consistency'] - m2['semantic_consistency']:+.2f} pts"
        )
    with metric_cols[3]:
        st.metric(
            "Novel View Quality ↑",
            f"{m1['novel_view_quality']:.2f}%",
            f"{m1['novel_view_quality'] - m2['novel_view_quality']:+.2f} pts"
        )

    st.markdown("### Performance Profile")
    st.write(
        f"Relative scores normalized to 0–100 across the {len(df)} models included in this prototype. "
        "Higher values indicate stronger relative performance."
    )
    st.caption("These values are for visualization only and are not the original WorldLens benchmark scores.")
    normalized = normalize_metrics(df)
    radar = go.Figure()
    labels = list(RADAR_METRICS.values())
    for model in selected:
        scores = normalized.loc[model].tolist()
        raw_values = df.set_index("model").loc[model, list(RADAR_METRICS)].tolist()
        radar.add_trace(go.Scatterpolar(
            r=scores + scores[:1],
            theta=labels + labels[:1],
            fill="toself",
            name=model,
            line=dict(color=MODEL_COLORS.get(model, "#64748B")),
            customdata=raw_values + raw_values[:1],
            hovertemplate=(
                "<b>%{fullData.name}</b><br>"
                "Metric: %{theta}<br>"
                "Normalized relative score: %{r:.2f} / 100<br>"
                "Original WorldLens benchmark value: %{customdata}<extra></extra>"
            ),
        ))
    radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100], tickmode="array", tickvals=[0, 25, 50, 75, 100])),
        legend=dict(orientation="h", y=-0.15),
        height=480,
        margin=dict(l=90, r=90, t=60, b=70),
    )
    radar.update_layout(paper_bgcolor="#F8FAFC", font=dict(color="#334155"))
    radar.update_polars(bgcolor="#F8FAFC", radialaxis_gridcolor="#E2E8F0", angularaxis_gridcolor="#E2E8F0")
    st.plotly_chart(radar, width="stretch")
    st.write(quick_takeaway(m1, m2))

    st.markdown("### Side-by-side metric chart")

    long_df = comparison.melt(
        id_vars=["model"],
        value_vars=[
            "subject_fidelity",
            "subject_coherence",
            "temporal_consistency",
            "semantic_consistency",
            "novel_view_quality",
        ],
        var_name="metric",
        value_name="score"
    )

    label_map = {
        "subject_fidelity": "Subject Fidelity",
        "subject_coherence": "Subject Coherence",
        "temporal_consistency": "Temporal Consistency",
        "semantic_consistency": "Semantic Consistency",
        "novel_view_quality": "Novel View Quality",
    }
    long_df["metric"] = long_df["metric"].map(label_map)

    fig = px.bar(
        long_df,
        x="metric",
        y="score",
        color="model",
        color_discrete_map={**MODEL_COLORS, **{n: "#64748B" for n in selected if n not in MODEL_COLORS}},
        barmode="group",
        title="WorldLens Metric Comparison"
    )
    fig.update_layout(paper_bgcolor="#F8FAFC", plot_bgcolor="#F8FAFC", font=dict(color="#334155"))
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, width="stretch")

    display_cols = [
        "model",
        "subject_fidelity",
        "subject_coherence",
        "temporal_consistency",
        "semantic_consistency",
        "geometric_discrepancy",
        "novel_view_quality",
    ]
    with st.expander("Show raw benchmark data"):
        st.dataframe(comparison[display_cols], width="stretch")

    st.markdown("### Model Insights")
    st.caption("Strengths are based on raw metrics relative to the other selected model. Ties are not counted as strengths.")
    for col, (model, other) in zip(st.columns(2), [(m1, m2), (m2, m1)]):
        with col:
            model_label(model["model"])
            strengths = model_strengths(model, other)
            if strengths:
                st.markdown("\n".join(f"- {strength}" for strength in strengths))
            else:
                st.write("No strictly stronger metrics in this comparison.")


    st.markdown("### Recommendation")
    recommendation_rules = [
        ("Best for Subject Fidelity", "subject_fidelity", True),
        ("Best for Temporal Stability", "temporal_consistency", True),
        ("Best for Novel View Quality", "novel_view_quality", True),
        ("Best for Geometric Consistency", "geometric_discrepancy", False),
    ]
    recommendation_cols = st.columns(4)
    for col, (label, metric, higher_is_better) in zip(recommendation_cols, recommendation_rules):
        if m1[metric] == m2[metric]:
            recommendation = "Tie"
        elif (m1[metric] > m2[metric]) == higher_is_better:
            recommendation = m1["model"]
        else:
            recommendation = m2["model"]
        with col:
            accent = MODEL_COLORS.get(recommendation, "#64748B")
            st.markdown(
                f'<div class="recommendation-card" style="--model-color:{accent}">'
                f'<div class="priority">{label.removeprefix("Best for ")}</div>'
                f'<div class="winner">{escape(recommendation)}</div></div>',
                unsafe_allow_html=True,
            )
    st.caption(
        "There is no single overall winner because different evaluation priorities favor different models."
    )

    st.divider()
    from reconstruction_view import show_reconstruction
    show_reconstruction([next(m for m in comparable if m["name"] == name) for name in selected])

st.divider()
if any(name in precomputed_names for name in selected):
    st.caption("Sources: original models use published WorldLens results; added models use operator-verified precomputed bundles. No GPU evaluation was performed by this platform.")
else:
    st.caption("Source: WorldLens benchmark, Generation + Reconstruction results (Table 1).")
