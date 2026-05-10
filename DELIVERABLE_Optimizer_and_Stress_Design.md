# IFTE0005 Treasury Portfolio — Deliverable: Optimizer & Stress Test Design

**Status:** Phase 2 deliverable
**Date compiled:** 2026-03-21
**Company:** GSK plc

---

## 1. Optimization Framework Selection

### 1.1 Primary Optimizer: Scenario-Based Robust Mean-CVaR

#### Formal Specification

The optimizer solves the following problem over a discrete set of scenarios:

$$\min_{w} \; \text{CVaR}_{95}\!\bigl(L(w)\bigr) \;+\; \lambda \sum_{i} w_i^{2}$$

Subject to:

| Constraint | Expression |
|-----------|------------|
| All Constraint Book rules PL-01 through AE-04 | (see Section 1.1.1 below) |
| Full investment | $\sum_i w_i = 1$ |
| Minimum carry floor | $\sum_i w_i \cdot c_i \;\geq\; c_{\min}$ |
| Long-only | $w_i \geq 0 \;\;\forall\, i$ |

Where:

| Symbol | Definition |
|--------|-----------|
| $w$ | Vector of portfolio weights (one per eligible asset) |
| $L(w)$ | Portfolio loss under a given scenario (positive = money lost) |
| $c_i$ | Total carry + roll-down return for asset $i$ (see Section 2) |
| $c_{\min}$ | Minimum acceptable portfolio carry; calibrated at **4.00%**, set ~25bp above Bank Rate (3.75%) to ensure the portfolio delivers meaningful carry above overnight rates while remaining achievable within risk constraints |
| $\lambda$ | L2 concentration penalty coefficient; starting value **0.02**, tunable in the range 0.01--0.05 |

The L2 penalty $\lambda \sum_i w_i^2$ discourages the optimizer from concentrating weight in a small number of names. Without it, CVaR minimisation can produce corner solutions that pile into a single "safest" asset, which is undesirable from an operational and counterparty-risk perspective.

#### 1.1.1 Hard Constraints from the Constraint Book

The following constraints are enforced as **hard feasibility conditions** (binding inequalities/equalities in the solver). Any candidate portfolio that violates a hard constraint is infeasible and rejected.

| Constraint Book ID | Constraint | Optimizer Implementation |
|--------------------|-----------|--------------------------|
| PL-01, PL-02 | Long-only, no leverage | $w_i \geq 0$, $\sum w_i = 1$ |
| PL-04, AE-04 | GBP-only, no FX risk | Asset universe restricted to GBP-denominated instruments |
| PL-05 | Portfolio modified duration ≤ 1.75 (hard max) | $\sum_i w_i \cdot D_{\text{mod},i} \leq 1.75$ |
| PL-05 | Duration target 1.0–1.5 | Soft band enforced via quadratic penalty if outside range (see below); hard cap at 1.75 only |
| PL-06 | WAM ≤ 2.5 years | $\sum_i w_i \cdot \text{maturity}_i \leq 2.5$ |
| PL-07 | No >5Y residual maturity | Enforced by asset universe construction (no >5Y assets in pool) |
| PL-08 | Weighted-average rating ≥ A | $\sum_i w_i \cdot \text{rating}_i \leq \text{A threshold}$ (numeric scale: AAA=1, AA+=2, ..., A=6) |
| PL-09 | No below-BBB+ exposure | Enforced by asset universe construction (no below-BBB+ in pool) |
| PL-10 | BBB-rated holdings ≤ 7.5% | $\sum_{i \in \text{BBB}} w_i \leq 0.075$ |
| PL-11 | Non-government credit ≤ 30% | $\sum_{i \in \text{non-govt}} w_i \leq 0.30$ |
| PL-12 | Enhanced/ESG bucket ≤ 20% | $\sum_{i \in \text{Enhanced}} w_i \leq 0.20$ |
| LQ-01 | T+1 liquidity ≥ 35% | $\sum_{i:\, \text{settle} \leq 1} w_i \geq 0.35$ |
| LQ-02 | 7-day liquidity ≥ 50% | $\sum_{i:\, \text{settle} \leq 7} w_i \geq 0.50$ |
| LQ-03 | 30-day liquidity ≥ 80% | $\sum_{i:\, \text{settle} \leq 30} w_i \geq 0.80$ |
| LQ-04 | ≤3M residual maturity ≥ 35% | $\sum_{i:\, \text{mat} \leq 0.25Y} w_i \geq 0.35$ |
| CC-01 | Single corporate issuer ≤ 5% | $w_i \leq 0.05$ for each corporate issuer $i$ |
| CC-02 | Single banking group ≤ 5% | $\sum_{j \in \text{bank}_k} w_j \leq 0.05$ for each banking group $k$ |
| CC-03 | Single MMF provider ≤ 12% | $w_i \leq 0.12$ for each MMF $i$ |
| CC-04 | Non-UK sovereign/supranational ≤ 15% | $\sum_{j \in \text{issuer}_k} w_j \leq 0.15$ for each non-UK sovereign/supra $k$. **UK sovereign (HM Treasury) is exempt** — constrained only by SAA, duration, WAM, and liquidity limits. |
| CC-05 | Sector exposure ≤ 15% | $\sum_{j \in \text{sector}_s} w_j \leq 0.15$ for each sector $s$ (excl. sovereign) |
| CC-06 | Top 5 non-sovereign combined ≤ 20% | $\text{sum of 5 largest non-sovereign weights} \leq 0.20$ |
| SAA | Bucket allocation bands | Liquidity 40–50%, Core 35–45%, Enhanced 10–20% |

#### Soft Constraints (penalty-based, not feasibility)

The following are implemented as **quadratic penalties** added to the objective function, not as hard feasibility constraints. The optimizer may produce solutions outside these bands if doing so materially improves CVaR or carry, but deviations are penalised.

| Constraint Book ID | Constraint | Optimizer Implementation |
|--------------------|-----------|--------------------------|
| PL-05 (target band) | Duration target 1.0–1.5 | $\mu_D \cdot \max(0,\, 1.0 - D_p)^2 + \mu_D \cdot \max(0,\, D_p - 1.5)^2$ where $D_p = \sum_i w_i D_i$; suggested $\mu_D = 5.0$ |
| PL-13 | Fixed-rate exposure 55%–70% | $\mu_F \cdot \max(0,\, 0.55 - F)^2 + \mu_F \cdot \max(0,\, F - 0.70)^2$ where $F = \sum_{i \in \text{fixed}} w_i$; suggested $\mu_F = 2.0$ |
| PL-14 | Floating-rate exposure 30%–45% | $\mu_{FL} \cdot \max(0,\, 0.30 - FL)^2 + \mu_{FL} \cdot \max(0,\, FL - 0.45)^2$ where $FL = \sum_{i \in \text{float}} w_i$; suggested $\mu_{FL} = 2.0$ |

