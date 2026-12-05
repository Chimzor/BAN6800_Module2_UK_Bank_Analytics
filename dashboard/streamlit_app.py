"""Stakeholder dashboard for the BAN6800 Module 5 presentation.

The dashboard deliberately presents the Module 4 model as a withheld validation
probe. It does not expose a customer scoring workflow or imply that the proxy
target is churn.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


TRAINING = load_json("training_results.json")
FAIRNESS = load_json("fairness_report.json")
XAI = load_json("xai_report.json")
COUNTERFACTUALS = load_json("counterfactuals.json")
SENSITIVITY = load_json("sensitivity_report.json")
AUDIT = load_json("data_audit.json")

BEST = TRAINING["best_model"]
RESULT = TRAINING["results"][BEST]
TEST = RESULT["test"]
THRESHOLD = float(TRAINING["thresholds"][BEST])

GOLD = "#F5C344"
INK = "#101827"
BLUE = "#2F6BFF"
RED = "#E25555"
MINT = "#27AE8B"
PAPER = "#F5F7FB"

st.set_page_config(
    page_title="UK Bank Model Evidence",
    page_icon="▰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
      .stApp {{ background: {PAPER}; color: {INK}; }}
      [data-testid="stSidebar"] {{ background: {INK}; }}
      [data-testid="stSidebar"] * {{ color: #F8FAFC; }}
      .block-container {{ max-width: 1240px; padding-top: 1.3rem; padding-bottom: 3rem; }}
      .hero {{
        background: linear-gradient(118deg, {INK} 0%, #18243A 68%, #253452 100%);
        color: white; border-radius: 22px; padding: 30px 34px 26px 34px;
        box-shadow: 0 16px 40px rgba(16,24,39,.16); margin-bottom: 20px;
      }}
      .eyebrow {{ color: {GOLD}; font-weight: 800; letter-spacing: .14em; font-size: .78rem; }}
      .hero h1 {{ margin: 8px 0 6px 0; font-size: 2.25rem; line-height: 1.08; }}
      .hero p {{ margin: 0; color: #D6DEEB; font-size: 1.02rem; max-width: 900px; }}
      .status {{
        display: inline-block; margin-top: 18px; padding: 7px 12px; border-radius: 999px;
        background: rgba(226,85,85,.18); border: 1px solid rgba(255,132,132,.55);
        color: #FFD5D5; font-weight: 800; font-size: .84rem;
      }}
      .notice {{
        background: #FFF8E2; border-left: 5px solid {GOLD}; color: #44320A;
        border-radius: 10px; padding: 13px 16px; margin: 10px 0 18px 0;
      }}
      .good {{ background:#EAF8F4; border-left-color:{MINT}; color:#12483B; }}
      .bad {{ background:#FFF0F0; border-left-color:{RED}; color:#692525; }}
      [data-testid="stMetric"] {{
        background: white; border: 1px solid #E4E9F2; padding: 15px 16px;
        border-radius: 15px; box-shadow: 0 7px 20px rgba(16,24,39,.06);
      }}
      div[data-testid="stMetricValue"] {{ color: {INK}; }}
      h2, h3 {{ color: {INK}; }}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### BAN6800 · Module 5")
    st.caption("Stakeholder evidence dashboard")
    page = st.radio(
        "View",
        ["Evidence overview", "Model results", "Explainability", "What-if analysis", "Fairness", "Transparency"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Decision gate**")
    st.error("WITHHELD — decision use prohibited", icon="⛔")
    st.caption("The executed target is high-value status, not churn. Human approval is mandatory for any future use.")

st.markdown(
    """
    <section class="hero">
      <div class="eyebrow">UK RETAIL BANK · MODEL EVIDENCE</div>
      <h1>What the current data can—and cannot—support</h1>
      <p>A plain-language view of model performance, explainability, fairness and the evidence gap that blocks customer use.</p>
      <div class="status">MODEL STATUS · WITHHELD</div>
    </section>
    """,
    unsafe_allow_html=True,
)


def plot_layout(fig: go.Figure, *, height: int = 410) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=55, b=30),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", color=INK),
        title_font=dict(size=18, color=INK),
        legend_title_text="",
    )
    return fig


if page == "Evidence overview":
    st.markdown(
        '<div class="notice bad"><strong>Central finding:</strong> the dataset contains no churn outcomes. The validation probe performs at chance level, so it cannot support customer decisions.</div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Churn labels", f"{AUDIT['churn_label_non_null']:,} / {AUDIT['rows']:,}")
    c2.metric("Test ROC–AUC", f"{TEST['roc_auc']:.3f}", "chance ≈ 0.500")
    c3.metric("Region impact ratio", f"{FAIRNESS['attributes']['region']['disparate_impact_ratio_min_max']:.2f}", "floor = 0.80", delta_color="inverse")
    c4.metric("Max decision flips", f"{SENSITIVITY['max_decision_flip_rate']:.0%}", "under perturbation", delta_color="inverse")

    st.subheader("Evidence chain")
    a, b, c = st.columns(3)
    with a:
        st.markdown("#### 1 · Intended decision")
        st.write("Identify customers at risk of leaving so service teams can intervene responsibly.")
    with b:
        st.markdown("#### 2 · Available evidence")
        st.write("A single customer-profile snapshot with demographics and balance-derived high-value status.")
    with c:
        st.markdown("#### 3 · Release outcome")
        st.write("No churn model was trained. A proxy probe was validated and withheld after failing utility and fairness gates.")

    st.subheader("Why a weak result still matters")
    st.write(
        "The work prevents a misleading deployment. Including balance—used to define the proxy label—creates an AUC of "
        f"{TRAINING['results']['naive_leakage']['auc']:.4f}, but that is leakage rather than predictive insight."
    )

elif page == "Model results":
    st.markdown('<div class="notice"><strong>Plain language:</strong> the selected gradient-boosting probe ranks positive and negative cases little better than a coin flip.</div>', unsafe_allow_html=True)
    rows = []
    for key, label in [("logistic_regression", "Logistic regression"), ("random_forest", "Random forest"), ("gradient_boosting", "Gradient boosting")]:
        r = TRAINING["results"][key]["test"]
        rows.append({"Model": label, "ROC–AUC": r["roc_auc"], "Lower CI": r["auc_ci_lower"], "Upper CI": r["auc_ci_upper"], "PR–AUC": r["pr_auc"]})
    rows.append({"Model": "Naive leakage model", "ROC–AUC": TRAINING["results"]["naive_leakage"]["auc"], "Lower CI": TRAINING["results"]["naive_leakage"]["ci_lower"], "Upper CI": TRAINING["results"]["naive_leakage"]["ci_upper"], "PR–AUC": None})
    model_df = pd.DataFrame(rows)
    fig = px.bar(model_df, x="ROC–AUC", y="Model", orientation="h", color="Model", text=model_df["ROC–AUC"].map(lambda v: f"{v:.3f}"), color_discrete_sequence=["#8FA8D8", "#5D7EC3", BLUE, RED])
    fig.add_vline(x=0.5, line_dash="dash", line_color="#667085", annotation_text="chance")
    fig.update_xaxes(range=[0.4, 1.04], title="ROC–AUC")
    fig.update_yaxes(title="")
    fig.update_traces(textposition="outside")
    fig.update_layout(showlegend=False, title="Discrimination is at chance unless leakage is introduced")
    st.plotly_chart(plot_layout(fig), width="stretch")

    left, right = st.columns([1.05, 1])
    with left:
        cm = [[TEST["tn"], TEST["fp"]], [TEST["fn"], TEST["tp"]]]
        fig = go.Figure(go.Heatmap(z=cm, x=["Predicted 0", "Predicted 1"], y=["Actual 0", "Actual 1"], text=cm, texttemplate="%{text}", colorscale=[[0, "#EEF2F8"], [1, BLUE]], showscale=False))
        fig.update_layout(title=f"Confusion matrix at threshold {THRESHOLD:.3f}")
        st.plotly_chart(plot_layout(fig, height=360), width="stretch")
    with right:
        st.markdown("#### Selected model")
        st.write("Gradient boosting was selected by cross-validated AUC, but all candidates remain within one standard error of chance.")
        st.metric("95% confidence interval", f"{TEST['auc_ci_lower']:.3f}–{TEST['auc_ci_upper']:.3f}")
        st.metric("Permutation test", f"p = {TEST['permutation_p']:.3f}")
        st.caption("The interval crosses 0.50 and the permutation test is not significant.")

elif page == "Explainability":
    st.markdown('<div class="notice"><strong>Interpretation rule:</strong> SHAP can explain how a weak model calculates a score; it cannot make the score useful or causal.</div>', unsafe_allow_html=True)
    importance = pd.DataFrame(XAI["global"]["top_features"][:8])
    importance["label"] = importance["feature"].str.replace("_", " ").str.replace("job classification ", "Job: ").str.replace("region ", "Region: ").str.title()
    fig = px.bar(importance.sort_values("mean_abs_shap"), x="mean_abs_shap", y="label", orientation="h", color="mean_abs_shap", color_continuous_scale=[[0, "#D9E2F3"], [1, BLUE]])
    fig.update_layout(title="Global SHAP importance", coloraxis_showscale=False)
    fig.update_xaxes(title="Mean absolute SHAP value (log-odds)")
    fig.update_yaxes(title="")
    st.plotly_chart(plot_layout(fig), width="stretch")

    st.subheader("Three sample predictions")
    samples = pd.DataFrame([
        {"Case": "Highest score", "Gender": "Male", "Age": 33, "Region": "England", "Job": "Blue Collar", "Tenure": "269 days", "Proxy score": 0.4151, "Observed proxy": 1, "Main SHAP drivers": "Tenure ↑, age ↑, white-collar encoding ↑"},
        {"Case": "Median score", "Gender": "Female", "Age": 26, "Region": "Wales", "Job": "White Collar", "Tenure": "46 days", "Proxy score": 0.2512, "Observed proxy": 1, "Main SHAP drivers": "Wales ↑, tenure ↓, age ↑"},
        {"Case": "Lowest score", "Gender": "Female", "Age": 32, "Region": "England", "Job": "Blue Collar", "Tenure": "10 days", "Proxy score": 0.1022, "Observed proxy": 0, "Main SHAP drivers": "Tenure ↓, age ↓, job other ↓"},
    ])
    st.dataframe(samples, width="stretch", hide_index=True, column_config={"Proxy score": st.column_config.NumberColumn(format="%.3f")})
    st.caption("These are high-value proxy scores, not churn probabilities. They are examples from the held-out test set and are not actionable.")

    st.subheader("Explanation stability")
    c1, c2 = st.columns(2)
    c1.metric("SHAP rank stability", f"{XAI['global']['rank_stability_spearman_mean']:.2f}", f"minimum {XAI['global']['rank_stability_spearman_min']:.2f}")
    agreements = XAI["local"]["shap_lime_rank_agreement"]
    c2.metric("SHAP–LIME rank agreement", f"{sum(agreements)/len(agreements):.2f}", "poor across all 3 cases", delta_color="inverse")

elif page == "What-if analysis":
    st.markdown('<div class="notice"><strong>Audited what-if explorer:</strong> choose a perturbation to see the measured change across the held-out test set. This is safer than presenting an unapproved customer scorer.</div>', unsafe_allow_html=True)
    scenario_df = pd.DataFrame(SENSITIVITY["scenarios"])
    groups = {
        "Age": scenario_df[scenario_df["scenario"].str.startswith("age")],
        "Tenure": scenario_df[scenario_df["scenario"].str.startswith("tenure")],
        "Gender": scenario_df[scenario_df["scenario"].str.startswith("gender")],
        "Region": scenario_df[scenario_df["scenario"].str.startswith("region")],
        "Job classification": scenario_df[scenario_df["scenario"].str.startswith("job")],
    }
    feature = st.selectbox("Feature to perturb", list(groups))
    subset = groups[feature].copy()
    chosen = st.selectbox("Audited scenario", subset["scenario"].tolist())
    row = subset[subset["scenario"] == chosen].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Mean absolute score change", f"{row['mean_abs_delta']:.3f}")
    c2.metric("Decision flip rate", f"{row['decision_flip_rate']:.1%}")
    c3.metric("Risk-band change rate", f"{row['band_change_rate']:.1%}")
    fig = go.Figure()
    fig.add_bar(name="Decision flips", x=subset["scenario"], y=subset["decision_flip_rate"], marker_color=GOLD)
    fig.add_bar(name="Risk-band changes", x=subset["scenario"], y=subset["band_change_rate"], marker_color=BLUE)
    fig.update_yaxes(tickformat=".0%", title="Share of test cases")
    fig.update_xaxes(title="")
    fig.update_layout(title=f"Measured sensitivity · {feature}", barmode="group")
    st.plotly_chart(plot_layout(fig), width="stretch")

    st.subheader("Counterfactual check")
    base = COUNTERFACTUALS["grid"]["base_score"]
    st.markdown(
        f'<div class="notice bad">A customer with a base score of <strong>{base:.3f}</strong> crosses the {THRESHOLD:.3f} threshold when tenure moves from 84 to <strong>150 days</strong> and also when it falls to <strong>60 days</strong>. A rule that points both ways is noise, not coherent recourse.</div>',
        unsafe_allow_html=True,
    )

elif page == "Fairness":
    st.markdown('<div class="notice bad"><strong>Fairness gate failed:</strong> regional selection rates produce an impact ratio of 0.25, below the 0.80 review floor. Northern Ireland is also underpowered.</div>', unsafe_allow_html=True)
    region = pd.DataFrame(FAIRNESS["attributes"]["region"]["groups"])
    fig = px.bar(region, x="group", y="selection_rate", text=region["selection_rate"].map(lambda x: f"{x:.1%}"), color="sample_sufficient", color_discrete_map={True: BLUE, False: GOLD})
    fig.update_traces(textposition="outside")
    fig.update_yaxes(tickformat=".0%", title="Selection rate", range=[0, 0.46])
    fig.update_xaxes(title="")
    fig.update_layout(title="Selection rate varies materially by region", legend_title_text="Sample sufficient")
    st.plotly_chart(plot_layout(fig), width="stretch")
    st.caption("Northern Ireland: n=52 in the test set; result is shown but flagged as underpowered.")

    st.subheader("Mitigation trade-off")
    mitigation_rows = []
    for attr, values in FAIRNESS["mitigation"].items():
        mitigation_rows += [
            {"Attribute": attr.replace("_", " ").title(), "Stage": "Before", "Accuracy": values["before"]["accuracy"], "Parity gap": values["before"]["dp_difference"]},
            {"Attribute": attr.replace("_", " ").title(), "Stage": "After", "Accuracy": values["after"]["accuracy"], "Parity gap": values["after"]["dp_difference"]},
        ]
    mitigation = pd.DataFrame(mitigation_rows)
    left, right = st.columns(2)
    with left:
        fig = px.bar(mitigation, x="Attribute", y="Accuracy", color="Stage", barmode="group", color_discrete_map={"Before": "#8396B7", "After": MINT})
        fig.update_yaxes(tickformat=".0%", range=[0, .72])
        fig.update_layout(title="Accuracy falls after post-processing")
        st.plotly_chart(plot_layout(fig, height=360), width="stretch")
    with right:
        fig = px.bar(mitigation, x="Attribute", y="Parity gap", color="Stage", barmode="group", color_discrete_map={"Before": "#8396B7", "After": MINT})
        fig.update_yaxes(tickformat=".0%", range=[0, .35])
        fig.update_layout(title="Parity gap does not improve consistently")
        st.plotly_chart(plot_layout(fig, height=360), width="stretch")
    st.write("For region, mitigation reduces the demographic-parity gap from 28.9% to 7.7%, but accuracy falls from 64.0% to 50.8%—approximately chance.")

elif page == "Transparency":
    st.markdown('<div class="notice good"><strong>Transparency statement:</strong> this dashboard reports a validation artefact, not an approved customer decision system.</div>', unsafe_allow_html=True)
    left, right = st.columns([1.05, 1])
    with left:
        st.subheader("Known limitations")
        st.markdown(
            """
            - No churn outcome or account-closure date is present.
            - The executed target is balance-derived high-value status.
            - The data is a single 2015 snapshot with no behavioural history.
            - 1,141 synthetic rows were sampled independently and are not flagged.
            - Northern Ireland and two age bands are underpowered in the test set.
            - Metrics describe this extract, not UK bank customers generally.
            """
        )
    with right:
        st.subheader("Control status")
        controls = pd.DataFrame([
            ["Model status", "Withheld"],
            ["Decision use", "Prohibited"],
            ["Human approval", "Required"],
            ["Outreach", "Consent-gated"],
            ["Review cadence", "30 days if a future model is approved"],
        ], columns=["Control", "Status"])
        st.dataframe(controls, width="stretch", hide_index=True)

    st.subheader("Evidence required before any future release")
    st.markdown(
        """
        1. A signed-off churn definition and twelve-month account-closure outcome.
        2. Longitudinal product, service and transaction features collected under approved controls.
        3. A time-based holdout that represents the intended scoring population.
        4. Pre-agreed utility, calibration, fairness and privacy release gates.
        5. Human review, customer recourse and post-deployment monitoring procedures.
        """
    )
    with st.expander("Technical Q&A"):
        st.markdown(
            f"""
            **Why gradient boosting?** It had the highest cross-validated AUC ({RESULT['cv_best_auc']:.3f}), though all candidates were near chance.

            **Why not use the 0.50 threshold?** Scores are compressed below 0.50, so the primary operating point flags the top quarter of the book and matches the proxy prevalence.

            **Does a low PSI prove stability?** No. PSI is {SENSITIVITY['psi_train_vs_test']:.3f}, but the score distribution is flat; low drift does not create useful signal.

            **Can SHAP justify action?** No. SHAP explains the calculation, not causality, fairness or business value.
            """
        )

st.divider()
st.caption("Source: BAN6800 Module 4 validation artefacts · Okonkwo Jude Samson · Nexford University · 2026")
