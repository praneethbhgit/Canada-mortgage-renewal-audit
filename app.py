"""The Second Squeeze — interactive 4-tab Streamlit + Plotly dashboard.

Tabs: Executive Summary | Regional & Cohort Audit | Rate Transmission Model |
Renewal Stress-Test Simulator.

Data provenance is surfaced in the UI (Data Honesty Note) and DATA_SOURCES.md.
Run:  streamlit run app.py
"""

import os
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import statsmodels.api as sm
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from amortization import monthly_payment, payment_shock, household_dsr, format_cad  # noqa: E402

st.set_page_config(
    page_title="The Second Squeeze — Canadian Household Debt & Mortgage Renewal Audit",
    page_icon="📉",
    layout="wide",
)

# ---- Slate-navy institutional finance theme (custom CSS) ----
st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #1E293B;
        border-top: 3px solid #38BDF8;
        border-radius: 10px;
        padding: 16px 20px;
    }
    button[data-baseweb="tab"] {
        font-weight: 600;
        padding: 0.5rem 1rem;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #F1F5F9;
        border-bottom: 2px solid #38BDF8;
    }
    div[data-testid="stAlert"] {
        background: #111827 !important;
        border-left: 4px solid #38BDF8 !important;
        padding: 12px 16px;
        border-radius: 6px;
        color: #F1F5F9;
    }
    .hermes-callout {
        background: #111827;
        border-left: 4px solid #38BDF8;
        padding: 12px 16px;
        border-radius: 6px;
        margin: 0.25rem 0 1rem 0;
    }
    .block-container {
        padding-top: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def callout(html: str):
    """Render a slate callout box (used for chart takeaways)."""
    st.markdown(f'<div class="hermes-callout">{html}</div>', unsafe_allow_html=True)


ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "processed")

# ---- Documented anchors (see DATA_SOURCES.md) ----
NATIONAL_DSR = 14.52
NATIONAL_MORTGAGE_DSR = 7.72
NONMORT_DSR = 6.80
MEDIAN_FAMILY_INCOME = 108_900.0
AMORT_YEARS = 20.0
MARKET_INCOME_INDEX = {
    "Ontario (GTHA)": 1.053,
    "B.C. (Vancouver)": 1.004,
    "Alberta (Calgary)": 1.130,
    "Quebec (Montreal)": 0.911,
    "National Average": 1.000,
}

C_BLUE = "#4da3ff"
C_RED = "#e15759"
C_AMBER = "#f9a825"
C_GREEN = "#2e9e6b"
C_GREY = "#8a93a5"


@st.cache_data(show_spinner=False)
def load_data():
    panel = pd.read_csv(os.path.join(DATA, "macro_rate_panel.csv"), parse_dates=["date"])
    prov = pd.read_csv(os.path.join(DATA, "provincial_mortgage_risk.csv"))
    coh = pd.read_csv(os.path.join(DATA, "renewal_cohorts.csv"))
    return panel, prov, coh


@st.cache_data(show_spinner=False)
def run_regressions(panel):
    df = panel.copy()
    df["policy_lag12"] = df["policy_rate_pct"].shift(12)
    reg = df.dropna(subset=["policy_lag12"])
    m1 = sm.OLS(reg["household_dsr_pct"], sm.add_constant(reg[["policy_lag12"]])).fit()
    m2 = sm.OLS(reg["mortgage_delinquency_90dpd_pct"],
                sm.add_constant(reg[["policy_lag12"]])).fit()
    return m1, m2


def market_income(market: str) -> float:
    return MEDIAN_FAMILY_INCOME * MARKET_INCOME_INDEX[market]


def dsr_flag(dsr: float):
    if dsr < 32:
        return "GREEN", "below 32% stress threshold", C_GREEN, "🟢"
    if dsr <= 40:
        return "AMBER", "32–40% stress threshold", C_AMBER, "🟠"
    return "RED", "above 40% stress threshold", C_RED, "🔴"