> **Post-solution monitoring:** After the optimizer converges, the solution is checked against PL-13/PL-14 bands. If the solution lies outside 55–70% / 30–45%, this is reported as a soft-band deviation (not a constraint violation) and flagged for Treasury Committee review. The solution remains valid as long as all hard constraints are satisfied.

All hard constraints above translate directly into linear inequality or equality constraints in $w$, which keeps the feasible region convex. The soft penalties make the overall objective a convex QP when combined with the L2 concentration penalty.

---

#### Why CVaR, Not Variance

The choice of CVaR (Conditional Value-at-Risk) as the risk measure is deliberate and grounded in the specific requirements of a corporate treasury portfolio.

**1. CVaR captures tail risk, which is what treasury boards care about.**
A treasury board does not ask "what is the standard deviation of our portfolio?" It asks "what is the worst that could happen?" CVaR at 95% answers exactly that: it is the average loss in the worst 5% of scenarios. This aligns directly with how risk limits are set and reported in corporate treasury.

**2. Variance penalises upside and downside equally.**
In a fixed-income portfolio with capped yields, the return distribution is asymmetric. Yields can only fall to zero (bounded upside in mark-to-market terms), but can rise substantially (large downside). Variance treats a 50bp rally and a 50bp sell-off as equally "risky", which is inappropriate. CVaR focuses exclusively on the downside tail.

**3. CVaR is coherent and sub-additive.**
Sub-additivity means that the risk of a combined portfolio is at most the sum of the risks of its parts. This allows us to meaningfully aggregate risk across the three buckets (Liquidity, Core Reserve, Enhanced/ESG) and report a total portfolio CVaR that is consistent. VaR, by contrast, is not sub-additive and can produce paradoxical results where diversification appears to increase risk.

**4. CVaR at the 95% confidence level is appropriate for a 6-month horizon.**
At 99%, the tail is too thin to estimate reliably from 8 scenarios. At 90%, the tail is too fat and does not adequately penalise extreme losses. The 95% level strikes a balance: it covers scenarios that are plausible but painful, which is the right calibration for treasury risk management.

---

#### Why Not Other Approaches

| Method | Why Rejected for This Portfolio |
|--------|-------------------------------|
| **Mean-Variance (Markowitz)** | Penalises upside equally with downside. Assumes returns are normally distributed, which is a poor fit for bonds with embedded convexity and asymmetric payoffs. Produces unstable weights when assets are highly correlated (as fixed-income assets typically are). The covariance matrix of short-duration gilts and IG credit is nearly singular, leading to extreme and unreliable allocations. |
| **Maximum Sharpe Ratio** | Optimises the ratio of excess return to volatility. This is a sensible objective for a total-return fund, but a treasury portfolio's primary mandate is capital preservation and liquidity, not return maximisation. The Sharpe ratio is also highly sensitive to expected return inputs, which we deliberately avoid (see Section 2.1). |
| **Risk Parity** | Equalises the marginal risk contribution of each asset. This is an elegant concept but cannot handle hard constraints on rating, liquidity, concentration, and duration. A risk-parity solution might allocate 60% to MMFs (low risk contribution) and 40% to a single long-duration bond (high risk contribution), violating multiple constraints. |
| **Black-Litterman** | Requires the portfolio manager to specify subjective "views" on expected returns, which are then blended with equilibrium returns. This adds a layer of complexity and subjectivity that is unnecessary and potentially dangerous for a treasury portfolio. Our return inputs are entirely market-observable (carry + roll-down), and we do not want the optimizer to be influenced by forecasts. |
| **Equal Weight** | Ignores all risk information. Cannot satisfy duration, liquidity, or rating constraints. Would allocate equally to MMFs and 5-year corporates, producing an incoherent portfolio. Included here only for completeness. |

---

### 1.2 Benchmark Model: Constrained Minimum Variance

$$\min_{w} \; w^{T} \Sigma \, w$$

Subject to: the same hard constraints as the primary CVaR optimizer (PL-01 through AE-04, full investment, long-only).

Where $\Sigma$ is the covariance matrix of asset returns, estimated from the same scenario set (or from historical data if available).

**Purpose:** This is an audit benchmark, not the primary allocation tool. It serves three specific functions:

1. **Sanity check on downside protection.** If the CVaR optimizer produces a portfolio with significantly worse tail risk than the MinVar solution, something is wrong with the scenario calibration or the carry floor constraint is too aggressive.

2. **Carry comparison.** The MinVar optimizer does not target carry. If the CVaR solution achieves materially higher carry (which it should, given the carry floor constraint), this confirms that the CVaR formulation is adding value beyond pure risk minimisation.

3. **Weight rationality check.** Both solutions should have broadly similar structure (heavy in short-duration, high-quality assets). If the CVaR solution has a radically different weight distribution, the concentration penalty $\lambda$ may need adjustment.

**Decision rule:** If the CVaR solution has (a) comparable or better CVaR than MinVar, AND (b) higher carry, it is the preferred allocation. If the CVaR solution has significantly worse CVaR than MinVar (say, >20% higher), the carry floor $c_{\min}$ should be reduced until the two solutions converge.

---

### 1.3 Cardinality Constraint

**Optional but recommended:** The final portfolio should contain no more than **12 distinct holdings**.

Rationale:

- **Operational manageability.** A 12-position portfolio can be monitored, rebalanced, and reported on by a small treasury team without dedicated portfolio management systems.
- **Transaction cost reduction.** Fewer positions means fewer trades to execute, fewer settlement events, and lower custodian fees.
- **Board explainability.** A 12-line portfolio summary fits on a single slide. A 30-position portfolio does not.
- **Marginal diversification benefit is small.** In a universe of short-duration GBP fixed-income instruments, the correlation between assets is high. Moving from 12 to 20 positions adds minimal diversification but substantial operational burden.

**Implementation:** If the unconstrained CVaR optimizer produces more than 12 non-zero weights, apply one of:

1. **Iterative elimination:** Remove the smallest position, redistribute its weight pro-rata to the remaining positions, re-check all constraints. Repeat until $\leq$ 12 positions remain.
2. **Mixed-integer programming (MIP):** Add binary variables $z_i \in \{0,1\}$ and constraints $w_i \leq z_i$ and $\sum_i z_i \leq 12$. This converts the problem to a Mixed-Integer Quadratic Program (MIQP), solvable with `cvxpy` using the GLPK_MI or Gurobi solver.

