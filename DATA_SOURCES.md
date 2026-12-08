# DATA_SOURCES.md

Provenance ledger for **"The Second Squeeze: Auditing Canadian Household Debt &
Mortgage Renewal Shock Under the 2026 Rate Reversal."**

Every number in this project carries one of four provenance labels, and the same
label appears in the dashboard UI and in the CSVs where relevant:

| Label | Meaning |
|---|---|
| **Verified** | Fetched from a primary/authoritative source during the build; exact URL below. |
| **Anchor** | A December-2026 figure supplied as a verified baseline in the project brief; attributed to its institution, no URL retrieved. |
| **Calibrated Empirical Simulation** | A reconstructed time series pinned to real anchors and the documented 2021–2026 rate path; method documented below. |
| **Estimated Benchmark** | An approximate/representative figure from a secondary source, or a modelling assumption; explicitly labelled. |

## 1. Verified sources (retrieved during the build)

| # | Source | What it supplied | URL |
|---|---|---|---|
| 1 | Statistics Canada, Table 11-10-0065-01 (Household sector, selected indicators) | National DSR **14.52%** (Q2 2026); mortgage DSR **7.72%**; non-mortgage DSR **6.80%**; full quarterly DSR series 2021 Q1 – 2026 Q2; income/debt-payment levels | https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1110006501 |
| 2 | Statistics Canada, *The Daily*, National balance sheet Q2 2026 | DSR 14.52% (−0.16 pts QoQ; payments +1.0% vs income +2.1%); DSR peaked 15.17% in Q1 2023 | https://www150.statcan.gc.ca/n1/daily-quotidien/260911/dq260911a-eng.htm |
| 3 | Statistics Canada, Canadian Income Survey 2024 | Median after-tax income: families **$108,900**; families+unattached $75,500; provincial medians (ON $79,500, BC $75,800, AB $85,300, QC $68,800) | https://www150.statcan.gc.ca/n1/daily-quotidien/260429/dq260429a-eng.htm |
| 4 | TransUnion, Q2 2026 Credit Industry Insights Report | Average outstanding mortgage balance **$293,270** (+4.2% YoY); provincial 60+ DPD delinquency (account-level): Canada 0.29%, ON 0.32% (+6 bps YoY), BC 0.27% (+4), AB 0.31% (−1), QC 0.22% (0); balance-level ON +10 bps | https://newsroom.transunion.ca/canadian-consumer-debt-reaches-record-264-trillion-as-financial-realities-differ-across-households/ |
| 5 | Canadian Bankers Association, mortgage arrears by province (via Canadian Mortgage Trends) | National 90+ day arrears **0.31%** (Sep 2026); ON 0.36%, SK 0.45%, MB 0.35%, Atlantic 0.31%, AB 0.29%, BC 0.28%, QC 0.19% | https://www.canadianmortgagetrends.com/newsdesk/2026/11/28/mortgage-arrears-stay-low-but-vary-sharply-by-province/ |
| 6 | Canadian Bankers Association, July 2026 provincial arrears (via Pekoe) | Ontario overtook Alberta in Oct 2025; ON 0.20%→0.34% (Apr 2025 → Jul 2026) | https://pekoe.ca/ask-a-broker/mortgage-arrears-canada |
| 7 | Equifax Canada, Q3 2026 Market Pulse | 90+ day mortgage delinquency **+31% YoY**; 13-year high; ~1 in 4 mortgage holders at risk from the first hike since 2023 | https://www.equifax.ca/about-equifax/newsroom/-/intlpress/rising-interest-rates-could-put-nearly-1-in-4-mortgage-holders-at-risk-of-added-financial-stress-as-mortgage-delinquencies-reach-13-year-high |
| 8 | CMHC, Residential Mortgage Industry Report, Fall 2026 (via OpenDataCanada / Valery) | Stress concentrated in Ontario (GTHA & Southwestern ON, approaching 2008 levels) and BC; Alberta improving; CMHC forecast ON 0.33% (Jun 2026) → 0.44% (Jun 2027); CMHC/Equifax national 0.25% (Q2 2026, +3 bps) | https://opendatacanada.ca/articles/mortgage-arrears-canada-ontario-cities-2026 · https://valery.ca/research/canada-mortgage-delinquency-cmhc-fall-2026 |
| 9 | WealthNorth, "Canadian Mortgage Debt Statistics" | **Approximate** provincial average outstanding balances: BC ~$380,000, ON ~$350,000, AB ~$260,000, QC ~$210,000, NS ~$195,000, NB ~$160,000 | https://wealthnorth.ca/mortgages/housing-market/canadian-mortgage-debt-statistics |
| 10 | TransUnion Q3 2026 (via Canadian Mortgage Trends) | Average mortgage balance per consumer $401,509 (Sep 2026) — noted as a newer reading, not used as the model anchor | https://www.canadianmortgagetrends.com/2026/11/average-canadian-mortgage-balance-tops-400000/ |