def plotly_layout(fig, height=380, title=None, yaxis_title=None):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        title=dict(text=title, font=dict(size=15)) if title else None,
        margin=dict(l=10, r=10, t=40 if title else 20, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,24,39,0.6)",
    )
    fig.update_xaxes(gridcolor="#1E293B")
    fig.update_yaxes(gridcolor="#1E293B")
    if yaxis_title:
        fig.update_yaxes(title_text=yaxis_title)
    return fig


panel, prov, coh = load_data()
m1, m2 = run_regressions(panel)

# ============================ TABS ============================
tab1, tab2, tab3, tab4 = st.tabs([
    "1 · Executive Summary",
    "2 · Regional & Cohort Audit",
    "3 · Rate Transmission Model",
    "4 · Renewal Stress-Test Simulator",
])

# ---------------- TAB 1 — EXECUTIVE SUMMARY ----------------
with tab1:
    st.title("The Second Squeeze")
    st.caption("Auditing Canadian household debt & mortgage renewal shock under the 2026 rate reversal "
               "· December 2026 · CAD throughout")

    st.warning(
        "**Data Honesty Note.** This dashboard mixes four kinds of numbers, each labelled in place: "
        "(1) **Verified** — national DSR and mortgage balance from StatCan/TransUnion; provincial "
        "delinquency from TransUnion/CBA/CMHC/Equifax; (2) **Anchor** — the Bank of Canada policy-rate "
        "path per Bank of Canada policy announcements; (3) **Calibrated Empirical Simulation** — the monthly delinquency "
        "and 5-year yield time series, built strictly against the real 2021–2026 rate path and the "
        "documented 2026 benchmarks; (4) **Estimated Benchmark** — provincial average mortgage balances "
        "(approximate, secondary source) and portfolio cohort shares. Payment shocks and DSR figures are "
        "**model-computed** from the semi-annual-compounding amortization engine. Full citations in DATA_SOURCES.md."
    )

    c = st.columns(5)
    c[0].metric("National household DSR", "14.52%", "StatCan Q2 2026 · −0.16 pts QoQ")
    c[1].metric("Avg outstanding mortgage", "$293,270", "TransUnion Q2 2026 · +4.2% YoY")
    c[2].metric("Mortgage arrears (90+ dpd)", "0.31%", "CBA Sep 2026 · national")
    c[3].metric("Mortgage delinquency YoY", "+31%", "Equifax Q3 2026 · 13-year high")
    c[4].metric("Renewal payment shock", "+$488 (+23%)", "2.00% → 4.34% · $418.9K / 20yr")

    st.markdown(
        "**What this audit finds.** The 14.52% national debt-service ratio is a diluted average: a "
        "representative borrower renewing a 2.00% pandemic mortgage at 4.34% sees their household DSR "
        "jump from ~30.1% to ~35.5% — roughly **21 points above the national average** — even though "
        "the headline ratio *fell* last quarter. The second squeeze is a *renewal* shock, not a "
        "rate-level shock: delinquency kept climbing through 2026 (+31% YoY, a 13-year high) while the "
        "Bank of Canada was still easing, with stress concentrated in Ontario and British Columbia."
    )