The iterative approach is simpler and sufficient for a 20--30 asset universe. MIP is recommended only if the universe exceeds 50 assets or if the iterative approach produces constraint violations.

---

## 2. Return Inputs

### 2.1 No Subjective Expected Returns

The optimizer does NOT use subjective return forecasts. This is a deliberate and important design choice.

Subjective return forecasts introduce model risk that is difficult to quantify and impossible to audit. If a portfolio manager believes gilt yields will fall 50bp over the next six months, that belief will drive the optimizer to load up on duration, which may be correct or may be catastrophically wrong. In a treasury context, where capital preservation is paramount, we cannot afford to bet on directional views.

Instead, all return inputs are derived from **market-observable quantities** that are verifiable, auditable, and do not require a view on the direction of rates.

---

#### Component 1: Static Carry

The yield or income that each asset generates simply by holding it, with no assumption about future rate movements.

| Asset Type | Carry Calculation |
|-----------|-------------------|
| Fixed-rate gilts / supranationals / corporates | Yield-to-maturity (or coupon / clean price for a rough estimate) |
| Floating-rate notes (FRNs) | Current SONIA fixing + quoted discount margin (DM) |
| Money market funds (MMFs) | Current 7-day yield (approximately SONIA flat to SONIA + 5bp) |
| Treasury bills (T-bills) | Discount yield to maturity, annualised |

---

#### Component 2: Roll-Down Return (6-Month Horizon)

Roll-down return is the price appreciation an asset earns by "rolling down" the yield curve as time passes, assuming the curve shape remains unchanged.

**Intuition:** A 2-year gilt purchased today at a yield of 4.27% will, in six months, become a 1.5-year gilt. If the current 1.5-year yield is lower (say, 4.25%), the bond's price will have increased slightly even though nothing has changed about the market.

**Calculation:**

For each asset $i$ with current maturity $T_i$ and current yield $y(T_i)$:

1. Compute the yield at maturity $(T_i - 0.5)$ on the current curve: $y(T_i - 0.5)$
2. The roll-down yield change: $\Delta y_{\text{roll}} = y(T_i - 0.5) - y(T_i)$
3. The roll-down return: $r_{\text{roll},i} \approx -D_{\text{mod},i} \times \Delta y_{\text{roll}}$

**Current curve context:** The gilt curve as of 2026-03-19 exhibits a humped shape, with yields rising from 4.05% at 6M to 4.28% at 3Y, then continuing to rise to 4.85% at 10Y. This means:

- Rolling from 2Y (4.27%) to 1.5Y (~4.25%): small positive roll-down (curve is slightly inverted in this segment)
- Rolling from 3Y (4.28%) to 2.5Y (~4.28%): approximately zero roll-down (near the hump)
- Rolling from 5Y (4.38%) to 4.5Y (~4.35%): small positive roll-down

For most assets in our target maturity range (0--3Y), roll-down returns are small (0--5bp annualised) because the curve is relatively flat in that region. Roll-down is more significant for the 3--5Y segment, which is relevant only to the Enhanced bucket.

---

#### Component 3: Expected Loss Adjustment

For credit instruments (corporate bonds, non-government FRNs), we deduct the actuarially expected credit loss:

$$E[\text{loss}]_i = PD_i \times LGD \times \text{exposure}_i$$

| Parameter | Value | Source |
|-----------|-------|--------|
| $PD$ for A-rated issuers | 0.05% (1-year) | Moody's historical average default rate, 1983--2024 |
| $PD$ for BBB-rated issuers | 0.15% (1-year) | Moody's historical average default rate, 1983--2024 |
| $LGD$ | 40% | Standard assumption for senior unsecured bonds |
| Exposure | Par (or market value if materially different) | — |

This produces expected loss deductions of:

- A-rated: $0.05\% \times 40\% = 0.02\%$ per annum
- BBB-rated: $0.15\% \times 40\% = 0.06\%$ per annum

These are small numbers, but they ensure that the optimizer does not treat credit bonds as equivalent to gilts on a yield basis. The spread over gilts compensates for this expected loss (and more), but the optimizer should see the net-of-loss return, not the gross spread.

---

#### Total Expected Return per Asset

$$r_i = \text{carry}_i + \text{roll-down}_i - \text{expected loss}_i$$

This is a market-implied, auditable number for each asset. It does not incorporate any view on the direction of rates or spreads.

---

### 2.2 Return Input Table Template

This table will be populated with actual data from the Asset Universe Pack once finalised.

| Asset | Type | Rating | Maturity | Carry (%) | Roll-Down (%) | Exp. Loss (%) | Total Return Input (%) |
|-------|------|--------|----------|-----------|---------------|----------------|----------------------|
| UK T-bill 6M | T-bill | AAA | 0.5Y | — | — | 0.00 | — |
| UKT 1Y gilt | Gilt | AA- | 1.0Y | — | — | 0.00 | — |
| UKT 2Y gilt | Gilt | AA- | 2.0Y | — | — | 0.00 | — |
| UKT 3Y gilt | Gilt | AA- | 3.0Y | — | — | 0.00 | — |
| LGIM Sterling Liquidity MMF | MMF | AAA | O/N | — | — | 0.00 | — |
| [Supranational FRN] | FRN | AAA/AA | 1--2Y | — | — | 0.00 | — |
| [IG Corporate 1] | Corp | A | 2--3Y | — | — | 0.02 | — |
| [IG Corporate 2] | Corp | BBB+ | 2--3Y | — | — | 0.06 | — |
| [ESG/Green Bond] | Corp/Supra | A | 3--5Y | — | — | 0.02 | — |
| ... | ... | ... | ... | ... | ... | ... | ... |

*Values to be filled from the Asset Universe Pack using the valuation-date curves (OIS and Gilt, 2026-03-19).*

---

## 3. Scenario Generation

### 3.1 Scenario Set Design

The optimizer uses **discrete scenarios**, not a covariance matrix. Each scenario describes a joint move in risk-free rates and credit spreads over the 6-month horizon.

**Why discrete scenarios rather than a covariance matrix?**

1. A covariance matrix assumes joint normality of returns. Fixed-income returns are not jointly normal — they exhibit skewness (bounded upside, extended downside) and fat tails (credit events).
2. Discrete scenarios allow us to directly specify economically meaningful regimes (e.g., "bear steepener with credit stress") rather than relying on historical correlations that may not hold in a crisis.
3. The scenario approach makes the optimizer transparent: the board can see exactly which scenarios are being considered and how they are weighted.
4. With only 8 scenarios and 20--30 assets, the optimizer is fast enough to run interactively, allowing real-time sensitivity analysis.

---

#### Core Scenarios (8 Scenarios)

