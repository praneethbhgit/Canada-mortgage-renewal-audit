"""Component 1 — The "Dilution Illusion" & Provincial Debt Audit.

The headline national DSR is an aggregate across all households, which dilutes
acute stress in the minority of borrowers renewing into higher rates. This script
computes (a) the national-vs-renewing-cohort DSR gap and (b) a provincial
mortgage-risk comparison, from the processed CSVs plus the documented 2026 anchors
(see DATA_SOURCES.md for citations).
"""

import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amortization import monthly_payment, format_cad  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "data", "processed")

# ---- Documented anchors (see DATA_SOURCES.md for citations) ----
NATIONAL_DSR = 14.52            # StatCan Q2 2026, table 11-10-0065-01
NATIONAL_MORTGAGE_DSR = 7.72    # StatCan Q2 2026 (mortgage component)
NONMORT_DSR = 6.80              # StatCan Q2 2026 (non-mortgage component)
MEDIAN_FAMILY_INCOME = 108_900.0  # StatCan Canadian Income Survey 2024 (families)
RENEWAL_RATE = 4.34             # best advertised insured 5-yr fixed, Nov 2026
PANDEMIC_RATE = 2.00            # representative pandemic-vintage contract rate
AMORTIZATION_YEARS = 20.0


def renewing_cohort_dsr(rep_balance: float = 418_900.0,
                        original_rate: float = PANDEMIC_RATE,
                        renewal_rate: float = RENEWAL_RATE,
                        income: float = MEDIAN_FAMILY_INCOME):
    """DSR of a representative renewing borrower before/after the renewal shock."""
    old_p = monthly_payment(rep_balance, original_rate, AMORTIZATION_YEARS)
    new_p = monthly_payment(rep_balance, renewal_rate, AMORTIZATION_YEARS)
    nonmort = NONMORT_DSR / 100.0 * income
    dsr_old = (old_p * 12 + nonmort) / income * 100.0
    dsr_new = (new_p * 12 + nonmort) / income * 100.0
    return dsr_old, dsr_new, old_p, new_p


def main():
    prov = pd.read_csv(os.path.join(DATA, "provincial_mortgage_risk.csv"))
    coh = pd.read_csv(os.path.join(DATA, "renewal_cohorts.csv"))

    dsr_old, dsr_new, old_p, new_p = renewing_cohort_dsr()
    gap = dsr_new - NATIONAL_DSR

    print("=" * 72)
    print("COMPONENT 1 — THE DILUTION ILLUSION")
    print("=" * 72)
    print(f"National aggregate DSR (StatCan Q2 2026):  {NATIONAL_DSR:.2f}%")
    print(f"  - mortgage component {NATIONAL_MORTGAGE_DSR:.2f}%  |  non-mortgage {NONMORT_DSR:.2f}%")
    print()
    print(f"Representative renewing borrower (${418_900:,.0f}, {AMORTIZATION_YEARS:.0f}yr, "
          f"{PANDEMIC_RATE:.2f}% -> {RENEWAL_RATE:.2f}%):")
    print(f"  payment {format_cad(old_p)}/mo -> {format_cad(new_p)}/mo "
          f"(+{format_cad(new_p - old_p)}, {(new_p - old_p) / old_p * 100:.1f}%)")
    print(f"  household DSR {dsr_old:.2f}% -> {dsr_new:.2f}%  (+{dsr_new - dsr_old:.2f} pts)")
    print(f"  => {gap:.1f} percentage points ABOVE the national average DSR")
    print()
    print("Provincial risk comparison:")
    for _, r in prov.iterrows():
        print(f"  {r['market']:<28} bal {format_cad(r['avg_outstanding_balance_cad']):>12} | "
              f"shock {r['est_payment_shock_pct']:>5.1f}% | 60+dpd "
              f"{r['delinquency_60dpd_q2_2026_pct']:.2f}% "
              f"(YoY {r['delinquency_yoy_bps_change_q2_2026']:+d}bps) | {r['risk_trajectory']}")
    print()
    print("Renewal cohorts (shares estimated; payment shock model-computed):")
    for _, c in coh.iterrows():
        print(f"  {c['cohort']:<24} orig {c['original_rate_pct']:.2f}% -> "
              f"{c['renewal_rate_pct']:.2f}% (renew {int(c['renewal_year'])}) | "
              f"share ~{c['estimated_share_of_portfolio_pct']:.0f}% | "
              f"shock {c['est_payment_shock_pct']:>5.1f}% "
              f"({format_cad(c['est_payment_shock_cad_monthly'])}/mo)")
    print("=" * 72)


if __name__ == "__main__":
    main()