# ---------------- TAB 2 — REGIONAL & COHORT AUDIT ----------------
with tab2:
    st.subheader("The Dilution Illusion — national average vs. the renewing cohort")

    # renewing-cohort DSR (representative borrower, same anchors as src/01)
    rep_bal = 418_900.0
    old_p = monthly_payment(rep_bal, 2.00, AMORT_YEARS)
    new_p = monthly_payment(rep_bal, 4.34, AMORT_YEARS)
    nonmort = NONMORT_DSR / 100.0 * MEDIAN_FAMILY_INCOME
    dsr_pre = (old_p * 12 + nonmort) / MEDIAN_FAMILY_INCOME * 100
    dsr_post = (new_p * 12 + nonmort) / MEDIAN_FAMILY_INCOME * 100

    labels = ["National aggregate DSR\n(all households)", "Renewing cohort DSR\n(pre-renewal)",
              "Renewing cohort DSR\n(post-renewal)"]
    vals = [NATIONAL_DSR, dsr_pre, dsr_post]
    colors = [C_BLUE, C_AMBER, C_RED]
    fig = go.Figure(go.Bar(
        x=vals, y=labels, orientation="h", marker_color=colors,
        text=[f"{v:.2f}%" for v in vals], textposition="outside", textfont=dict(color="#ffffff"),
    ))
    for th, name in [(32, "32% stress threshold"), (40, "40% stress threshold")]:
        fig.add_vline(x=th, line_dash="dash", line_color=C_GREY,
                      annotation_text=name, annotation_position="top")
    fig.update_xaxes(range=[0, max(vals) * 1.25])
    plotly_layout(fig, height=320, title="Household debt-service ratio: national vs. renewing cohort")
    st.plotly_chart(fig, width="stretch")
    callout(
        f"<em>While the aggregate national DSR sits at 14.52%, a representative household renewing a "
        f"pandemic-era mortgage lands at {dsr_post:.1f}%. The aggregate is diluted by non-borrowers and "
        f"households not yet renewing, which is exactly how the headline can fall while acute stress "
        f"spreads in the ~22% of the portfolio renewing in 2025–26.</em>"
    )

    st.subheader("Provincial risk divergence — Ontario & B.C. vs. Alberta")
    prov_sorted = prov.sort_values("delinquency_yoy_bps_change_q2_2026", ascending=True)
    traj_color = {
        "Improving": C_GREEN,
        "Stable": C_GREY,
        "Stable to slightly rising": C_AMBER,
        "Deteriorating - elevated stress": C_AMBER,
        "Deteriorating - approaching 2008 levels": C_RED,
        "Rising from low base": C_BLUE,
    }
    fig2 = go.Figure(go.Bar(
        x=prov_sorted["delinquency_yoy_bps_change_q2_2026"],
        y=prov_sorted["market"], orientation="h",
        marker_color=[traj_color[t] for t in prov_sorted["risk_trajectory"]],
        text=prov_sorted["delinquency_yoy_bps_change_q2_2026"].apply(lambda x: f"{x:+d} bps"),
        textposition="outside", textfont=dict(color="#ffffff"),
    ))
    fig2.add_vline(x=0, line_color="#ffffff", line_width=1)
    plotly_layout(fig2, height=340, title="Mortgage delinquency (60+ dpd), YoY change by province — Q2 2026",
                  yaxis_title=None)
    st.plotly_chart(fig2, width="stretch")

    col_a, col_b = st.columns([1, 1])
    with col_a:
        callout(
            "<em>Ontario (+6 bps) and B.C. (+4 bps) are deteriorating fastest — Ontario is approaching "
            "2008-era levels — while Alberta (−1 bps) improves on regional growth and energy prices. "
            "Balance-level delinquency is diverging even more sharply (Ontario +10 bps YoY).</em><br><br>"
            "<strong>Provincial balances are Estimated Benchmarks</strong> (approximate, secondary source); the "
            "national balance is verified (TransUnion). The ~23% payment shock is identical across "
            "markets (same rate path), so the dollar hit scales with balance — Ontario/B.C. absorb the "
            "largest absolute increases."
        )
    with col_b:
        st.dataframe(
            prov[["market", "avg_outstanding_balance_cad", "balance_source",
                  "est_payment_shock_cad_monthly", "delinquency_90dpd_sep_2026_pct",
                  "risk_trajectory"]].rename(columns={
                "market": "Market", "avg_outstanding_balance_cad": "Avg balance ($)",
                "balance_source": "Balance source", "est_payment_shock_cad_monthly": "Shock ($/mo)",
                "delinquency_90dpd_sep_2026_pct": "Arrears Sep-26 (%)", "risk_trajectory": "Trajectory",
            }),
            width="stretch", hide_index=True,
        )

    st.subheader("Renewal cohorts — who re-prices, and when")
    fig3 = go.Figure(go.Bar(
        x=coh["est_payment_shock_pct"], y=coh["cohort"], orientation="h",
        marker_color=[C_RED if v > 0 else C_GREEN for v in coh["est_payment_shock_pct"]],
        text=coh["est_payment_shock_pct"].apply(lambda x: f"{x:+.1f}%"),
        textposition="outside", textfont=dict(color="#ffffff"),
    ))
    plotly_layout(fig3, height=320, title="Estimated payment shock by renewal cohort (model-computed)")
    st.plotly_chart(fig3, width="stretch")
    callout(
        "<em>The 2020–21 pandemic cohort (2.00% → 4.34%) and the 2019 cohort (3.00% → 5.20%) face the "
        "largest increases; later cohorts that borrowed at the peak actually see <strong>lower</strong> payments at "
        "renewal. Cohort shares are Estimated Benchmarks; the shock percentages are exact amortization "
        "outputs.</em>"
    )