| ID | Scenario Name | Short Rate $\Delta$ (bp) | Long Rate $\Delta$ (bp) | IG Spread $\Delta$ (bp) | Probability Weight | Economic Rationale |
|----|--------------|--------------------------|--------------------------|--------------------------|-------------------|--------------------|
| S1 | Base case (carry) | 0 | 0 | 0 | 30% | Rates and spreads unchanged; portfolio earns carry + roll-down. This is the "nothing happens" scenario and anchors the carry objective. |
| S2 | Parallel rates +50bp | +50 | +50 | 0 | 10% | Moderate rate rise. Consistent with 2 additional BoE holds (market currently prices cuts). |
| S3 | Parallel rates +100bp | +100 | +100 | 0 | 10% | Significant rate rise. Inflation re-acceleration or fiscal expansion. |
| S4 | Parallel rates -50bp | -50 | -50 | 0 | 10% | Moderate rate cut. Consistent with BoE easing cycle. Mark-to-market gain for fixed-rate. |
| S5 | Parallel rates -100bp | -100 | -100 | 0 | 5% | Aggressive easing. Recession or financial stress triggers rapid rate cuts. Lower weight because this scenario is beneficial for the portfolio and does not require defensive positioning. |
| S6 | Bear steepener | +50 | +100 | +25 | 10% | Short-end anchored by BoE but long-end sells off on fiscal supply or term premium. Credit spreads widen sympathetically. This is a particularly adverse scenario for a portfolio positioned in 1--3Y bonds. |
| S7 | Credit stress | 0 | +25 | +100 | 10% | Credit-specific event: IG spreads widen 100bp (comparable to Mar 2020 or Sep 2022 gilt crisis). Risk-free rates rise modestly as flight-to-quality is partial. |
| S8 | Combined adverse | +75 | +100 | +100 | 15% | Worst case: rates rise sharply AND credit spreads blow out simultaneously. This is the "stagflation + credit crunch" scenario. Receives elevated weight (15%) to make the optimizer explicitly defensive. |

**Total probability: 100%**

**Design rationale for the weights:**

- The base case (S1) at 30% ensures the optimizer values carry. Without a substantial base-case weight, the optimizer would ignore carry entirely and allocate 100% to overnight MMFs (which have zero duration risk but also the lowest yield in a normal curve).
- The combined adverse scenario (S8) at 15% is deliberately overweighted relative to its historical frequency. This is a form of robust optimisation: the optimizer is forced to protect against a scenario that is unlikely but extremely painful.
- Favourable scenarios (S4, S5) receive lower combined weight (15%) than adverse scenarios (S2, S3, S6, S7, S8 combined = 55%). This asymmetry reflects the treasury mandate: protecting against downside is more important than capturing upside.

---

### 3.2 Loss Calculation per Scenario

For each asset $i$ under scenario $s$, we compute the mark-to-market change plus accrued carry over the 6-month horizon.

#### Fixed-Rate Bonds (Gilts, Supranationals, Corporates)

$$\Delta P_i^s \;=\; -D_{\text{mod},i} \cdot \Delta y_i^s \;+\; \tfrac{1}{2} \cdot C_i \cdot (\Delta y_i^s)^2$$

Where:

- $\Delta y_i^s = \Delta r^s_{\text{risk-free}} + \Delta s^s_{\text{credit}}$
  - For sovereign bonds: $\Delta s^s_{\text{credit}} = 0$
  - For corporate bonds: $\Delta s^s_{\text{credit}}$ is the IG spread shock from the scenario table
- $D_{\text{mod},i}$ = modified duration of asset $i$ (from the Asset Universe Pack)
- $C_i$ = convexity of asset $i$ (from the Asset Universe Pack, or estimated as $C \approx D_{\text{mod}}^2 / 100$ for simple bonds)

**Example:** A 2Y gilt with $D_{\text{mod}} = 1.90$ and $C = 4.0$ under scenario S3 (+100bp parallel):

$$\Delta P = -1.90 \times 0.01 + 0.5 \times 4.0 \times (0.01)^2 = -0.0190 + 0.0002 = -1.88\%$$

The convexity term is small for short-duration bonds but is included for completeness and becomes material for 3--5Y instruments.

#### Floating-Rate Notes and Money Market Funds

$$\Delta P_i^s = -D_{\text{mod},i} \cdot \Delta y_i^s$$

Where $D_{\text{mod},i}$ is the interest-rate duration to the next reset date:

| Instrument | Typical $D_{\text{mod}}$ | Rationale |
|-----------|--------------------------|-----------|
| Daily-reset MMF | 0.01--0.03 | Reprices overnight; residual duration from settlement lag |
| Quarterly-reset SONIA FRN | 0.10--0.25 | Duration to next coupon reset (~3 months / 4 = ~0.25 max) |
| Semi-annual-reset FRN | 0.20--0.50 | Duration to next coupon reset (~6 months / 4 = ~0.50 max) |

These are small but **not zero**. Assuming zero duration for floating-rate instruments is a common error that understates portfolio risk in rapid rate-change scenarios.

For credit FRNs, the spread duration may be longer than the rate duration (if the spread is fixed for the life of the bond). In that case:

$$\Delta P_i^s = -D_{\text{rate},i} \cdot \Delta r^s_{\text{risk-free}} - D_{\text{spread},i} \cdot \Delta s^s_{\text{credit}}$$

#### Portfolio Loss Under Scenario $s$

$$L^s(w) = -\sum_i w_i \cdot \left(\frac{\Delta P_i^s}{P_i} + \text{carry}_i \cdot \frac{\text{horizon}}{365}\right)$$

This is the negative of total return. A positive value of $L^s(w)$ means the portfolio lost money in scenario $s$. The carry term (scaled to the 6-month horizon) partially offsets mark-to-market losses in rate-rise scenarios.

**Interpretation:** In the base case (S1), $\Delta P_i^s = 0$ for all assets, so $L^{S1}(w) = -\sum_i w_i \cdot \text{carry}_i \cdot (182.5/365) < 0$. The portfolio "gains" money (negative loss). This is why the 30% base-case weight is important: it rewards the optimizer for selecting higher-carry assets.

---

### 3.3 CVaR Computation

Given scenario losses $L^s(w)$ with probability weights $p_s$:

**Step 1:** Sort scenarios by loss from largest to smallest.

**Step 2:** VaR at 95% is the loss threshold such that the probability of exceeding it is 5%.

**Step 3:** CVaR at 95% is the probability-weighted average of all losses exceeding VaR.

In the Rockafellar-Uryasev formulation for discrete scenarios:

$$\text{CVaR}_{95}(w) = \min_{\alpha} \left\{ \alpha + \frac{1}{1 - 0.95} \sum_{s} p_s \cdot \max\!\bigl(L^s(w) - \alpha,\; 0\bigr) \right\}$$

