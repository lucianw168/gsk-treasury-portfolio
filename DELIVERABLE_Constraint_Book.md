# IFTE0005 Treasury Portfolio — Deliverable: Constraint Book

**Status:** Phase 2 deliverable
**Date compiled:** 2026-03-21
**Company:** GSK plc
**Applies to:** Treasury investment portfolio (~£2.0–2.4bn)

---

## 1. Overarching Investment Mandate

The GSK plc treasury investment portfolio shall be managed in accordance with a conservative mandate whose primary objective is the **safety of principal**, followed by the **maintenance of adequate liquidity** to support operational and strategic cash requirements, and finally the **generation of controlled return** within the risk limits defined herein. All investment decisions must be consistent with GSK's target credit profile of A2 (Moody's) / A (S&P) through the cycle, and must not introduce risks that could jeopardise the company's credit standing or access to capital markets. The Board and Treasury Committee bear fiduciary responsibility for ensuring that the portfolio is managed prudently, and this Constraint Book establishes the binding parameters within which delegated investment authority operates. No return objective may override the capital preservation or liquidity mandates established by this policy.

---

## 2. Portfolio-Level Constraints

| Constraint ID | Constraint | Parameter | Business Rationale |
|:---:|:---|:---|:---|
| **PL-01** | **Long-only** — No short positions permitted in any instrument class. | Short exposure = 0% | *Treasury portfolios exist to preserve capital, not to express directional views. Short positions introduce unlimited loss potential incompatible with a corporate treasury mandate.* |
| **PL-02** | **No leverage** — No borrowing to fund investments; no repurchase agreements for return enhancement purposes. | Leverage ratio = 1.0x (unlevered) | *Leverage amplifies downside risk and may trigger rating agency concerns inconsistent with GSK's A2/A target. Levered positions would also create margin call exposure inappropriate for a treasury function.* |
| **PL-03** | **No derivatives for return enhancement** — Derivative instruments are permitted solely for hedging purposes and are not employed in this portfolio. | Derivative notional for return = 0 | *Derivative complexity and counterparty risk are inappropriate for a treasury portfolio focused on capital preservation. Any future hedging use requires separate Treasury Committee approval.* |
| **PL-04** | **Unhedged FX exposure = 0%** — All positions must be denominated in GBP or fully hedged to GBP with no residual basis. | Non-GBP unhedged = 0% | *GSK reports in GBP. Unhedged FX introduces mark-to-market volatility unrelated to the portfolio's core objective and would distort reported returns.* |
| **PL-05** | **Portfolio modified duration** — Target range of 1.0–1.5; hard maximum of 1.75. | Target: 1.0–1.5; Hard max: 1.75 | *Limits interest rate sensitivity. The 1.0–1.5 target reflects the current humped OIS curve where the 1–3Y segment offers peak carry (OIS 2Y = 4.33%, 3Y = 4.23%). The 1.75 hard cap ensures the portfolio does not take excessive duration risk even under tactical rebalancing.* |
| **PL-06** | **Weighted average maturity (WAM)** — Portfolio WAM must not exceed 2.5 years at any point. | WAM ≤ 2.5Y | *Ensures the portfolio remains aligned with GSK's operational cash cycle and M&A optionality requirements. WAM below 2.5Y supports natural roll-off into liquidity without forced selling.* |
| **PL-07** | **No long-dated exposure** — Positions with residual maturity exceeding 5 years are prohibited. | >5Y residual maturity = 0% | *Long-dated positions carry term premium risk not compensated by the current OIS curve (5Y–1Y spread is -2.5bp). Also inconsistent with the treasury mandate of near-term capital availability.* |
| **PL-08** | **Portfolio weighted average credit rating** — The portfolio's weighted average credit rating must be A (S&P equivalent) or higher at all times. | WAC rating ≥ A | *Aligns with GSK's own A2/A target credit profile. The treasury portfolio must not hold assets of lower quality than the company's own rating objective.* |
| **PL-09** | **No sub-investment-grade or borderline exposure** — Instruments rated below BBB+ (S&P) or equivalent are prohibited. | Below BBB+ = 0% | *Sub-investment-grade and borderline positions introduce cliff risk (fallen angel) and illiquidity. Zero tolerance is standard for corporate treasury portfolios and consistent with GSK's counterparty framework.* |
| **PL-10** | **BBB-rated exposure cap** — Aggregate exposure to BBB-category issuers (BBB+, BBB, BBB-) must not exceed 7.5% of portfolio market value. | BBB exposure ≤ 7.5% | *Permits selective BBB exposure for carry enhancement but caps it to prevent the portfolio weighted average rating from deteriorating below A. Acts as a second line of defence behind PL-08.* |
| **PL-11** | **Non-government credit cap** — Aggregate exposure to non-sovereign, non-supranational issuers must not exceed 30% of portfolio market value. | Non-government credit ≤ 30% | *Ensures the portfolio remains predominantly sovereign/supranational quality. Caps exposure to corporate credit risk, spread volatility, and downgrade risk.* |
| **PL-12** | **Enhanced/ESG bucket cap** — Aggregate allocation to the enhanced-yield and ESG thematic bucket must not exceed 20% of portfolio market value. | Enhanced/ESG ≤ 20% | *ESG and enhanced-yield positions serve narrative and marginal carry purposes. Capping at 20% prevents them from dominating portfolio risk and ensures the portfolio remains anchored by its liquidity and core reserve functions.* |
| **PL-13** | **Fixed-rate exposure band** — The proportion of portfolio market value in fixed-rate instruments must remain within 55%–70%. | Fixed-rate: 55%–70% | *Locks in elevated 1–3Y yields (OIS 4.23%–4.33%) ahead of a potential easing cycle. The upper bound prevents overcommitment if rates continue rising and preserves repricing optionality.* |
| **PL-14** | **Floating-rate exposure band** — The proportion of portfolio market value in floating-rate instruments must remain within 30%–45%. | Floating-rate: 30%–45% | *Maintains repricing flexibility via MMFs and FRNs. Complements fixed allocation and provides a natural hedge if the Bank of England continues tightening. Also supports T+1 liquidity via MMF holdings.* |