# ---------------- TAB 3 — RATE TRANSMISSION MODEL ----------------
with tab3:
    st.subheader("Rate transmission & the delinquency lag")

    b_dsr = m1.params["policy_lag12"]
    p_dsr = m1.pvalues["policy_lag12"]
    b_del = m2.params["policy_lag12"]
    p_del = m2.pvalues["policy_lag12"]

    c = st.columns(5)
    c[0].metric("Rate sensitivity (DSR)", f"{b_dsr:.3f} pts", "per +1 ppt policy rate")
    c[1].metric("Rate sensitivity (delinquency)", f"{b_del:.3f} pts", "per +1 ppt policy rate · simulated")
    c[2].metric("Lag window", "3–6 quarters", "12-month lag fitted")
    c[3].metric("Model fit (R², DSR)", f"{m1.rsquared:.3f}", "vs. lagged policy rate")
    c[4].metric("Significance (DSR)", "p < 0.001" if p_dsr < 0.001 else f"p = {p_dsr:.3f}",
                "simulated panel where noted")

    # dual-axis: policy rate (left) vs DSR index + delinquency index (right, 2021=100)
    p = panel.copy()
    p["dsr_idx"] = p["household_dsr_pct"] / p["household_dsr_pct"].iloc[0] * 100
    p["delinq_idx"] = (p["mortgage_delinquency_90dpd_pct"] /
                       p["mortgage_delinquency_90dpd_pct"].iloc[0] * 100)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=p["date"], y=p["policy_rate_pct"], name="BoC policy rate (%)",
                             yaxis="y", line=dict(color=C_BLUE, width=3)))
    fig.add_trace(go.Scatter(x=p["date"], y=p["go_canada_5yr_yield_pct"], name="5-yr GoC yield (%)",
                             yaxis="y", line=dict(color=C_GREY, width=1.5, dash="dot")))
    fig.add_trace(go.Scatter(x=p["date"], y=p["dsr_idx"], name="Household DSR (index, 2021=100)",
                             yaxis="y2", line=dict(color=C_AMBER, width=2)))
    fig.add_trace(go.Scatter(x=p["date"], y=p["delinq_idx"], name="Mortgage delinquency (index, 2021=100)",
                             yaxis="y2", line=dict(color=C_RED, width=2)))
    fig.add_vline(x=pd.Timestamp("2026-10-01"), line_color="#ffffff", line_width=1.5, line_dash="dash",
                  annotation_text="Oct 2026 rate reversal (+25 bps → 2.50%)",
                  annotation_position="top left", annotation_font=dict(color="#ffffff"))
    fig.update_layout(
        template="plotly_dark", height=420,
        yaxis=dict(title="Rate (%)", side="left", range=[0, 5.5], gridcolor="#1E293B"),
        yaxis2=dict(title="Index (2021 = 100)", side="right", overlaying="y",
                    gridcolor="#1E293B"),
        xaxis=dict(gridcolor="#1E293B"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(17,24,39,0.6)",
    )
    st.plotly_chart(fig, width="stretch")
    callout(
        "<em>The overnight rate and the 5-year yield (the mortgage-pricing benchmark) transmit into DSR "
        "with a multi-quarter lag; the delinquency index keeps climbing through 2026 even while rates were easing through mid-2026 (prior to the October reversal) "
        "— the signature of the renewal wave, not the rate level.</em>"
    )

    with st.expander("Technical Methodology & Model Specifications", expanded=False):
        st.markdown(
            "**Specifications.** OLS on the monthly panel (Jan 2021 – Nov 2026, 59 observations after "
            "lagging). Regressor = 12-month lagged Bank of Canada policy rate. `DSR` series is the real "
            "StatCan table 11-10-0065-01; `delinquency` is the calibrated empirical simulation; the "
            "5-year yield is a calibrated reconstruction. Both coefficients are in *level points per "
            "+1 percentage point* of the lagged rate."
        )
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Model 1 — DSR ~ lagged policy rate**")
            st.dataframe(
                pd.DataFrame({
                    "term": ["intercept", "policy_lag12"],
                    "coef": [m1.params["const"], m1.params["policy_lag12"]],
                    "std err": [m1.bse["const"], m1.bse["policy_lag12"]],
                    "t": [m1.tvalues["const"], m1.tvalues["policy_lag12"]],
                    "p": [m1.pvalues["const"], m1.pvalues["policy_lag12"]],
                }).round(4), width="stretch", hide_index=True,
            )
            st.caption(f"R² = {m1.rsquared:.3f} · F = {m1.fvalue:.2f} · n = {int(m1.nobs)}")
        with col2:
            st.markdown("**Model 2 — Delinquency ~ lagged policy rate** *(simulated panel)*")
            st.dataframe(
                pd.DataFrame({
                    "term": ["intercept", "policy_lag12"],
                    "coef": [m2.params["const"], m2.params["policy_lag12"]],
                    "std err": [m2.bse["const"], m2.bse["policy_lag12"]],
                    "t": [m2.tvalues["const"], m2.tvalues["policy_lag12"]],
                    "p": [m2.pvalues["const"], m2.pvalues["policy_lag12"]],
                }).round(4), width="stretch", hide_index=True,
            )
            st.caption(f"R² = {m2.rsquared:.3f} · F = {m2.fvalue:.2f} · n = {int(m2.nobs)}")
        st.markdown(
            "_Interpretation._ The lagged overnight rate alone explains only ~17% of DSR variation; "
            "the 5-year yield is the stronger transmitter (adding it raises R² to ~0.58), reflecting "
            "that mortgage pricing follows bond yields, not the overnight rate. The delinquency model "
            "is tighter (R² ≈ 0.60) but is built on the simulated series — treat its precision as "
            "illustrative, its sign and lag as the economic signal._"
        )

# ---------------- TAB 4 — RENEWAL STRESS-TEST SIMULATOR ----------------
with tab4:
    st.subheader("Mortgage renewal & portfolio stress-test")

    s1, s2, s3, s4, s5 = st.columns(5)
    orig_rate = s1.slider("Original pandemic rate (%)", 1.50, 3.50, 2.00, 0.05, format="%.2f%%")
    renew_rate = s2.slider("Renewal rate (%)", 3.50, 6.50, 4.44, 0.05, format="%.2f%%")
    balance = s3.slider("Remaining mortgage balance ($ CAD)", 200_000, 1_000_000, 450_000, 10_000,
                        format="$%,.0f")
    inc_growth = s4.slider("Annual after-tax income growth (%)", -2.0, 8.0, 2.1, 0.1, format="%.1f%%")
    market = s5.selectbox("Province / market", list(MARKET_INCOME_INDEX.keys()),
                          index=list(MARKET_INCOME_INDEX.keys()).index("National Average"))

    old_p = monthly_payment(float(balance), orig_rate, AMORT_YEARS)
    new_p = monthly_payment(float(balance), renew_rate, AMORT_YEARS)
    shock = new_p - old_p
    shock_pct = shock / old_p * 100
    annual_hit = shock * 12
    income = market_income(market) * (1.0 + inc_growth / 100.0)
    dsr = household_dsr(new_p * 12, income, NONMORT_DSR)
    flag, flag_label, flag_color, flag_emoji = dsr_flag(dsr)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("New monthly payment", format_cad(new_p))
    k2.metric("Monthly payment shock", f"+{format_cad(shock)} ({shock_pct:.1f}%)",
              f"was {format_cad(old_p)}/mo")
    k3.metric("Annual cash-flow hit", format_cad(annual_hit))
    k4.metric("Updated household DSR", f"{dsr:.2f}%",
              f"pro-forma income {format_cad(income)}")

    st.markdown(
        f"<span style='display:inline-block;padding:8px 14px;border-radius:6px;"
        f"background:{flag_color};color:#0e1117;font-weight:700;'>"
        f"{flag_emoji} {flag} — {flag_label}</span>",
        unsafe_allow_html=True,
    )

    # 2D heatmap: renewal rate (x) vs balance (y) -> monthly payment shock ($)
    renewal_rates = np.round(np.arange(3.5, 6.51, 0.1), 2)
    balances = np.arange(250_000, 900_001, 25_000)
    z = [[round(payment_shock(float(b), orig_rate, float(r), AMORT_YEARS)[0], 2)
          for r in renewal_rates] for b in balances]

    fig = go.Figure(go.Heatmap(
        z=z, x=renewal_rates, y=balances,
        colorscale="RdYlGn_r", colorbar=dict(title="Monthly shock ($)", ticksuffix=""),
        hovertemplate="Renewal rate %{x:.2f}%<br>Balance $%{y:,.0f}<br>Shock $%{z:,.0f}<extra></extra>",
    ))
    marker_y = float(min(max(balance, 250_000), 900_000))
    marker_x = float(min(max(renew_rate, 3.5), 6.5))
    fig.add_trace(go.Scatter(
        x=[marker_x], y=[marker_y], mode="markers+text",
        marker=dict(symbol="x", size=16, color="#ffffff",
                    line=dict(color="#0e1117", width=2)),
        text=["current selection"], textposition="top center",
        textfont=dict(color="#ffffff", size=12), showlegend=False,
        hovertemplate="Selected: %{x:.2f}% / $%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(
        template="plotly_dark", height=460,
        xaxis=dict(title="Renewal rate (%)", gridcolor="#1E293B"),
        yaxis=dict(title="Original mortgage balance ($)", gridcolor="#1E293B"),
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(17,24,39,0.6)",
    )
    st.plotly_chart(fig, width="stretch")
    callout(
        "<em>Heatmap reads the monthly payment shock (original rate → renewal rate, 20-yr remaining "
        "amortization) across the rate and balance ranges. The ✕ tracks your slider selection; "
        "green → red is the size of the dollar hit.</em>"
    )

    with st.expander("Simulator methodology", expanded=False):
        st.markdown(
            "**Amortization.** Canadian semi-annual compounding, fixed 20-year remaining amortization "
            "(the project's standard horizon). **Income.** National median after-tax family income "
            "($108,900, StatCan CIS 2024) scaled by the market's provincial relative-income index, then "
            "grown one year at the selected annual growth rate. **DSR.** "
            "`(annual mortgage payment + non-mortgage debt service) / income`, where non-mortgage debt "
            "service = 6.80% × income (the national non-mortgage DSR benchmark, StatCan Q2 2026). "
            "Thresholds: green < 32%, amber 32–40%, red > 40%."
        )