Where $\alpha$ is an auxiliary variable representing the VaR threshold. The $\max$ operator is linearised by introducing auxiliary variables $z_s \geq 0$:

$$z_s \geq L^s(w) - \alpha \quad \forall\, s$$
$$z_s \geq 0 \quad \forall\, s$$

The full objective becomes:

$$\min_{w, \alpha, z} \left\{ \alpha + \frac{1}{0.05} \sum_{s} p_s \cdot z_s \right\} + \lambda \sum_i w_i^2$$

This is **linear in $w$, $\alpha$, and $z_s$** (ignoring the concentration penalty), which means it can be solved as a Linear Program. With the L2 concentration penalty, it becomes a Quadratic Program, which is still convex and efficiently solvable.

**Practical note with 8 scenarios:** At the 95% confidence level with probability-weighted scenarios, the CVaR will typically be determined by scenario S8 (combined adverse, 15% weight) and possibly S7 (credit stress, 10% weight) or S6 (bear steepener, 10% weight). The optimizer is effectively minimising the weighted average loss in the 1--2 worst scenarios, which is exactly the protective behaviour we want.

---

### 3.4 Implementation Notes

#### Solver Selection

| Formulation | Solver | Python Package | Notes |
|------------|--------|---------------|-------|
| CVaR without concentration penalty | Linear Program (LP) | `scipy.optimize.linprog` or `cvxpy` with any LP solver | Fastest; ~1 second for 30 assets and 8 scenarios |
| CVaR with L2 concentration penalty | Quadratic Program (QP) | `cvxpy` with OSQP or ECOS | Recommended default; ~2--5 seconds |
| CVaR with cardinality constraint | Mixed-Integer QP (MIQP) | `cvxpy` with GLPK_MI or Gurobi | Slower (~10--60 seconds); use only if cardinality is binding |
| MinVar benchmark | QP | `cvxpy` with OSQP | Same solver as primary; ~1--2 seconds |

**Recommended approach:** Use `cvxpy` throughout for consistency. The code for the CVaR optimizer is approximately 80--120 lines of Python, including constraint specification.

#### Concentration Penalty Calibration

The penalty coefficient $\lambda$ controls the trade-off between risk minimisation and diversification:

- $\lambda = 0$: No diversification pressure. Optimizer may put 35% in a single gilt.
- $\lambda = 0.01$: Mild diversification. Largest position typically $\leq$ 25%.
- $\lambda = 0.02$: Moderate diversification. Largest position typically $\leq$ 20%. **Recommended starting value.**
- $\lambda = 0.05$: Strong diversification. Pushes towards near-equal weighting, which may sacrifice too much risk efficiency.

Calibrate by running the optimizer at several $\lambda$ values and inspecting the Herfindahl-Hirschman Index (HHI) of the resulting weights. Target HHI $\leq$ 0.15 (equivalent to an "effective number of positions" $\geq$ 7).

#### Numerical Considerations

- All yields and spreads should be expressed in decimal form (e.g., 4.27% = 0.0427) for numerical stability.
- Weight bounds: enforce $w_i \geq 10^{-6}$ rather than $w_i \geq 0$ to avoid degeneracy in the QP solver.
- Scenario losses should be computed in percentage terms (not absolute GBP) to keep the problem well-scaled.

---

## 4. Stress Testing Framework

### 4.1 Mandatory Stress Scenarios (5 Required)

Each stress scenario is applied to the optimised CVaR portfolio. The stress tests are **not** part of the optimiser — they are applied after optimisation to verify that the portfolio can withstand adverse conditions without breaching any constraints.

---

#### ST-01: Parallel Rates +100bp

| Parameter | Value |
|-----------|-------|
| Risk-free rate shock | +100bp across all maturities |
| Credit spread shock | 0bp (unchanged) |
| Liquidity draw | None |

**Purpose:** Tests the portfolio's sensitivity to a uniform increase in the risk-free rate. This is the simplest and most common stress test for a fixed-income portfolio.

**Expected impact by bucket:**

- **Liquidity bucket (45%):** Minimal. MMFs and T-bills have near-zero duration. Loss $\approx$ -0.01% to -0.05%.
- **Core Reserve bucket (40%):** Primary impact. 1--3Y gilts with $D_{\text{mod}}$ of 1.0--2.8 lose approximately 1.0--2.8%. This is the bucket that absorbs most of the rate risk.
- **Enhanced/ESG bucket (15%):** Moderate. 3--5Y instruments with $D_{\text{mod}}$ of 2.5--4.5 lose 2.5--4.5%, but the small allocation limits the portfolio-level impact.

**Expected portfolio-level loss:** Approximately 0.8--1.2% (on a portfolio with modified duration of 1.0--1.5).

---

#### ST-02: Parallel Rates -100bp

| Parameter | Value |
|-----------|-------|
| Risk-free rate shock | -100bp across all maturities |
| Credit spread shock | 0bp (unchanged) |
| Liquidity draw | None |

**Purpose:** Tests whether the portfolio benefits from a rate-cutting cycle. This is a positive scenario for fixed-rate holdings and provides a useful asymmetry check.

**Expected impact:**

- Fixed-rate bonds gain approximately $D_{\text{mod}} \times 100\text{bp}$.
- Floating-rate instruments are approximately unaffected in mark-to-market terms (but their future carry declines).
- Portfolio-level gain: approximately 0.8--1.2%.

**Why include a favourable stress?** It confirms that the portfolio has meaningful rate sensitivity in both directions. A portfolio that loses 1% in ST-01 but gains only 0.3% in ST-02 would suggest an asymmetry problem (e.g., embedded options, or a concentration in instruments with asymmetric rate sensitivity).

---

#### ST-03: Bear Steepener

| Parameter | Value |
|-----------|-------|
| Short-end rate shock (maturities $\leq$ 1Y) | +50bp |
| Long-end rate shock (maturities > 1Y) | +50bp at 1Y, increasing linearly to +100bp at 5Y+ |
| Credit spread shock | +25bp sympathetic widening |
| Liquidity draw | None |

**Interpolation rule for rates between 1Y and 5Y:**

$$\Delta r(T) = 50 + \frac{(T - 1)}{(5 - 1)} \times 50 \quad \text{bp, for } 1 \leq T \leq 5$$

So a 2Y bond sees +62.5bp, a 3Y bond sees +75bp, and a 5Y bond sees +100bp.

**Purpose:** This is the most adverse curve shape change for a portfolio concentrated in the 1--3Y maturity range. Short-end rates are anchored by Bank Rate expectations, but the belly and long end sell off on fiscal supply fears, term premium re-pricing, or inflation expectations.

