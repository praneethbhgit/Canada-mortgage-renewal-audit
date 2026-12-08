"""Component 2 — Rate Transmission & Delinquency Lag Model.

statsmodels OLS on the calibrated panel: sensitivity (beta) of (a) household DSR and
(b) mortgage delinquency to lagged Bank of Canada policy-rate changes.

Data provenance (see DATA_SOURCES.md):
  - household_dsr_pct  -> REAL StatCan series (table 11-10-0065-01) through Q2 2026,
                          held at the latest actual thereafter (flagged in the CSV).
  - mortgage_delinquency_90dpd_pct -> CALIBRATED EMPIRICAL SIMULATION, anchored to the
                          documented 2026 benchmarks (CMHC/CBA/Equifax).
  - policy_rate_pct / go_canada_5yr_yield_pct -> BoC anchor path + calibrated yield.
Both regressors use a 4-quarter (12-month) lag to capture the documented 3-6 quarter
transmission lag.
"""

import os
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PANEL = os.path.join(ROOT, "data", "processed", "macro_rate_panel.csv")

LAG_MONTHS = 12  # 4 quarters


def fit_ols(y, x_cols):
    X = sm.add_constant(x_cols)
    return sm.OLS(y, X).fit()


def main():
    df = pd.read_csv(PANEL)
    df["date"] = pd.to_datetime(df["date"])
    df["policy_lag12"] = df["policy_rate_pct"].shift(LAG_MONTHS)
    df["goc5_lag12"] = df["go_canada_5yr_yield_pct"].shift(LAG_MONTHS)

    reg = df.dropna(subset=["policy_lag12"]).copy()

    m1 = fit_ols(reg["household_dsr_pct"], reg[["policy_lag12"]])
    m1b = fit_ols(reg["household_dsr_pct"], reg[["policy_lag12", "goc5_lag12"]])
    m2 = fit_ols(reg["mortgage_delinquency_90dpd_pct"], reg[["policy_lag12"]])

    print("=" * 72)
    print("COMPONENT 2 — RATE TRANSMISSION & DELINQUENCY LAG")
    print(f"Panel: {df['date'].min().date()} to {df['date'].max().date()}, "
          f"{len(reg)} obs after {LAG_MONTHS}-month lag")
    print("NOTE: DSR is REAL (StatCan); delinquency series is a CALIBRATED SIMULATION.")
    print("=" * 72)

    b1, p1 = m1.params["policy_lag12"], m1.pvalues["policy_lag12"]
    print(f"\n[Model 1] DSR ~ lagged policy rate (12-month lag)")
    print(f"  beta = {b1:.4f} DSR pts per +1 ppt policy rate")
    print(f"  p    = {p1:.3g}  {'(p < 0.001)' if p1 < 0.001 else ''}")
    print(f"  R^2  = {m1.rsquared:.3f}")

    b1b, p1b = m1b.params["policy_lag12"], m1b.pvalues["policy_lag12"]
    by = m1b.params["goc5_lag12"]
    print(f"\n[Model 1b] DSR ~ lagged policy rate + lagged 5-yr GoC yield")
    print(f"  beta(policy) = {b1b:.4f}   beta(5yr yield) = {by:.4f}")
    print(f"  p(policy)    = {p1b:.3g}   R^2 = {m1b.rsquared:.3f}")

    b2, p2 = m2.params["policy_lag12"], m2.pvalues["policy_lag12"]
    print(f"\n[Model 2] Delinquency ~ lagged policy rate (12-month lag)  [simulated panel]")
    print(f"  beta = {b2:.4f} delinquency pts per +1 ppt policy rate")
    print(f"  p    = {p2:.3g}  {'(p < 0.001)' if p2 < 0.001 else ''}")
    print(f"  R^2  = {m2.rsquared:.3f}")

    print("\nKPI cards:")
    print(f"  Estimated Rate Sensitivity (DSR):    {b1:.3f} pts / +1 ppt")
    print(f"  Estimated Rate Sensitivity (Delinq): {b2:.3f} pts / +1 ppt")
    print(f"  Lag Window:                          3-6 quarters (12-month lag used)")
    print(f"  Model Fit (R^2, DSR):                {m1.rsquared:.3f}")
    print(f"  Significance (DSR):                  {'p < 0.001' if p1 < 0.001 else f'p = {p1:.3f}'}")
    print("=" * 72)


if __name__ == "__main__":
    main()
