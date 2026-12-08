# The Second Squeeze

**Auditing Canadian Household Debt & Mortgage Renewal Shock Under the 2026 Rate Reversal**

A portfolio-ready data-science project: verified December-2026 Canadian macro anchors →
processed panel data → econometric rate-transmission model → interactive amortization &
portfolio stress-test, delivered as a 4-tab Streamlit + Plotly dashboard.

---

## Executive summary

Canada's headline household debt-service ratio (DSR) **fell** to 14.52% in Q2 2026
(−0.16 pts), a number that reads like relief. It is not. The ratio only fell because
disposable income rose 2.1% while obligated debt payments still rose 1.0% — and it is an
**aggregate that dilutes acute stress** in the minority of borrowers renewing into higher
rates.

Our audit computes the gap the headline hides:

- **The dilution illusion.** A representative borrower renewing a 2.00% pandemic mortgage
  at 4.34% (best advertised insured 5-year fixed) sees their monthly payment rise
  **+$488 (+23.0%)** on a $418,900 balance over 20 years — reproduced exactly by our
  semi-annual-compounding engine. That household's DSR jumps from **30.1% to 35.5%**, about
  **21 points above the national average**.
- **The second squeeze is a renewal shock, not a rate-level shock.** Mortgage delinquency
  rose **+31% YoY** to a 13-year high (Equifax Q3 2026) *while the Bank of Canada was still
  easing* — and kept climbing after the **Oct 28, 2026 reversal (+25 bps → 2.50%)**.
- **Regional divergence.** Stress is concentrated in Ontario (+6 bps 60+ DPD YoY, balance-level
  +10 bps, approaching 2008 levels per CMHC) and British Columbia (+4 bps), while Alberta
  (−1 bps) improves on energy prices and regional growth.
- **Rate transmission.** OLS on the calibrated panel estimates a DSR sensitivity of
  **+0.081 pts per +1 ppt** of the (12-month lagged) policy rate (p = 0.001) and a delinquency
  sensitivity of **+0.021 pts per +1 ppt** (p < 0.001, simulated panel). The 5-year yield —
  the mortgage-pricing benchmark — is the stronger transmitter (R² 0.17 → 0.58 when added).
- **Default stress-test.** $450,000 renewing at 4.44% → **+$548/mo (+24.1%)**, an annual
  cash-flow hit of **$6,574**, lifting the household DSR to **37.3% — AMBER** (32–40%).

**Bottom line:** the aggregate DSR is a lagging, diluted comfort metric. The 2026 rate
reversal lands on a portfolio in which ~20% of mortgages renew in 2025–26 with payment jumps
of 20–40%+, and the acute stress is regional (Ontario/B.C.) — exactly where the aggregate
looks most benign.

## Data honesty

Four kinds of numbers, each labelled in the CSVs, the dashboard, and `DATA_SOURCES.md`:

| Label | Examples in this project |
|---|---|
| **Verified** | National DSR 14.52% & mortgage DSR 7.72% (StatCan 11-10-0065-01); avg balance $293,270 (TransUnion Q2 2026); provincial delinquency (TransUnion/CBA/CMHC/Equifax) |
| **Anchor** | BoC policy-rate path, CPI, 5-yr yield, CIBC renewal-shock estimates (project brief) |
| **Calibrated Empirical Simulation** | Monthly delinquency & 5-yr yield time series, pinned to the real anchors |
| **Estimated Benchmark** | Provincial average balances (approximate, secondary source); cohort shares; LGD 15% |

No real-world figure was invented to fill a gap: anything not verifiable is explicitly
tagged in both the CSV (`*_source` / `balance_source` columns) and the dashboard UI.

## Repository structure

```
canada-mortgage-renewal-audit/
├── data/processed/
│   ├── macro_rate_panel.csv          # monthly 2021-01 → 2026-11: policy rate, 5-yr yield, DSR, delinquency
│   ├── provincial_mortgage_risk.csv  # balance / shock / delinquency by province
│   └── renewal_cohorts.csv           # vintage → renewal-rate → payment shock by cohort
├── src/
│   ├── amortization.py               # shared engine: semi-annual-compounding payments, DSR, stress grid
│   ├── 01_debt_audit.py              # Component 1 — dilution illusion + provincial audit
│   ├── 02_rate_transmission.py       # Component 2 — statsmodels OLS lag model
│   └── 03_renewal_simulator.py       # Component 3 — amortization + DSR + lender expected-loss engine
├── app.py                            # 4-tab Streamlit + Plotly dashboard
├── DATA_SOURCES.md                   # full citation ledger
├── requirements.txt
└── README.md
```

## Running it

```bash
pip install -r requirements.txt

# Component scripts (standalone, print findings)
python src/01_debt_audit.py
python src/02_rate_transmission.py
python src/03_renewal_simulator.py

# Dashboard
streamlit run app.py
```

All three scripts and `app.py` have been executed and verified: zero runtime errors, zero
tracebacks, zero deprecation warnings (tested against Python 3.14, streamlit 1.68,
statsmodels 0.15).

## Methodology (the three components)

**1 — The "Dilution Illusion" & Provincial Debt Audit.** National aggregate DSR (14.52%)
vs. a representative renewing borrower's DSR, computed from the amortization engine plus the
documented non-mortgage DSR benchmark (6.80%) on median family income ($108,900, StatCan CIS
2024). Provincial comparison across Ontario (GTHA), B.C., Quebec, Alberta and Atlantic
Canada on balance, payment shock and delinquency trajectory.

**2 — Rate Transmission & Delinquency Lag.** `statsmodels` OLS of DSR and delinquency on a
12-month-lagged policy rate (3–6 quarter lag), on the calibrated monthly panel (real DSR,
simulated delinquency). Plain-English KPI cards (sensitivity, lag window, R², significance);
full model tables in the dashboard's expander.

**3 — Renewal & Portfolio Stress-Test.** Exact Canadian semi-annual-compounding amortization,
interactive sliders (pandemic rate, renewal rate, balance, income growth, market), KPI cards
(payment, shock, cash-flow hit, DSR with green/amber/red flag), a renewal-rate × balance
stress heatmap with a live ✕ marker, and a lender expected-loss table (EAD × PD × LGD).

## Dashboard (4 tabs)

1. **Executive Summary** — KPI cards + the Data Honesty Note.
2. **Regional & Cohort Audit** — dilution-illusion dumbbell, provincial divergence, cohort shocks.
3. **Rate Transmission Model** — dual-axis policy-rate/DSR/delinquency chart, KPI cards, model specs.
4. **Renewal Stress-Test Simulator** — sliders, KPI cards, DSR flag, 2D heatmap with live marker.

## Notes & limitations

- The delinquency and 5-year-yield monthly series are **calibrated simulations** pinned to
  real 2026 benchmarks; their levels are illustrative, their sign/lag are the economic signal.
- Provincial mortgage balances are **approximate** (secondary source); the national balance is verified.
- DSR is an aggregate household-sector ratio; the "renewing cohort DSR" is a model illustration
  on median family income, not a surveyed cohort statistic.