---

## 3. Liquidity Constraints

| Constraint ID | Constraint | Parameter | Business Rationale |
|:---:|:---|:---|:---|
| **LQ-01** | **T+1 liquid assets** — At least 35% of portfolio market value must be realisable within one business day (including same-day MMF redemptions and overnight deposits). | T+1 liquid ≥ 35% | *Ensures the portfolio can meet unexpected cash calls within one business day. Aligns with GSK's daily cash sweeping operations and central borrowing structure.* |
| **LQ-02** | **7-day liquid assets** — At least 50% of portfolio market value must be realisable within seven calendar days. | 7-day liquid ≥ 50% | *Provides sufficient buffer for planned near-term disbursements including operational funding, inter-company settlements, and dividend pre-positioning.* |
| **LQ-03** | **30-day liquid assets** — At least 80% of portfolio market value must be realisable within thirty calendar days. | 30-day liquid ≥ 80% | *Ensures near-total portfolio availability within one month, consistent with GSK's policy that centrally managed cash reserves are available within three months. The 80% at 30 days provides a conservative margin above that internal standard.* |
| **LQ-04** | **Short-maturity floor** — At least 35% of portfolio market value must be held in instruments with residual maturity of three months or less. | ≤3M residual maturity ≥ 35% | *Guarantees natural cash generation through maturity roll-off, reducing reliance on secondary market sales and associated bid-offer costs or market-impact risk.* |

---

## 4. Concentration Constraints

