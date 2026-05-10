# Appendix E — Code Repository, Reproducibility, and Algorithmic Excerpts

This appendix documents the open-source repository that contains the full optimisation code, source data, configuration files, and computed results underlying every figure in this report. The repository is intended to satisfy the brief's recommendation that "supporting data and coding scripts" be included where relevant, while keeping the main report free of low-level implementation detail.

---

## E.1 Repository

| Item | Detail |
|------|--------|
| **GitHub URL** | https://github.com/lucianw168/gsk-treasury-portfolio |
| **Visibility** | Public |
| **Primary language** | Python 3.10+ |
| **Optimisation library** | CVXPY (open-source convex optimisation modelling) |
| **License** | MIT (with Bank of England data attribution) |
| **Snapshot for this submission** | `main` branch as at 2026-05-10 |

The repository is self-contained: cloning it and executing one Python script regenerates every numerical result quoted in this report.

---

## E.2 Project Structure

```
gsk-treasury-portfolio/
│
├── README.md                                  # Project overview and run instructions
├── LICENSE                                    # MIT licence + BoE data attribution
│
├── treasury_optimizer.py                      # Main script — full optimisation pipeline
│
├── universe_master.csv                        # 23-asset eligible universe
├── constraint_matrix.csv                      # 31 constraints (hard / soft / target)
├── scenario_matrix.csv                        # 8 optimiser + 6 stress scenarios
│
├── data_OIS_daily_2026-03.xlsx                # Bank of England SONIA / OIS spot curve
├── data_GLC_Nominal_daily_2026-03.xlsx        # Bank of England UK gilt nominal curve
│
├── results_portfolio_weights.csv              # Optimal weights (CVaR + MinVar benchmark)
├── results_stress_tests.csv                   # ST-01 to ST-06 results
├── optimizer_run1_output.log                  # Console output from a clean run
│
├── GSK_Treasury_Portfolio_Board_Report.docx   # This report (final deliverable)
├── DELIVERABLE_Board_Report.md                # Markdown source of this report
│
└── DELIVERABLE_*.md                           # Working documentation:
                                                #   Company Pack and Rates Pack
                                                #   Asset Universe Pack
                                                #   Constraint Book
                                                #   Optimizer and Stress Design
```

The directory deliberately mirrors the structure of a real treasury operations folder: code, inputs, outputs, and documentation are co-located so any team member can audit the full pipeline without external dependencies.

---

## E.3 Reproducibility

### Prerequisites

- Python 3.10 or higher
- `numpy` and `cvxpy` (no other external packages required)

### Three commands to reproduce every number in this report

```bash
git clone https://github.com/lucianw168/gsk-treasury-portfolio.git
cd gsk-treasury-portfolio
pip install numpy cvxpy && python3 treasury_optimizer.py
```

### Expected output

The script completes in 5–15 seconds on a modern laptop and writes two files:

- `results_portfolio_weights.csv` — 23 rows (one per asset), columns include `cvar_weight_pct` and `minvar_weight_pct`
- `results_stress_tests.csv` — 6 rows (ST-01 to ST-06), columns include `portfolio_mtm_change_pct` and `all_constraints_pass`

Console output mirrors `optimizer_run1_output.log` and concludes with:

```
FINAL SUMMARY
  Portfolio Carry:    4.172%
  Portfolio Duration: 0.9991
  Portfolio WAM (Y):  1.0319
  CVaR 95%:          -1.0582%
  T+1 Liquidity:     72.52%

Stress Test Summary:
  ST-01  Parallel rates +100bp     -0.9990%   PASS
  ST-02  Parallel rates -100bp     +0.9992%   PASS
  ST-03  Bear steepener            -0.6116%   PASS
  ST-04  IG spread +100bp          -0.0436%   PASS
  ST-05  Combined adverse treasury -0.7929%   FAIL
  ST-06  Downgrade / fallen angel  -0.0000%   PASS

OPTIMISATION COMPLETE
```

---

## E.4 Key Algorithmic Excerpts

The full source is approximately 1,250 lines covering data loading, asset classification, return modelling, scenario construction, optimisation, benchmarking, and stress testing. Three excerpts are reproduced below to illustrate the core technical decisions; readers are referred to the repository for the complete implementation.

### E.4.1 CVaR Linear Programming Formulation

The Rockafellar–Uryasev linearisation of CVaR is the mathematical heart of the optimiser. An auxiliary variable `α` (which converges to the VaR threshold at optimum) and slack variables `z_s` (one per scenario) transform the non-smooth `CVaR` operator into a smooth linear programme with two inequality constraints per scenario.

```python
# Decision variables
w     = cp.Variable(n_assets, name="w")    # portfolio weights
alpha = cp.Variable(name="alpha")          # VaR threshold (auxiliary)
z     = cp.Variable(n_opt, name="z")       # per-scenario slack

# Portfolio loss under each optimiser scenario
port_losses = loss_matrix @ w              # shape (n_opt,)

# Rockafellar–Uryasev CVaR linearisation
cvar = alpha + (1.0 / (1.0 - CVAR_ALPHA)) * (prob_weights @ z)

# L2 concentration penalty (prevents corner solutions)
l2_penalty = LAMBDA_L2 * cp.sum_squares(w)

# Soft penalties for duration and fixed/floating bands
dur = mod_dur @ w
dur_penalty = MU_D * (cp.square(cp.pos(1.0 - dur))
                    + cp.square(cp.pos(dur - 1.5)))

# Total objective
objective = cp.Minimize(cvar + l2_penalty + dur_penalty
                        + fixed_pen + float_pen)

# Auxiliary CVaR constraints: z_s >= L_s(w) - alpha,  z_s >= 0
for s in range(n_opt):
    hard_constraints.append(z[s] >= port_losses[s] - alpha)
    hard_constraints.append(z[s] >= 0)

# Budget, long-only, and minimum carry
hard_constraints += [cp.sum(w) == 1.0,
                     w >= 0,
                     carry @ w >= C_MIN]
```

