"""Canadian mortgage amortization engine (semi-annual compounding) + shared helpers.

Canadian fixed-rate mortgages are quoted with semi-annual compounding even though
payments are made monthly. The effective monthly rate is therefore derived from the
semi-annual rate:

    i_monthly = (1 + r_semi_annual) ** (1/6) - 1

This convention is used throughout the project (see DATA_SOURCES.md). It reproduces
the documented 2026 renewal anchor: renewing $418,900 at 2.00% -> 4.34% over 20 years
raises the monthly payment by ~$488 (~+23%).
"""

from __future__ import annotations


def monthly_payment(principal: float, annual_rate_pct: float, amortization_years: float) -> float:
    """Fixed-rate monthly payment using Canadian semi-annual compounding.

    `annual_rate_pct` is a percentage (e.g. 4.34 == 4.34%). Division by 100
    happens inside this function so callers always pass display-percent values.
    """
    r_semi = annual_rate_pct / 100.0 / 2.0
    i = (1.0 + r_semi) ** (1.0 / 6.0) - 1.0
    n = int(round(amortization_years * 12))
    if i <= 0.0:
        return principal / n if n else 0.0
    return principal * i / (1.0 - (1.0 + i) ** (-n))


def payment_shock(principal: float, old_rate_pct: float, new_rate_pct: float,
                  amortization_years: float) -> tuple[float, float, float, float]:
    """Return (shock_$, shock_pct, old_payment, new_payment)."""
    p_old = monthly_payment(principal, old_rate_pct, amortization_years)
    p_new = monthly_payment(principal, new_rate_pct, amortization_years)
    shock = p_new - p_old
    pct = (shock / p_old * 100.0) if p_old else 0.0
    return shock, pct, p_old, p_new


def stress_grid(renewal_rates, balances, original_rate_pct: float = 2.0,
                amortization_years: float = 20.0):
    """Monthly payment-shock ($) matrix: rows = balances, cols = renewal rates."""
    rows = []
    for bal in balances:
        row = [round(payment_shock(float(bal), original_rate_pct, float(r),
                                   amortization_years)[0], 2) for r in renewal_rates]
        rows.append(row)
    return rows


def household_dsr(annual_mortgage_payment: float, income: float,
                  nonmort_dsr_pct: float = 6.80) -> float:
    """Household debt-service ratio = (mortgage + non-mortgage debt service) / income.

    `nonmort_dsr_pct` is the national non-mortgage DSR benchmark (StatCan Q2 2026),
    applied to the household's own income as a documented calibration.
    """
    if income <= 0:
        return float("inf")
    nonmort = nonmort_dsr_pct / 100.0 * income
    return (annual_mortgage_payment + nonmort) / income * 100.0


def format_cad(x: float) -> str:
    """Format CAD; negatives render as -$1,200 (never $-1,200)."""
    neg = x < 0
    s = f"${abs(x):,.0f}"
    return ("-" + s) if neg else s


def format_cad2(x: float) -> str:
    """Format CAD with cents; negatives render as -$1,200.00."""
    neg = x < 0
    s = f"${abs(x):,.2f}"
    return ("-" + s) if neg else s


def format_pct(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}%"