| Constraint ID | Constraint | Parameter | Business Rationale |
|:---:|:---|:---|:---|
| **CC-01** | **Single corporate issuer limit** — Exposure to any single corporate issuer (including all entities within a consolidated group) must not exceed 5% of portfolio market value. | Single corporate issuer ≤ 5% | *Prevents idiosyncratic credit events from causing material portfolio losses. Consistent with GSK's own global counterparty limits framework, which differentiates limits by rating tier.* |
| **CC-02** | **Single banking group limit** — Exposure to any single banking group (aggregating deposits, CDs, CP, bonds, and MMF sponsor exposure) must not exceed 5% of portfolio market value. | Single banking group ≤ 5% | *Banks are both counterparties and issuers. Concentrated banking exposure creates correlated risk across deposits, MMFs, and bonds, particularly in a systemic stress scenario.* |
| **CC-03** | **Single MMF provider limit** — Exposure to any single money market fund provider must not exceed 12% of portfolio market value. | Single MMF provider ≤ 12% | *MMFs are operationally critical for liquidity. The slightly higher limit reflects their diversified underlying portfolios and regulatory protections (LVNAV/CNAV structure under UK MMF regulation), while still preventing single-provider operational concentration.* |
| **CC-04** | **Single sovereign/supranational issuer limit** — Exposure to any single **non-UK** sovereign or supranational issuer must not exceed 15% of portfolio market value. **UK sovereign (HM Treasury) is exempt** from this cap; UK sovereign exposure is constrained only by the strategic asset allocation bands (SAA), portfolio duration (PL-05), WAM (PL-06), and liquidity limits (LQ-01 through LQ-04). | Non-UK sovereign/supra ≤ 15%; UK sovereign exempt | *A GBP-only treasury portfolio naturally holds a substantial UK sovereign allocation across the Liquidity and Core Reserve buckets. Applying a 15% cap to UK gilts would make the portfolio infeasible or force artificial diversification into lower-quality non-sterling credits, defeating the safety objective. Non-UK sovereigns and supranationals (EIB, KfW, IBRD, ADB) remain subject to the 15% cap to prevent unintended concentration in any single foreign sovereign or multilateral issuer.* |
| **CC-05** | **Sector exposure limit** — Exposure to any single industry sector (GICS Level 1 or equivalent) must not exceed 15% of portfolio market value. **Exempt sectors:** Sovereign, Supranational, Agency, Quasi-sovereign, and MMF — these are excluded from the sector cap as they represent public-sector or cash-equivalent exposures, not industry concentration risk. | Sector exposure ≤ 15% (ex-exempt sectors) | *Prevents sectoral concentration in the corporate and enhanced buckets. Ensures credit diversification across industries and reduces correlation risk during sector-specific downturns. Sovereign, supranational, agency, quasi-sovereign, and MMF sectors are exempt because they do not represent private-sector industry risk.* |
| **CC-06** | **Top 5 non-sovereign issuers aggregate limit** — The combined exposure to the five largest non-sovereign, non-supranational issuers must not exceed 20% of portfolio market value. | Top 5 non-sovereign combined ≤ 20% | *Aggregate cap on credit concentration. Even with individual issuer limits in place, combined exposure to the largest names must be controlled to prevent correlated loss in a broad credit event.* |

---

## 5. Asset Eligibility Constraints