This formulation is convex and is solved to global optimality by CVXPY's default solver (ECOS or CLARABEL). The L2 concentration penalty `λ Σ w_i²` is the second-order regularisation term that prevents the optimiser from collapsing onto a single low-risk asset (as the unregularised MinVar benchmark does — see Section 7).

### E.4.2 Constraint Compliance Checker

After optimisation, every position is validated against the full Constraint Book. The checker returns a structured list `(constraint_id, value, limit, pass_flag)` that drives Tables 9, 10, and 14 of this report.

```python
def check_all_constraints(weights):
    results = []

    # Portfolio-level (PL series)
    p_carry = carry @ weights
    p_dur   = mod_dur @ weights
    p_wam   = ttm @ weights
    results.append(("PL: Carry >= 4%",
                    f"{p_carry*100:.3f}%", ">=4.00%",
                    p_carry >= C_MIN - 1e-6))
    results.append(("PL-05: Duration <= 1.75",
                    f"{p_dur:.4f}", "<=1.75",
                    p_dur <= DUR_HARD_MAX + 1e-6))
    results.append(("PL-06: WAM <= 2.5Y",
                    f"{p_wam:.4f}", "<=2.50",
                    p_wam <= WAM_HARD_MAX + 1e-6))

    # Liquidity (LQ series)
    t1_w = weights[t1_idx].sum()
    sm_w = weights[short_mat_idx].sum()
    results.append(("LQ-01: T+1 liquid >= 35%",
                    f"{t1_w*100:.2f}%", ">=35%",
                    t1_w >= 0.35 - 1e-6))
    results.append(("LQ-04: <=3M maturity >= 35%",
                    f"{sm_w*100:.2f}%", ">=35%",
                    sm_w >= 0.35 - 1e-6))

    # Concentration (CC-01 single corporate, CC-03 MMF provider,
    #                CC-04 supranational, CC-05 sector ex-exempt,
    #                CC-06 top-5 non-sovereign)
    for issuer, idxs in corporate_issuers.items():
        iw = weights[idxs].sum()
        results.append((f"CC-01 {issuer[:20]} <= 5%",
                        f"{iw*100:.2f}%", "<=5.00%",
                        iw <= 0.05 + 1e-6))

    # ... (additional checks for CC-03, CC-04, CC-05, CC-06,
    #      strategic allocation bands, and asset eligibility)

    return results
```

### E.4.3 Stress-Test Pipeline with Three-Layer Output

Each of the six stress scenarios is processed through an asset-level mark-to-market shock, aggregated into bucket-level losses, and rolled up to a portfolio total. ST-05 additionally simulates a forced 10% NAV liquidation with graduated market-impact costs (the table in Appendix A.4).

```python
for sc in stress_scenarios:
    # Layer 1: asset-level mark-to-market under the scenario
    asset_losses = np.array([
        compute_asset_loss(i, sc, HORIZON_DAYS, include_carry=False)
        for i in range(n_assets)
    ])

    # Layer 2: bucket-level aggregation
    for bname, bmask in [("Liquidity",    is_liquidity_bucket),
                         ("Core",         is_core_bucket),
                         ("Enhanced/ESG", is_enhanced_bucket)]:
        bidx = np.where(bmask)[0]
        bcontrib = (w_stress[bidx] * asset_losses[bidx]).sum()

    # Layer 3: portfolio total
    total_loss = (w_stress * asset_losses).sum()

    # ST-05 only: forced liquidation with graduated impact cost
    if sc["liq_draw"] > 0:
        post_shock_values = w_stress * (1 - asset_losses)
        # Sell most liquid first (T+0 MMFs, then T+1, then T+2)
        sell_order = np.argsort(settlement_days)
        for i in sell_order:
            impact_bp = market_impact_bp(i)        # 0bp MMF ... 17.5bp corp
            sell_amt  = min(post_shock_values[i], remaining_to_sell)
            proceeds  = sell_amt * (1 - impact_bp / 10_000)
            ...

    # Post-stress constraint compliance check (drives Decision 2)
    pass_all = all(r[3] for r in check_all_constraints(post_stress_w))
```

The post-stress compliance check is what surfaces the LQ-04 and SAA-COR breaches under ST-05 documented in Section 4, Decision 2 of this report. The breaches are structural consequences of the forced liquidation prioritising the most liquid assets — exactly the behaviour a treasury team would execute in a real cash-draw event.

---

## E.5 Repository Hygiene Notes

For the avoidance of doubt:

- All BASE_DIR paths in the optimiser are relative to the script location (`os.path.dirname(os.path.abspath(__file__))`), so the script runs unchanged on any machine after `git clone`.
- No personally identifiable information, credentials, or institutional infrastructure references are committed.
- The Bank of England `.xlsx` files are unmodified originals; any researcher wishing to verify them may re-download from https://www.bankofengland.co.uk/statistics/yield-curves and `diff` against the repository copies.
- All `__pycache__/`, IDE files, OS metadata (`.DS_Store`), and intermediate working artefacts are excluded via `.gitignore`.

*End of Appendix E.*