## 2. Project-brief anchors (supplied as verified; institution-attributed)

| Anchor | Value | Institution |
|---|---|---|
| BoC policy-rate path | 0.25% (2020–early 2022) → 5.00% (Jun 2023 peak) → 2.25% (Oct 2025 trough, held to Sep 2026) → **2.50% (Oct 28, 2026 reversal)**; 91% priced probability of +25 bps to 2.75% at the Dec 9, 2026 decision | Bank of Canada |
| Headline CPI | 3.1% YoY (Oct 2026); 2.0% ex-energy; trim/median core 1.9% | Statistics Canada |
| 5-yr GoC yield | ~3.40%–3.58% (Oct–Nov 2026) | Bank of Canada / market data |
| Best advertised rates | Insured 5-yr fixed ~4.34%–4.44% (Nov 2026); insured 5-yr variable ~3.65% | rate aggregators (as cited in brief) |
| Renewal shock | CIBC Economics (Oct 2026): 5%–6% of the portfolio saw payments jump >40% in 2026; renewing 2.00% → 4.34% = **+23% (+$488/mo on a $418.9K balance over 20 yrs)** | CIBC Economics |
| Variable-rate sensitivity | +$14–$15/mo per $100,000 per +25 bps | as cited in brief |

The monthly policy-rate panel in `macro_rate_panel.csv` uses the **anchor** endpoints
above and aligns intermediate changes to the Bank of Canada's eight fixed decision
dates; it is an anchor reconstruction, not a tick-by-tick quote.

## 3. Calibrated / estimated series (method)

- **Mortgage delinquency 90+ DPD monthly series (`macro_rate_panel.csv`)** — *Calibrated
  Empirical Simulation.* Constructed as
  `delinquency = 0.150 + 0.020 × policy_rate(lagged 12m) + renewal_ramp(t)`, where the
  renewal ramp is a piecewise-linear wave rising from 0 (mid-2024) to 0.125 (Nov 2026).
  Pinned to the real benchmarks: ~0.15% (2021), ~0.24% (end 2023), 0.25% (CMHC Q2 2026),
  0.31% (CBA Sep 2026), 0.32% (Equifax Q3 2026, 13-year high). The ramp term encodes the
  "second squeeze": delinquency keeps climbing in 2025–26 as the renewal wave crests even
  while the policy rate is easing.
- **5-year GoC yield monthly series** — *Calibrated reconstruction* (piecewise-linear
  between anchor points: ~0.40% early 2021, ~4.40% Oct 2023, ~3.40–3.58% Oct–Nov 2026).
- **Provincial average mortgage balances** — *Estimated Benchmark* (secondary source #9,
  approximate; the national figure is verified #4).
- **Renewal-cohort portfolio shares** — *Estimated Benchmark* (illustrative split summing
  to 100%; not sourced to a single publication).
- **Market income indices** — computed from the StatCan CIS 2024 provincial medians
  relative to the national median (#3), applied to the national median family income.
- **LGD = 15%** (lender expected-loss engine) — *Estimated Benchmark*, illustrative.

## 4. Model computations (deterministic, no external source required)

- All payment figures, payment-shock percentages and DSR outputs are computed from the
  semi-annual-compounding amortization engine in `src/amortization.py` using the anchors
  above. The engine reproduces the documented +$488 (+23.0%) anchor exactly.
- Regression coefficients (`src/02_rate_transmission.py`) are fitted on the processed panel.