| Constraint ID | Constraint | Parameter | Business Rationale |
|:---:|:---|:---|:---|
| **AE-01** | **No subordinated instruments** — Investment in subordinated, junior, or Tier 2/Additional Tier 1 debt is prohibited. | Subordinated = 0% | *Subordinated debt carries contractual loss-absorption risk in issuer stress and is subject to bail-in at regulatory discretion. Incompatible with a treasury mandate focused on capital preservation.* |
| **AE-02** | **No callable or perpetual instruments** — Investment in callable bonds, putable bonds (at issuer's option), or perpetual securities is prohibited. | Callable / perpetual = 0% | *Callable bonds create reinvestment risk and duration uncertainty, as the effective maturity is contingent on issuer behaviour. Perpetual instruments have no maturity anchor. Both are unsuitable for a portfolio with hard duration and WAM limits.* |
| **AE-03** | **No private placements or unpriced positions** — All holdings must be publicly issued, independently valued, and tradeable on a recognised market or platform. | Private / unpriced = 0% | *Treasury assets must be independently verifiable and tradeable. Private instruments lack transparent pricing and liquidity, preventing accurate portfolio valuation and timely disposal.* |
| **AE-04** | **No non-GBP instruments** — All holdings must be denominated in GBP. Instruments denominated in other currencies, whether hedged or unhedged, are excluded. | Non-GBP = 0% | *This portfolio prohibits all FX exposure. Even hedged foreign-currency bonds introduce basis risk, roll cost, and operational complexity beyond scope. This constraint reinforces PL-04 at the instrument level.* |

---

## 6. Strategic Asset Allocation Bands

| Bucket | Strategic Centre | Permitted Range | Hard Floor | Hard Ceiling |
|:---|:---:|:---:|:---:|:---:|
| **Liquidity** (MMFs, T-Bills, short-dated gilts, overnight deposits) | 45% | 40%–50% | 35% | 55% |
| **Core Reserve** (1–3Y gilts, AAA/AA supranational/agency bonds) | 40% | 35%–45% | 30% | 50% |
| **Enhanced/ESG** (short-dated IG corporate bonds, GBP green/social/sustainability-labelled bonds) | 15% | 10%–20% | 5% | 25% |

> **Note:** Hard floor and ceiling represent absolute limits including tactical and stress-driven rebalancing. The portfolio must satisfy ALL individual constraints (duration, liquidity, rating, concentration) at the strategic centre AND at any point within the permitted range. Allocation shifts beyond the permitted range into the hard floor/ceiling zone require Treasury Committee pre-approval and must be reversed within 10 business days. Allocation beyond hard limits is prohibited under all circumstances.

---

## 7. Constraint Interaction and Conflict Resolution

Where two or more constraints create competing pressures, the following hierarchy governs resolution:

1. **Conservative constraint prevails.** If maximising yield within the enhanced bucket (PL-12) conflicts with the portfolio weighted average credit rating floor (PL-08), the rating floor takes precedence. In all cases of tension between return and risk constraints, the more conservative parameter applies without exception.

2. **Liquidity constraints take absolute priority.** Liquidity requirements (LQ-01 through LQ-04) are senior to all return and allocation objectives. No tactical position may be initiated or maintained if it would cause any liquidity metric to breach its minimum threshold. If a market dislocation reduces the liquidity profile of existing holdings, the portfolio must be rebalanced toward more liquid instruments before any return-seeking trades are executed.

3. **Duration hard maximum is inviolable.** The portfolio modified duration hard cap of 1.75 (PL-05) may not be exceeded regardless of the carry opportunity presented by longer-dated instruments. This constraint operates independently of WAM (PL-06) and both must be satisfied simultaneously.

4. **Remediation protocol in stress conditions.** If market movements cause a passive breach of any constraint, the portfolio must be brought back into full compliance within **5 business days**. Remediation must proceed by liquidating the most liquid positions first (MMFs, T-Bills, short-dated gilts) to minimise market impact and realisation loss. The Treasury Committee must be notified of any breach and the remediation plan within 1 business day of identification.

5. **No constraint netting.** Compliance with one constraint does not permit relaxation of another. Each constraint in this Constraint Book operates independently and must be satisfied on a standalone basis at all times.

---

## 8. Governance and Review

1. **Quarterly review.** All constraints in this Constraint Book shall be reviewed quarterly by the Treasury Committee to ensure continued alignment with GSK's risk appetite, credit rating objectives, and prevailing market conditions. Amendments require formal Committee approval and must be documented with effective dates.

2. **Breach reporting.** Any breach of a constraint — whether active or passive — must be reported to the Treasury Committee within **1 business day** of identification. The report must include the constraint breached, the magnitude of the breach, the cause, and the proposed remediation timeline.

3. **Passive breaches (market-driven).** Breaches arising from market movements, credit rating migrations, or changes in instrument liquidity classification (i.e., not caused by new portfolio transactions) are tolerated for a maximum of **5 business days**, during which a mandatory remediation plan must be executed. If compliance is not restored within 5 business days, the matter is escalated to the CFO.

4. **Active breaches (trade-driven).** Breaches arising from the execution of new trades are **prohibited**. All proposed transactions must be checked against the full constraint set prior to execution. A trade that would cause any constraint to be breached must not be executed.

5. **Annual calibration.** In addition to quarterly reviews, the constraint parameters (numerical limits, duration bands, allocation ranges) shall undergo a full annual calibration exercise informed by updated OIS curve data, GSK's cash flow forecast, and any changes to the company's credit rating or capital structure.

---

## 9. Appendix: Constraint Matrix (Summary)

| ID | Category | Constraint | Limit | Type |
|:---|:---|:---|:---|:---:|
| PL-01 | Portfolio-Level | Long-only (no short positions) | Short = 0% | Hard |
| PL-02 | Portfolio-Level | No leverage | Leverage = 1.0x | Hard |
| PL-03 | Portfolio-Level | No derivatives for return enhancement | Deriv. notional for return = 0 | Hard |
| PL-04 | Portfolio-Level | Unhedged FX exposure | Non-GBP unhedged = 0% | Hard |
| PL-05 | Portfolio-Level | Portfolio modified duration | Target 1.0–1.5; Hard max 1.75 | Target / Hard |
| PL-06 | Portfolio-Level | Weighted average maturity | WAM ≤ 2.5Y | Hard |
| PL-07 | Portfolio-Level | No >5Y residual maturity | >5Y = 0% | Hard |
| PL-08 | Portfolio-Level | Weighted average credit rating | ≥ A (S&P) | Hard |
| PL-09 | Portfolio-Level | No below-BBB+ exposure | Below BBB+ = 0% | Hard |
| PL-10 | Portfolio-Level | BBB-rated exposure cap | BBB ≤ 7.5% | Hard |
| PL-11 | Portfolio-Level | Non-government credit cap | ≤ 30% | Hard |
| PL-12 | Portfolio-Level | Enhanced/ESG bucket cap | ≤ 20% | Hard |
| PL-13 | Portfolio-Level | Fixed-rate exposure band | 55%–70% | Soft |
| PL-14 | Portfolio-Level | Floating-rate exposure band | 30%–45% | Soft |
| LQ-01 | Liquidity | T+1 liquid assets | ≥ 35% | Hard |
| LQ-02 | Liquidity | 7-day liquid assets | ≥ 50% | Hard |
| LQ-03 | Liquidity | 30-day liquid assets | ≥ 80% | Hard |
| LQ-04 | Liquidity | ≤3M residual maturity floor | ≥ 35% | Hard |
| CC-01 | Concentration | Single corporate issuer | ≤ 5% | Hard |
| CC-02 | Concentration | Single banking group | ≤ 5% | Hard |
| CC-03 | Concentration | Single MMF provider | ≤ 12% | Hard |
| CC-04 | Concentration | Single non-UK sovereign/supranational; UK sovereign exempt | Non-UK ≤ 15%; UK exempt | Hard |
| CC-05 | Concentration | Sector exposure (ex-Sovereign/Supra/Agency/Quasi-sov/MMF) | ≤ 15% | Hard |
| CC-06 | Concentration | Top 5 non-sovereign combined | ≤ 20% | Hard |
| AE-01 | Asset Eligibility | No subordinated instruments | Subordinated = 0% | Hard |
| AE-02 | Asset Eligibility | No callable / perpetual instruments | Callable/perp = 0% | Hard |
| AE-03 | Asset Eligibility | No private placements / unpriced | Private = 0% | Hard |
| AE-04 | Asset Eligibility | No non-GBP instruments | Non-GBP = 0% | Hard |
| SAA-LIQ | Strategic Allocation | Liquidity bucket | Centre 45%; Range 40%–50%; Floor 35%; Ceiling 55% | Target |
| SAA-COR | Strategic Allocation | Core Reserve bucket | Centre 40%; Range 35%–45%; Floor 30%; Ceiling 50% | Target |
| SAA-ENH | Strategic Allocation | Enhanced/ESG bucket | Centre 15%; Range 10%–20%; Floor 5%; Ceiling 25% | Target |

---

## Appendix: Constraint Matrix (CSV Format)

```csv
constraint_id,category,description,parameter,limit_type,lower_bound,upper_bound,business_rationale
PL-01,Portfolio-Level,Long-only — no short positions,Short exposure,Hard,0%,0%,Treasury portfolios exist to preserve capital not to express directional views. Short positions introduce unlimited loss potential.
PL-02,Portfolio-Level,No leverage,Leverage ratio,Hard,1.0x,1.0x,Leverage amplifies downside risk and may trigger rating agency concerns inconsistent with GSK A2/A target.
PL-03,Portfolio-Level,No derivatives for return enhancement,Derivative notional for return,Hard,0,0,Derivative complexity and counterparty risk are inappropriate for a treasury portfolio focused on capital preservation.
PL-04,Portfolio-Level,Unhedged FX exposure prohibited,Non-GBP unhedged exposure,Hard,0%,0%,GSK reports in GBP. Unhedged FX introduces mark-to-market volatility unrelated to core objective.
PL-05,Portfolio-Level,Portfolio modified duration,Modified duration,Target/Hard,1.0,1.75,Target 1.0-1.5 reflects humped OIS curve with peak carry at 1-3Y. Hard max 1.75 caps duration risk.
PL-06,Portfolio-Level,Weighted average maturity cap,WAM (years),Hard,,2.5,Ensures alignment with GSK operational cash cycle and M&A optionality. WAM below 2.5Y supports natural roll-off.
PL-07,Portfolio-Level,No >5Y residual maturity exposure,>5Y residual maturity %,Hard,0%,0%,Long-dated term premium not compensated by current OIS curve (5Y-1Y spread -2.5bp). Inconsistent with treasury mandate.
PL-08,Portfolio-Level,Weighted average credit rating floor,WAC rating (S&P equivalent),Hard,A,,Aligns with GSK own A2/A target credit profile. Portfolio must not hold lower quality than company rating objective.
PL-09,Portfolio-Level,No below-BBB+ exposure,Below BBB+ exposure,Hard,0%,0%,Sub-investment-grade introduces cliff risk and illiquidity. Zero tolerance is standard for corporate treasury.
PL-10,Portfolio-Level,BBB-rated exposure cap,BBB category exposure,Hard,,7.5%,Permits selective BBB for carry but caps to prevent WAC rating deteriorating below A.
PL-11,Portfolio-Level,Non-government credit cap,Non-sovereign/supra exposure,Hard,,30%,Ensures portfolio remains predominantly sovereign/supranational quality. Caps corporate credit and spread risk.
PL-12,Portfolio-Level,Enhanced/ESG bucket cap,Enhanced/ESG allocation,Hard,,20%,ESG and enhanced-yield serve narrative and marginal carry. Cap prevents domination of portfolio risk.
PL-13,Portfolio-Level,Fixed-rate exposure band,Fixed-rate allocation,Soft,55%,70%,Locks in elevated 1-3Y yields (OIS 4.23-4.33%) ahead of potential easing. Upper bound prevents overcommitment.
PL-14,Portfolio-Level,Floating-rate exposure band,Floating-rate allocation,Soft,30%,45%,Maintains repricing flexibility via MMFs and FRNs. Natural hedge if BoE continues tightening.
LQ-01,Liquidity,T+1 liquid assets floor,T+1 realisable %,Hard,35%,,Ensures portfolio can meet unexpected cash calls within one business day. Aligns with daily cash sweeping.
LQ-02,Liquidity,7-day liquid assets floor,7-day realisable %,Hard,50%,,Provides buffer for planned near-term disbursements including operational funding and dividend pre-positioning.
LQ-03,Liquidity,30-day liquid assets floor,30-day realisable %,Hard,80%,,Ensures near-total availability within one month consistent with GSK three-month availability policy.
LQ-04,Liquidity,Short-maturity floor,Residual maturity ≤3M %,Hard,35%,,Guarantees natural cash generation through maturity roll-off reducing reliance on secondary market sales.
CC-01,Concentration,Single corporate issuer limit,Single corporate issuer %,Hard,,5%,Prevents idiosyncratic credit events from causing material losses. Consistent with GSK counterparty limits.
CC-02,Concentration,Single banking group limit,Single banking group %,Hard,,5%,Banks are counterparties and issuers. Concentrated exposure creates correlated risk across deposits MMFs and bonds.
CC-03,Concentration,Single MMF provider limit,Single MMF provider %,Hard,,12%,MMFs are operationally critical. Higher limit reflects diversified underlying portfolios and LVNAV/CNAV protections.
CC-04,Concentration,Single non-UK sovereign/supranational limit; UK sovereign exempt,Non-UK sovereign/supra %,Hard,,15%,UK sovereign exempt — a GBP treasury portfolio naturally holds substantial gilts. Non-UK sovereigns and supranationals capped at 15% to prevent concentration in foreign issuers.
CC-05,Concentration,Sector exposure limit (ex-Sovereign/Supranational/Agency/Quasi-sovereign/MMF),Single sector % (ex-exempt),Hard,,15%,Prevents sectoral concentration in corporate and enhanced buckets. Sovereign Supranational Agency Quasi-sovereign and MMF sectors are exempt.
CC-06,Concentration,Top 5 non-sovereign aggregate limit,Top 5 non-sovereign combined %,Hard,,20%,Aggregate cap on credit concentration. Combined exposure to top names must be controlled.
AE-01,Asset Eligibility,No subordinated instruments,Subordinated exposure,Hard,0%,0%,Subordinated debt carries loss-absorption risk in issuer stress. Incompatible with treasury mandate.
AE-02,Asset Eligibility,No callable or perpetual instruments,Callable/perpetual exposure,Hard,0%,0%,Callable bonds create reinvestment risk and duration uncertainty. Perpetuals have no maturity anchor.
AE-03,Asset Eligibility,No private placements or unpriced positions,Private/unpriced exposure,Hard,0%,0%,Treasury assets must be independently verifiable and tradeable. Private instruments lack transparent pricing.
AE-04,Asset Eligibility,No non-GBP instruments,Non-GBP instrument exposure,Hard,0%,0%,Portfolio prohibits all FX exposure. Even hedged FX bonds introduce basis risk and operational complexity.
SAA-LIQ,Strategic Allocation,Liquidity bucket,Liquidity allocation %,Target,35%,55%,Strategic centre 45% with permitted range 40-50%. Hard floor 35% and ceiling 55%.
SAA-COR,Strategic Allocation,Core Reserve bucket,Core Reserve allocation %,Target,30%,50%,Strategic centre 40% with permitted range 35-45%. Hard floor 30% and ceiling 50%.
SAA-ENH,Strategic Allocation,Enhanced/ESG bucket,Enhanced/ESG allocation %,Target,5%,25%,Strategic centre 15% with permitted range 10-20%. Hard floor 5% and ceiling 25%.
```

---

*End of Constraint Book.*