**Economic rationale:** The UK gilt market experienced a steepening episode in autumn 2022 during the mini-Budget crisis. While our portfolio has much shorter duration than the pension funds affected in that episode, a bear steepener still represents the most painful curve move for the Core Reserve bucket.

**Expected portfolio-level loss:** Approximately 0.7--1.1%, with the Core Reserve bucket absorbing most of the impact.

---

#### ST-04: IG Credit Spread +100bp

| Parameter | Value |
|-----------|-------|
| Risk-free rate shock | 0bp (unchanged) |
| Credit spread shock | +100bp on all investment-grade credit instruments |
| Liquidity draw | None |

**Purpose:** Tests the portfolio's exposure to a credit-specific shock. A 100bp widening of IG spreads is a severe event, comparable to March 2020 (COVID onset) or the European sovereign debt crisis.

**Expected impact by bucket:**

- **Liquidity bucket (45%):** No impact. MMFs, T-bills, and gilts have no credit spread exposure.
- **Core Reserve bucket (40%):** Minimal if this bucket is limited to gilts and sovereign-guaranteed instruments. If it contains supranational FRNs, the impact depends on whether supras are classified as "credit" (typically they trade at very tight spreads and would widen less than 100bp).
- **Enhanced/ESG bucket (15%):** Primary impact. Corporate bonds with $D_{\text{spread}}$ of 2--4Y lose 2--4%. On a 15% allocation, the portfolio-level impact is 0.3--0.6%.

**Expected portfolio-level loss:** Approximately 0.3--0.6%, depending on the actual credit allocation.

**Critical check:** Even after this stress, the portfolio must still satisfy PL-08 (weighted-average rating ≥ A). A spread widening does not change ratings, so this constraint should be unaffected unless the stress is combined with a downgrade (see ST-06).

---

#### ST-05: Combined Adverse Treasury Stress

| Parameter | Value |
|-----------|-------|
| Risk-free rate shock | +75bp parallel |
| Credit spread shock | +100bp on all IG credit |
| Liquidity draw | **10% of portfolio value** must be raised within 5 business days |

**Purpose:** This is the most severe and most important stress test. It combines three simultaneous pressures:

1. **Rate shock:** The entire portfolio suffers mark-to-market losses from rising rates.
2. **Credit shock:** The credit portion of the portfolio suffers additional losses from spread widening.
3. **Liquidity call:** On top of the mark-to-market losses, 10% of the portfolio must be liquidated quickly.

This scenario tests whether the portfolio can survive a "perfect storm" while still satisfying all constraints in the residual (post-liquidation) portfolio.

**Execution sequence:**

**Step 1: Mark-to-Market Impact**

Apply the rate and credit shocks to all positions simultaneously. Compute the post-shock market value of each asset.

**Step 2: Liquidity Call**

Raise 10% of the *pre-stress* portfolio value (approximately £220m on a £2.2bn portfolio) by selling the most liquid assets first.

**Liquidation priority (most liquid first):**

| Priority | Asset Type | Settlement | Assumed Market Impact |
|----------|-----------|------------|----------------------|
| 1 | MMFs | T+0 (same-day redemption) | 0bp (NAV-based) |
| 2 | T-bills | T+1 | 0--1bp |
| 3 | On-the-run gilts | T+1 | 1--2bp |
| 4 | Off-the-run gilts | T+2 | 2--5bp |
| 5 | Supranational bonds | T+2 | 5--10bp |
| 6 | Corporate bonds | T+2 to T+3 | 10--25bp |

Sell in priority order until £220m is raised. For each asset sold, deduct the market impact cost from the proceeds.

**Step 3: Residual Portfolio Check**

After liquidation, re-compute all portfolio metrics on the residual portfolio and check against all constraints:

| Metric | Constraint | Must Still Pass |
|--------|-----------|-----------------|
| Total portfolio value | — | Report absolute and percentage loss |
| Modified duration | $\leq$ 1.75 | Yes (duration may have changed if liquidation was concentrated in short-dated assets) |
| WAM | $\leq$ 2.5Y | Yes |
| Weighted-average rating | $\geq$ A | Yes |
| T+1 liquidity ratio | $\geq$ 35% | Yes (this is the critical check: after selling the most liquid assets, is the residual portfolio still liquid enough?) |
| 7-day liquidity ratio | $\geq$ 50% | Yes |
| 30-day liquidity ratio | $\geq$ 80% | Yes |
| Single corporate issuer (CC-01) | ≤ 5% | Yes (weights change after liquidation) |
| Single banking group (CC-02) | ≤ 5% | Yes |
| Single MMF provider (CC-03) | ≤ 12% | Yes |
| Non-UK sovereign/supra (CC-04) | ≤ 15% | Yes |
| Top 5 non-sovereign (CC-06) | ≤ 20% | Yes |
| BBB exposure | $\leq$ 7.5% | Yes |
| Non-government credit | $\leq$ 30% | Yes |

**This is the critical stress test.** A portfolio that passes ST-01 through ST-04 but fails ST-05 is not fit for purpose. The most common failure mode is a breach of liquidity ratios after the liquidation draw, because selling the most liquid assets first depletes the Liquidity bucket disproportionately.

**Stress test output must show:**

1. Pre-stress portfolio: weights, duration, rating, liquidity ratios for all three buckets and the total
2. Mark-to-market impact: asset-by-asset, bucket-by-bucket, and total
3. Liquidation plan: which assets are sold, in what order, at what market impact cost
4. Post-liquidation residual portfolio: new weights, duration, rating, liquidity ratios
5. Pass/fail on every constraint in the Constraint Book

---

### 4.2 Optional Stress Scenario

#### ST-06: Downgrade / Fallen-Angel Stress

| Parameter | Value |
|-----------|-------|
| Risk-free rate shock | 0bp |
| Credit spread shock | +150bp on the lowest-rated corporate holding(s) only |
| Downgrade | One notch (e.g., BBB+ to BBB, or BBB to BBB-) |
| Forced sale | Yes, if any holding falls below BBB (i.e., downgraded to BB+ or below) |
| Liquidation timeline | 5 business days |

**Purpose:** Tests the portfolio's resilience to a single-name credit event. In a concentrated portfolio ($\leq$ 12 positions), a downgrade of one holding can materially affect weighted-average rating, BBB exposure limits, and concentration ratios.

**Execution sequence:**

1. Identify the lowest-rated corporate holding(s) in the portfolio (likely in the Enhanced/ESG bucket).
2. Apply a one-notch downgrade to the rating.
3. Apply a +150bp spread shock to that name only.
4. If the downgrade pushes the holding below investment grade (BBB- or lower):
   - The holding must be sold within 5 business days.
   - Apply a market impact cost of 25--50bp (distressed selling).
   - Proceeds are reinvested in the most liquid available asset (e.g., MMFs) temporarily.
