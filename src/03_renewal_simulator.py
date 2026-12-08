"""Component 3 — Mortgage Renewal & Portfolio Stress-Test Engine.

Exact Canadian amortization (semi-annual compounding) + payment-shock, household-DSR
and lender expected-loss stress engine. `main()` runs the default dashboard scenario
and prints KPIs plus a lender expected-loss stress table.

LGD and market-income indices are documented calibration benchmarks (see DATA_SOURCES.md).
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from amortization import (monthly_payment, payment_shock, household_dsr,  # noqa: E402
                          format_cad)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# ---- Market income benchmarks (StatCan CIS 2024; documented calibration) ----
NATIONAL_FAMILY_INCOME = 108_900.0
MARKET_INCOME_INDEX = {
    "Ontario (GTHA)": 1.053,      # 79,500 / 75,500  (families+unattached median ratio)
    "B.C. (Vancouver)": 1.004,    # 75,800 / 75,500
    "Alberta (Calgary)": 1.130,   # 85,300 / 75,500
    "Quebec (Montreal)": 0.911,   # 68,800 / 75,500
    "National Average": 1.000,
}
NONMORT_DSR = 6.80
AMORTIZATION_YEARS = 20.0
LGD_PCT = 15.0  # illustrative loss-given-default benchmark (labeled estimate)


def market_income(market: str) -> float:
    return NATIONAL_FAMILY_INCOME * MARKET_INCOME_INDEX[market]


def scenario(balance: float, original_rate: float, renewal_rate: float,
             income_growth_pct: float, market: str) -> dict:
    old_p = monthly_payment(balance, original_rate, AMORTIZATION_YEARS)
    new_p = monthly_payment(balance, renewal_rate, AMORTIZATION_YEARS)
    shock = new_p - old_p
    shock_pct = shock / old_p * 100.0
    annual_hit = shock * 12.0
    # pro-forma income one year after renewal, grown at the selected annual rate
    income = market_income(market) * (1.0 + income_growth_pct / 100.0)
    dsr = household_dsr(new_p * 12.0, income, NONMORT_DSR)
    return dict(old_payment=old_p, new_payment=new_p, shock=shock, shock_pct=shock_pct,
                annual_cash_flow_hit=annual_hit, income=income, dsr=dsr)


def expected_loss(portfolio_balance: float, delinquency_rate_pct: float,
                  lgd_pct: float = LGD_PCT) -> float:
    """Expected loss = EAD * PD * LGD (illustrative; LGD is a labeled benchmark)."""
    return portfolio_balance * (delinquency_rate_pct / 100.0) * (lgd_pct / 100.0)


def main():
    res = scenario(balance=450_000.0, original_rate=2.00, renewal_rate=4.44,
                   income_growth_pct=2.1, market="National Average")
    print("=" * 72)
    print("COMPONENT 3 — RENEWAL STRESS-TEST (default scenario)")
    print("=" * 72)
    print(f"$450,000 balance, 2.00% -> 4.44%, {AMORTIZATION_YEARS:.0f}yr, "
          f"National Average, +2.1% income growth")
    print(f"  New monthly payment:      {format_cad(res['new_payment'])}")
    print(f"  Monthly payment shock:    +{format_cad(res['shock'])} ({res['shock_pct']:.1f}%)")
    print(f"  Annual cash-flow hit:     {format_cad(res['annual_cash_flow_hit'])}")
    print(f"  Pro-forma income:         {format_cad(res['income'])}")
    print(f"  Updated household DSR:    {res['dsr']:.2f}%")
    flag = ("GREEN (<32%)" if res['dsr'] < 32 else
            "AMBER (32-40%)" if res['dsr'] <= 40 else "RED (>40%)")
    print(f"  DSR stress flag:          {flag}")

    print("\nLender expected-loss stress test (illustrative; LGD = 15% benchmark):")
    portfolio = 1_000_000_000.0
    for label, pd_ in [("Baseline (CBA Sep 2026, 0.31%)", 0.31),
                       ("Ontario forecast (CMHC Jun 2027, 0.44%)", 0.44),
                       ("Historical peak (0.65%)", 0.65)]:
        print(f"  {label:<40} EL = {format_cad(expected_loss(portfolio, pd_))}")

    renewal_rates = np.round(np.arange(3.5, 6.51, 0.1), 2)
    balances = np.arange(250_000, 900_001, 50_000)
    shocks = [payment_shock(float(b), 2.00, float(r), AMORTIZATION_YEARS)[0]
              for b in balances for r in renewal_rates]
    print(f"\nStress grid: {len(balances)} balances x {len(renewal_rates)} rates; "
          f"monthly shock range {format_cad(min(shocks))} to {format_cad(max(shocks))}")
    print("=" * 72)


if __name__ == "__main__":
    main()