5. Re-check all constraints on the post-event portfolio.

**Key risks tested:**

- Does the BBB exposure limit (7.5%) bind after the downgrade?
- Does the weighted-average rating fall below A?
- Does the forced sale create a liquidity problem?
- Does the concentration in the remaining positions increase to problematic levels?

---

### 4.3 Output Format for All Stress Tests

Each of the five mandatory stress tests (and the optional ST-06) must be reported in three layers of detail.

---

#### Layer 1: Asset-Level Impact

| Asset | Bucket | Weight (%) | $D_{\text{mod}}$ | $\Delta y_{\text{rf}}$ (bp) | $\Delta s_{\text{credit}}$ (bp) | $\Delta P / P$ (%) | PnL (£m, on £2.2bn) |
|-------|--------|-----------|-------------------|-------------------------------|----------------------------------|---------------------|----------------------|
| *e.g., UKT 2Y gilt* | *Core Reserve* | *12.0* | *1.90* | *+100* | *0* | *-1.88* | *-4.96* |
| *e.g., Corp Bond A* | *Enhanced* | *5.0* | *2.50* | *+100* | *+100* | *-4.94* | *-5.43* |
| ... | ... | ... | ... | ... | ... | ... | ... |

---

#### Layer 2: Bucket-Level Aggregation

| Bucket | Allocation (%) | Bucket $\Delta P / P$ (%) | Bucket PnL (£m) |
|--------|---------------|---------------------------|-----------------|
| Liquidity (45%) | 45.0 | — | — |
| Core Reserve (40%) | 40.0 | — | — |
| Enhanced/ESG (15%) | 15.0 | — | — |
| **Total** | **100.0** | **—** | **—** |

---

#### Layer 3: Portfolio Total — Constraint Compliance

| Metric | Pre-Stress | Post-Stress | Limit | Pass/Fail |
|--------|-----------|-------------|-------|-----------|
| Total PnL (£m) | — | X | — | — |
| Total PnL (%) | — | X | — | — |
| Modified Duration | X | X | $\leq$ 1.75 | Pass/Fail |
| WAM (years) | X | X | $\leq$ 2.5 | Pass/Fail |
| Weighted Avg Rating | X | X | $\geq$ A | Pass/Fail |
| T+1 Liquidity (%) | X | X | $\geq$ 35% | Pass/Fail |
| 7-Day Liquidity (%) | X | X | $\geq$ 50% | Pass/Fail |
| 30-Day Liquidity (%) | X | X | $\geq$ 80% | Pass/Fail |
| Max Single-Name Non-Sov (%) | X | X | $\leq$ 10% | Pass/Fail |
| BBB Exposure (%) | X | X | $\leq$ 7.5% | Pass/Fail |
| Non-Govt Credit (%) | X | X | $\leq$ 30% | Pass/Fail |

---

#### Final Statement (Mandatory for Each Stress Test)

Every stress test report must conclude with a clear, unambiguous statement:

> "Under [scenario name], the portfolio [does / does not] remain within all mandatory constraints for liquidity, duration, credit rating, and concentration."

If any constraint is breached, the statement must identify which constraint(s) failed and by how much, and recommend remedial action (e.g., "reduce Enhanced bucket allocation by 2% to restore T+1 liquidity above 35%").

---

### 4.4 Stress Calculation Rules

The following rules ensure consistency across all stress tests and between the stress framework and the optimizer scenarios.

1. **Fixed-rate bonds:** Use the duration-convexity approximation:
$$\Delta P \approx -D_{\text{mod}} \cdot \Delta y + \tfrac{1}{2} \cdot C \cdot (\Delta y)^2$$
Include convexity for all bonds with $D_{\text{mod}} > 1.0$. For instruments with $D_{\text{mod}} \leq 1.0$, the duration-only approximation is acceptable (the convexity term is negligible).

2. **Credit bonds:** Decompose the total yield change into risk-free and credit components:
$$\Delta y_{\text{total}} = \Delta y_{\text{rf}} + \Delta s_{\text{credit}}$$
Apply the risk-free shock to the risk-free component of the yield, and the spread shock to the credit spread component. For supranational bonds rated AAA/AA, apply 50% of the IG spread shock (supras typically widen less than pure corporates).

3. **MMFs, T-bills, and ultra-short instruments:** Use small but non-zero duration:
   - MMFs: $D_{\text{mod}} = 0.01$ to $0.03$ (depending on WAM of the fund, typically 1--7 days)
   - T-bills: $D_{\text{mod}} = \text{residual maturity} / 365$ (e.g., a 3-month T-bill has $D_{\text{mod}} \approx 0.25$)
   - Do NOT assume zero sensitivity. A £1bn MMF position with $D_{\text{mod}} = 0.02$ loses £200k in a +100bp shock. This is small but not zero, and failing to account for it is an audit finding.

4. **Liquidity stress (ST-05):**
   - This is NOT just a mark-to-market exercise. It requires simulating forced asset sales.
   - Liquidation order follows the priority table in Section 4.1 (ST-05).
   - Market impact costs are applied as additional losses on top of the mark-to-market shock.
   - After liquidation, ALL constraints are re-checked on the residual portfolio.
   - The residual portfolio weights are rescaled to sum to 100% of the reduced portfolio value.

5. **Convexity estimation:** If convexity data is not directly available from the Asset Universe Pack, estimate it as:
$$C \approx \frac{D_{\text{mod}} \cdot (D_{\text{mod}} + 1)}{(1 + y)^2}$$
This is the convexity of a par bond, which is a reasonable approximation for near-par instruments.

6. **Carry offset in stress tests:** Unlike the optimizer scenarios (which include a 6-month carry offset), the stress tests report **instantaneous mark-to-market impact only**. This is conservative and consistent with standard stress testing practice: the board wants to know "what happens to our portfolio value right now if this shock hits", not "what happens over 6 months including carry".

---

## 5. Scenario Matrix (CSV Format)

The following table consolidates all scenarios used in both the optimizer and the stress tests. This serves as the single source of truth for scenario parameters.

```csv
scenario_id,scenario_name,type,short_rate_shock_bp,long_rate_shock_bp,ig_spread_shock_bp,liquidity_draw_pct,probability_weight,mandatory
S1,Base case (carry),optimizer,0,0,0,0,0.30,yes
S2,Parallel rates +50bp,optimizer,50,50,0,0,0.10,yes
S3,Parallel rates +100bp,optimizer/stress,100,100,0,0,0.10,yes
S4,Parallel rates -50bp,optimizer,-50,-50,0,0,0.10,yes
S5,Parallel rates -100bp,optimizer/stress,-100,-100,0,0,0.05,yes
S6,Bear steepener,optimizer/stress,50,100,25,0,0.10,yes
S7,Credit stress,optimizer/stress,0,25,100,0,0.10,yes
S8,Combined adverse,optimizer/stress,75,100,100,0,0.15,yes
ST-01,Parallel rates +100bp (stress),stress_only,100,100,0,0,,yes
ST-02,Parallel rates -100bp (stress),stress_only,-100,-100,0,0,,yes
ST-03,Bear steepener (stress),stress_only,50,100,25,0,,yes
ST-04,IG spread +100bp (stress),stress_only,0,0,100,0,,yes
ST-05,Combined adverse treasury,stress_only,75,75,100,10,,yes
ST-06,Downgrade / fallen angel,stress_only,0,0,150(BBB only),0,,optional
```

**Notes on the CSV:**

- `type` column distinguishes between scenarios used in the optimizer, used only for post-hoc stress testing, or both.
- `probability_weight` is blank for stress-only scenarios because they are not part of the optimiser's probability-weighted loss function.
- Scenarios S3/ST-01, S5/ST-02, S6/ST-03, and S7 are similar but not identical to their stress-only counterparts. The optimizer scenarios include carry offset; the stress tests are instantaneous mark-to-market only.
- ST-05 uses +75bp for both short and long rates (parallel), unlike S8 which uses +75bp short / +100bp long (steepening). This is deliberate: ST-05 tests combined rate + credit + liquidity, so the rate component is kept simple (parallel) to isolate the liquidity stress.

---

## 6. Implementation Roadmap

The following sequence ensures that each step has the required inputs from the previous step. Steps 1--3 are preparatory; steps 4--6 produce the optimised portfolio; steps 7--9 validate and document it.

| Step | Task | Input | Output | Estimated Effort |
|------|------|-------|--------|-----------------|
| 1 | **Finalise asset universe** with carry, modified duration, convexity, rating, settlement days, and bucket assignment for each eligible asset | Asset Universe Pack, OIS curve (2026-03-19), Gilt curve (2026-03-19) | Completed return input table (Section 2.2) | 2--3 hours |
| 2 | **Build scenario loss matrix** ($N_{\text{assets}} \times N_{\text{scenarios}}$) by computing $\Delta P / P$ for each asset under each of the 8 optimizer scenarios | Return input table, Scenario Matrix (Section 5) | Loss matrix as a NumPy array or DataFrame | 1--2 hours |
| 3 | **Formulate the LP/QP** in Python using `cvxpy`; encode all hard constraints (PL-01 through AE-04) as linear constraints; encode CVaR as per Section 3.3 | Loss matrix, Constraint Book parameters | Working Python script | 3--4 hours |
| 4 | **Solve the primary CVaR optimizer**; inspect solution for feasibility, weight distribution, carry, duration, and CVaR | Python script from Step 3 | Optimised weight vector $w^*$, CVaR value, carry, duration | 0.5 hours |
| 5 | **Solve the benchmark MinVar optimizer** using the same constraints but with the variance objective | Covariance matrix (from scenario set or historical data), same constraints | MinVar weight vector, variance, carry, duration | 0.5 hours |
| 6 | **Compare CVaR and MinVar solutions** on carry, CVaR, duration, weight concentration (HHI), and constraint margins; document the comparison | Outputs from Steps 4 and 5 | Comparison table with rationale for selecting CVaR solution | 1 hour |
| 7 | **Run all 5 mandatory stress tests** (ST-01 through ST-05) on the CVaR solution; compute asset-level, bucket-level, and portfolio-level impacts | Optimised weights from Step 4, stress parameters from Section 4.1 | Five stress test reports in the format specified in Section 4.3 | 2--3 hours |
| 8 | **Check all constraints post-stress** for each scenario; flag any breaches; for ST-05, simulate the full liquidation sequence and re-check constraints on the residual portfolio | Stress test outputs from Step 7, Constraint Book limits | Pass/fail table for each stress test; remedial actions if any constraint is breached | 1--2 hours |
| 9 | **Produce board-ready summary tables** consolidating the optimised portfolio, stress test results, and constraint compliance into a presentation-ready format | All outputs from Steps 4--8 | Final deliverable tables and charts | 1--2 hours |

**Total estimated effort:** 12--18 hours of focused work, assuming the asset universe data is available.

**Dependencies:**

- Steps 1--3 can be partially parallelised (e.g., one person builds the loss matrix while another writes the optimizer code).
- Steps 4--6 are sequential (solve, then compare).
- Steps 7--8 can be run immediately after Step 4 (the MinVar comparison in Steps 5--6 is independent of the stress tests).
- Step 9 depends on everything else being complete.

---

## 7. Audit Trail

The following requirements ensure that every element of the optimisation and stress testing process is reproducible and verifiable.

### 7.1 Code Requirements

- All optimizer and stress test code must be written in **Python** and stored in the project repository under version control.
- The code must be **self-contained**: running a single script (or notebook) must reproduce the entire pipeline from input data to final tables.
- All random seeds (if any stochastic elements are used) must be fixed and documented.
- Python package versions must be recorded in a `requirements.txt` or equivalent.

### 7.2 Data Consistency

- All input yields, durations, ratings, and spreads must match the **Asset Universe Pack** exactly.
- The OIS curve used for discounting and carry calculations must match the frozen values:
  - 1M: 3.74%, 3M: 3.83%, 6M: 4.01%, 1Y: 4.23%, 2Y: 4.33%, 3Y: 4.28%, 5Y: 4.21%, 10Y: 4.38%
- The Gilt curve used for sovereign bond pricing must match the frozen values:
  - 6M: 4.05%, 1Y: 4.23%, 2Y: 4.27%, 3Y: 4.28%, 5Y: 4.38%, 10Y: 4.85%
- The **rate valuation date** is 2026-03-19.

### 7.3 Scenario Consistency

- All scenario parameters (rate shocks, spread shocks, probability weights) must match **Section 5 of this document exactly**.
- If any scenario is modified during implementation (e.g., adjusting S8's probability weight), the change must be:
  1. Documented in the code comments
  2. Justified in writing
  3. Reflected in an updated version of this document

### 7.4 Deviation Documentation

Any deviation from this design document must be recorded with:

- **What** was changed
- **Why** it was changed
- **Who** approved the change
- **When** the change was made

This includes changes to constraint thresholds, scenario parameters, solver settings, or the addition/removal of assets from the universe.

---

*End of deliverable.*
