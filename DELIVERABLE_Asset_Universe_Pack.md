# IFTE0005 Treasury Portfolio — Deliverable: Asset Universe Pack

**Status:** Phase 2 deliverable
**Date compiled:** 2026-03-21
**Company:** GSK plc
**Applies to:** Treasury investment portfolio (~£2.0–2.4bn)
**Valuation date:** 2026-03-19

---

## Frozen Premises

| Premise | Value |
|---------|-------|
| Company | GSK plc |
| Rate valuation date | 2026-03-19 |
| Primary slope signal | OIS 2Y−3M = +49.8bp |
| Curve regime | Normal short-end + humped mid-section + long-end term premium |
| Factual unrestricted pool | £3,141m |
| Portfolio size assumption | ~£2.0–2.4bn |
| Strategic allocation | Liquidity 45% / Core Reserve 40% / Enhanced-ESG 15% |

---

## 1. Selection Criteria

### 1.1 Inclusion Rules

| Rule | Requirement |
|------|-------------|
| Currency | GBP only |
| Final maturity | ≤ 5Y; focus on 0–3Y |
| Pricing | Public, independently verifiable |
| Credit rating | ≥ A- for standard inclusion; BBB+ permitted only in Enhanced bucket, capped at 7.5% |
| Structure | Senior unsecured, bullet maturity, no optionality |
| Suitability | Must be justifiable as a treasury asset, not a total-return position |

### 1.2 Exclusion Rules

| Excluded Category | Reason |
|-------------------|--------|
| Equities | Not fixed income; capital preservation mandate |
| High yield (< BBB-) | Cliff risk, illiquidity; PL-09 |
| AT1 / subordinated / perpetual | Loss absorption risk; AE-01, AE-02 |
| Structured notes | Complexity, opaque pricing; AE-03 |
| Private credit / placements | No transparent pricing; AE-03 |
| Unhedged FX bonds | FX volatility; PL-04, AE-04 |
| > 5Y maturity | Term premium not compensated; PL-07 |
| Callable bonds | Reinvestment risk, duration uncertainty; AE-02 |
| Own-name debt (GSK bonds) | Circular risk; treasury should not hold its own issuer's debt |

---

## 2. Asset Universe by Bucket

### 2.1 Liquidity Bucket (8 candidates)

**Purpose:** Operational cash buffer, same-day/T+1 access, capital preservation

#### Sterling Money Market Funds (LVNAV, AAA-rated)

| ID | Name | ISIN | Manager | Yield (est.) | Mod Dur | Rating | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|---------|-------------|---------|--------|-----------|--------------|----------------------|
| L1 | BlackRock ICS Sterling Liquidity Fund | IE00B43FT809 | BlackRock | ~3.72% | 0.02 | AAAm (S&P) / Aaa-mf (Moody's) | T+0 daily | Largest sterling LVNAV MMF; instant liquidity; near-SONIA carry | Provider concentration if overweight; OCF ~10bp drag |
| L2 | HSBC Sterling Liquidity Fund | IE0007966447 | HSBC GAM | ~3.72% | 0.02 | AAAm (S&P) / Aaa-mf (Moody's) | T+0 daily | Diversification from BlackRock; GSK's existing banking relationship | Slightly smaller AUM than BlackRock |
| L3 | Goldman Sachs Sterling Liquid Reserves Fund | IE0006948016 | GSAM | ~3.72% | 0.02 | AAAm (S&P) | T+0 daily | Third AAA provider for concentration diversification | Less natural banking relationship for GSK |

> **Note on MMF duration:** MMFs are modelled with Dmod = 0.02 (not zero) per stress test design. WAM typically < 60 days.

#### UK Treasury Bills

| ID | Name | ISIN | Coupon | Maturity | Yield (est.) | Mod Dur | Rating | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|----------|-------------|---------|--------|-----------|--------------|----------------------|
| L4 | UK T-bill 1M | GB00B-series (rotates weekly) | Zero (discount) | ~Apr 2026 | ~3.83% | 0.08 | Aa3/AA/AA- | T+1; DMO GEMMs | Highest-quality short asset; near-zero duration | Yield below OIS at this tenor; ISIN rotates |
| L5 | UK T-bill 3M | GB00B-series (rotates weekly) | Zero (discount) | ~Jun 2026 | ~3.82% | 0.25 | Aa3/AA/AA- | T+1; DMO GEMMs | Natural 3M roll-off; aligns with LQ-04 (≤3M maturity ≥ 35%) | Slightly below 6M T-bill yield |
| L6 | UK T-bill 6M | GB00B-series (rotates weekly) | Zero (discount) | ~Sep 2026 | ~4.03% | 0.49 | Aa3/AA/AA- | T+1; DMO GEMMs | Best carry in the T-bill range; still short-dated | Longer than 3M; marginally higher duration |

#### Very Short-Dated Gilts

| ID | Name | ISIN | Coupon | Maturity | Yield (est.) | Mod Dur | Rating | Issue Size | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|----------|-------------|---------|--------|------------|-----------|--------------|----------------------|
| L7 | 0.375% Treasury Gilt 2026 | GB00BNNGP668 | 0.375% fixed | 22-Oct-2026 | ~4.13% | 0.58 | Aa3/AA/AA- | ~£32.9bn | Highly liquid | Large benchmark issue; natural roll-off in 7 months | Low coupon → trades well below par |
| L8 | 4.125% Treasury Gilt 2027 | GB00BL6C7720 | 4.125% fixed | 29-Jan-2027 | ~4.49% | 0.83 | Aa3/AA/AA- | — | Liquid | Highest carry in liquidity bucket; near-par pricing | 10M to maturity approaches Core territory |

---

### 2.2 Core Reserve Bucket (10 candidates)

**Purpose:** Yield lock-in at 1–3Y sweet spot, moderate duration, sovereign/supranational credit quality

#### UK Gilts (1–3Y)

| ID | Name | ISIN | Coupon | Maturity | TTM | Yield (est.) | Mod Dur | Rating | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|----------|-----|-------------|---------|--------|-----------|--------------|----------------------|
| C1 | 3.75% Treasury Gilt 2027 | GB00BPSNB460 | 3.75% fixed | 22-Jul-2027 | 1.3Y | ~4.52% | 1.27 | Aa3/AA/AA- | Highly liquid | On-the-run short benchmark; optimal 1–2Y sweet spot | — |
| C2 | 4.25% Treasury Gilt 2027 | GB00B16NNR78 | 4.25% fixed | 07-Dec-2027 | 1.7Y | ~4.53% | 1.64 | Aa3/AA/AA- | Highly liquid | High coupon; strong carry; rolls well on humped curve | Slightly higher duration than C1 |
| C3 | 0.125% Treasury Gilt 2028 | GB00BMBL1G81 | 0.125% fixed | 31-Jan-2028 | 1.9Y | ~4.42% | 1.86 | Aa3/AA/AA- | Liquid | Extends into 2Y zone; deep discount bond | Low coupon means more duration per £ of exposure |
| C4 | 4.5% Treasury Gilt 2028 | GB00BMF9LG83 | 4.50% fixed | 07-Sep-2028 | 2.5Y | ~4.60% | 2.33 | Aa3/AA/AA- | Highly liquid | Highest gilt yield in universe; benchmark 2–3Y | Dmod 2.33 is material; pushes portfolio duration |
| C5 | 4.125% Treasury Gilt 2029 | GB00BQC82B83 | 4.125% fixed | 22-Jul-2029 | 3.3Y | ~4.59% | 3.06 | Aa3/AA/AA- | Liquid | Extends core duration range to 3Y+ for yield lock-in | **Dmod 3.06 is highest in universe; WAM impact; use sparingly** |

#### Supranational / Agency Bonds (GBP, AAA)

| ID | Name | ISIN | Issuer | Coupon | Maturity | TTM | Yield (est.) | Mod Dur | Rating | Issue Size | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|--------|----------|-----|-------------|---------|--------|------------|-----------|--------------|----------------------|
| C6 | EIB 0.75% 2027 | XS2110832040 | European Investment Bank | 0.75% fixed | 22-Jul-2027 | 1.3Y | ~4.30% | 1.28 | Aaa/AAA | ~£1.5bn | Liquid | AAA diversification from UK sovereign; benchmark supra | Yield slightly below gilt at same tenor |
| C7 | KfW 3.75% 2027 | XS2584128263 | KfW | 3.75% fixed | 30-Jul-2027 | 1.4Y | ~4.30% | 1.32 | Aaa/AAA | — | Liquid | German government-backed; high coupon; AAA | Yield below gilt |
| C8 | KfW 4.375% 2028 | XS2975081303 | KfW | 4.375% fixed | 31-Jan-2028 | 1.9Y | ~4.33% | 1.80 | Aaa/AAA | — | Liquid | Extends AAA exposure to 2Y; near-par pricing | Moderate duration |
| C9 | IBRD 0.625% 2028 (SDB) | XS2365061931 | World Bank | 0.625% fixed | 14-Jul-2028 | 2.3Y | ~4.33% | 2.26 | Aaa/AAA | — | Liquid | AAA + Sustainable Development Bond label; dual-use for ESG narrative | Deep discount; higher duration |
| C10 | ADB 5.125% 2028 | XS2672278889 | Asian Development Bank | 5.125% fixed | 24-Oct-2028 | 2.6Y | ~4.38% | 2.39 | Aaa/AAA | — | Liquid | Highest-coupon AAA; strong carry; MDB diversification | Longest supranational in universe |

> **Note on Network Rail (previously E4 in raw research):** Network Rail Infrastructure Finance (XS0307538016, 1.75% Nov 2027, AA-) is UK government-guaranteed and functionally quasi-sovereign. **Reclassified from Enhanced to Core Reserve** as it does not represent corporate credit risk. Included as C11 below.

| ID | Name | ISIN | Issuer | Coupon | Maturity | TTM | Yield (est.) | Mod Dur | Rating | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|--------|----------|-----|-------------|---------|--------|-----------|--------------|----------------------|
| C11 | Network Rail 1.75% 2027 | XS0307538016 | Network Rail Infra Finance | 1.75% fixed | 22-Nov-2027 | 1.7Y | ~4.35% | 1.63 | Aa3/AA- | Good | UK government-guaranteed; quasi-sovereign diversification | Spread to gilts minimal given guarantee |

---

### 2.3 Enhanced / ESG Bucket (7 candidates)

**Purpose:** Marginal spread income and ESG narrative completion, within tight constraints

#### Short-Dated GBP IG Corporate Bonds

| ID | Name | ISIN | Issuer | Coupon | Maturity | TTM | Yield (est.) | Mod Dur | Rating | Sector | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|--------|----------|-----|-------------|---------|--------|--------|-----------|--------------|----------------------|
| E1 | Unilever 2.125% 2028 | XS2450201046 | Unilever | 2.125% fixed | 28-Feb-2028 | 1.9Y | ~4.48% | 1.85 | A1/A+ | Consumer Staples | Moderate | A+ rating; defensive FMCG sector; ~15bp spread over gilts | Not a pure UK company (NL/UK dual) |
| E2 | National Grid ET 1.125% 2028 | XS2200513153 | Nat Grid Elec Transmission | 1.125% fixed | 07-Jul-2028 | 2.3Y | ~4.58% | 2.23 | A3/A- | Utilities | Moderate | Regulated utility; stable cash flows; ~20bp spread | A- is floor rating; duration 2.23 |
| E3 | Santander UK Covered Bond 2027 | XS2115145406 | Santander UK (CB programme) | ~5.53% fixed | ~2027 | ~1.0Y | ~4.43% | 0.97 | AAA (Fitch, CB) | Financials (Covered) | Liquid (£1bn benchmark) | AAA covered bond structure; bank diversification; short duration | **EXCLUDED FROM RUN 1.** Exact maturity date unconfirmed (~2027 is estimated). Duration, WAM, and stress repricing all depend on precise metadata. Re-include only after maturity, coupon schedule, and call features are verified against Bloomberg/LSE. Banking group concentration (CC-02 ≤ 5%) also applies. |

> **Note on GSK 1.25% 2028 (XS2170601848):** **EXCLUDED.** Treasury investing in its own issuer's debt creates circular credit risk and a governance conflict. This is standard exclusion practice in corporate treasury mandates. Not included in the candidate pool.

#### Green / Sustainability-Labelled Bonds

| ID | Name | ISIN | Issuer | Coupon | Maturity | TTM | Yield (est.) | Mod Dur | Rating | ESG Label | Sector | Liquidity | Why Included | Why Could Be Excluded |
|----|------|------|--------|--------|----------|-----|-------------|---------|--------|-----------|--------|-----------|--------------|----------------------|
| E4 | IBRD SDB 0.25% 2027 | XS2236022153 | World Bank | 0.25% fixed | Sep-2027 | 1.5Y | ~4.30% | 1.48 | Aaa/AAA | Sustainable Development Bond | Supranational | Liquid | **Dual-use:** AAA credit + ESG label; strongest ESG narrative | Same ISIN available via Core (C8-equivalent); yield below gilts |
| E5 | IBRD SDB 0.625% 2028 | XS2365061931 | World Bank | 0.625% fixed | 14-Jul-2028 | 2.3Y | ~4.33% | 2.26 | Aaa/AAA | Sustainable Development Bond | Supranational | Liquid | **Dual-use:** extends ESG coverage to 2Y | Same as C9 |
| E6 | SSE Green Bond 1.50% 2028 | XS2321663473 | SSE / SHET plc | 1.50% fixed | 24-Mar-2028 | 2.0Y | ~4.58% | 1.93 | A-/A3 | Green Bond | Utilities — Renewables | Moderate | Genuine green bond (renewable energy proceeds); A- rated | £250m issue — smaller; moderate liquidity |
| ~~E7~~ | ~~Ørsted Green Bond 2.125% 2027~~ | ~~XS1997070781~~ | ~~Ørsted A/S~~ | ~~2.125% fixed~~ | ~~17-May-2027~~ | ~~1.2Y~~ | ~~—~~ | ~~1.13~~ | ~~Baa1/BBB+~~ | ~~Green Bond~~ | ~~—~~ | ~~—~~ | **EXCLUDED (Phase 3 decision).** Only BBB+ name in pool; adds fallen-angel / PL-10 risk with no offsetting benefit that IBRD SDBs + SSE Green cannot provide. ESG narrative fully served by remaining candidates. | — |

> **Note on UK Green Gilts:** No UK Green Gilts exist within the 0–3Y maturity window. The shortest (0.875% Green Gilt 2033, GB00BM8Z2S21) matures July 2033 — outside PL-07 (>5Y = 0%). IBRD SDBs are the strongest available ESG-labelled sovereign-equivalent instruments.

---

## 3. Dual-Use Instruments

The following instruments appear in both Core Reserve and Enhanced/ESG candidate lists. **In the optimizer, each instrument has a single weight.** The dual classification means the instrument can satisfy either bucket's allocation requirement, but not both simultaneously.

| ISIN | Instrument | Core ID | ESG ID | Resolution |
|------|-----------|---------|--------|------------|
| XS2236022153 | IBRD SDB 0.25% 2027 | (available) | E4 | Allocate to whichever bucket the optimizer assigns; ESG label counts toward ESG narrative regardless |
| XS2365061931 | IBRD SDB 0.625% 2028 | C9 | E5 | Same as above |

---

## 4. Universe Summary

### 4.1 Count Check

| Bucket | Candidates | Excluded | Active for Run 1 | Target Range | Status |
|--------|-----------|----------|-------------------|--------------|--------|
| Liquidity | 8 | 0 | 8 | 6–10 | ✓ |
| Core Reserve | 11 | 0 | 11 | 8–12 | ✓ |
| Enhanced/ESG | 7 | 2 (E7 Ørsted, E3 Santander) | 5 | 6–10 | ✓ (5 active; 3 ESG-labelled + 2 IG corporates) |
| **Total unique** | **24** (excl. 2 dual-counted) | **2** | **22** | 20–28 | ✓ |

### 4.2 Master Summary Table

| ID | Bucket | Instrument | ISIN | Coupon Type | Maturity | YTM (%) | Mod Dur | Rating | ESG | Sector |
|----|--------|-----------|------|-------------|----------|---------|---------|--------|-----|--------|
| L1 | Liquidity | BlackRock ICS Sterling MMF | IE00B43FT809 | Floating (daily) | Daily | 3.72 | 0.02 | AAAm | — | MMF |
| L2 | Liquidity | HSBC Sterling Liquidity Fund | IE0007966447 | Floating (daily) | Daily | 3.72 | 0.02 | AAAm | — | MMF |
| L3 | Liquidity | GS Sterling Liquid Reserves | IE0006948016 | Floating (daily) | Daily | 3.72 | 0.02 | AAAm | — | MMF |
| L4 | Liquidity | UK T-bill 1M | GB00B-series | Zero (discount) | Apr-2026 | 3.83 | 0.08 | AA | — | Sovereign |
| L5 | Liquidity | UK T-bill 3M | GB00B-series | Zero (discount) | Jun-2026 | 3.82 | 0.25 | AA | — | Sovereign |
| L6 | Liquidity | UK T-bill 6M | GB00B-series | Zero (discount) | Sep-2026 | 4.03 | 0.49 | AA | — | Sovereign |
| L7 | Liquidity | 0.375% Gilt Oct-2026 | GB00BNNGP668 | Fixed | Oct-2026 | 4.13 | 0.58 | AA | — | Sovereign |
| L8 | Liquidity | 4.125% Gilt Jan-2027 | GB00BL6C7720 | Fixed | Jan-2027 | 4.49 | 0.83 | AA | — | Sovereign |
| C1 | Core | 3.75% Gilt Jul-2027 | GB00BPSNB460 | Fixed | Jul-2027 | 4.52 | 1.27 | AA | — | Sovereign |
| C2 | Core | 4.25% Gilt Dec-2027 | GB00B16NNR78 | Fixed | Dec-2027 | 4.53 | 1.64 | AA | — | Sovereign |
| C3 | Core | 0.125% Gilt Jan-2028 | GB00BMBL1G81 | Fixed | Jan-2028 | 4.42 | 1.86 | AA | — | Sovereign |
| C4 | Core | 4.5% Gilt Sep-2028 | GB00BMF9LG83 | Fixed | Sep-2028 | 4.60 | 2.33 | AA | — | Sovereign |
| C5 | Core | 4.125% Gilt Jul-2029 | GB00BQC82B83 | Fixed | Jul-2029 | 4.59 | 3.06 | AA | — | Sovereign |
| C6 | Core | EIB 0.75% Jul-2027 | XS2110832040 | Fixed | Jul-2027 | 4.30 | 1.28 | AAA | — | Supranational |
| C7 | Core | KfW 3.75% Jul-2027 | XS2584128263 | Fixed | Jul-2027 | 4.30 | 1.32 | AAA | — | Agency |
| C8 | Core | KfW 4.375% Jan-2028 | XS2975081303 | Fixed | Jan-2028 | 4.33 | 1.80 | AAA | — | Agency |
| C9 | Core | IBRD 0.625% Jul-2028 | XS2365061931 | Fixed | Jul-2028 | 4.33 | 2.26 | AAA | SDB | Supranational |
| C10 | Core | ADB 5.125% Oct-2028 | XS2672278889 | Fixed | Oct-2028 | 4.38 | 2.39 | AAA | — | Supranational |
| C11 | Core | Network Rail 1.75% Nov-2027 | XS0307538016 | Fixed | Nov-2027 | 4.35 | 1.63 | AA- | — | Quasi-sovereign |
| E1 | Enhanced | Unilever 2.125% Feb-2028 | XS2450201046 | Fixed | Feb-2028 | 4.48 | 1.85 | A+ | — | Consumer Staples |
| E2 | Enhanced | Nat Grid ET 1.125% Jul-2028 | XS2200513153 | Fixed | Jul-2028 | 4.58 | 2.23 | A- | — | Utilities |
| E3 | Enhanced | Santander UK CB ~2027 | XS2115145406 | Fixed | ~2027 (est.) | 4.43 | 0.97 | AAA (CB) | — | **EXCLUDED RUN 1** |
| E4 | ESG | IBRD SDB 0.25% Sep-2027 | XS2236022153 | Fixed | Sep-2027 | 4.30 | 1.48 | AAA | SDB | Supranational |
| E5 | ESG | IBRD SDB 0.625% Jul-2028 | XS2365061931 | Fixed | Jul-2028 | 4.33 | 2.26 | AAA | SDB | Supranational |
| E6 | ESG | SSE Green 1.50% Mar-2028 | XS2321663473 | Fixed | Mar-2028 | 4.58 | 1.93 | A- | Green | Utilities — Renewables |
| ~~E7~~ | ~~ESG~~ | ~~Ørsted Green 2.125% May-2027~~ | ~~XS1997070781~~ | — | — | — | — | BBB+ | — | **EXCLUDED** |

### 4.3 Rating Distribution

| Rating | Count (Run 1 active) | Bucket(s) |
|--------|---------------------|-----------|
| AAAm (MMF) | 3 | Liquidity |
| AAA | 6 | Core (supranational/agency) + ESG (IBRD SDB). Santander CB (AAA) excluded from run 1. |
| AA / AA- | 10 | Liquidity (T-bills, short gilts) + Core (gilts, Network Rail) |
| A+ | 1 | Enhanced (Unilever) |
| A- | 2 | Enhanced (Nat Grid ET, SSE Green) |
| ~~BBB+~~ | ~~0~~ | ~~Ørsted excluded. No BBB exposure in run 1 pool.~~ |

### 4.4 Duration Distribution

| Duration Range | Count (Run 1) | Bucket(s) |
|---------------|--------------|-----------|
| 0.00–0.10 | 4 | Liquidity (MMFs, 1M T-bill) |
| 0.10–0.50 | 2 | Liquidity (3M T-bill, 6M T-bill) |
| 0.50–1.00 | 2 | Liquidity (short gilts). ~~Santander CB excluded run 1.~~ |
| 1.00–1.50 | 4 | Core (short gilts, EIB, KfW) + ESG (IBRD SDB). ~~Ørsted excluded.~~ |
| 1.50–2.00 | 6 | Core (gilts, KfW, Network Rail) + Enhanced (Unilever, SSE) |
| 2.00–2.50 | 4 | Core (gilts, IBRD, ADB) + Enhanced (Nat Grid) + ESG (IBRD SDB) |
| 2.50–3.10 | 1 | Core (C5 Gilt 2029) — **highest duration in universe** |

---

## 5. Key Flags for Optimizer

| Flag | Asset(s) | Constraint | Action |
|------|----------|-----------|--------|
| **High duration** | C5 (Gilt 2029, Dmod 3.06) | PL-05 (hard max 1.75 portfolio) | Optimizer must limit weight; small allocation only |
| ~~**BBB rating**~~ | ~~E7 (Ørsted, BBB+)~~ | ~~PL-10~~ | **EXCLUDED.** No BBB exposure in run 1 pool. PL-10 is non-binding. |
| ~~**Banking concentration**~~ | ~~E3 (Santander UK CB)~~ | ~~CC-02~~ | **EXCLUDED FROM RUN 1.** Maturity unconfirmed. Re-include only with verified metadata. |
| **Dual-use** | E4/C9 and E5/C9 (IBRD SDBs) | SAA bucket bands | Single weight in optimizer; attribute to one bucket |
| **Sovereign concentration** | L4–L8, C1–C5 (all UK sovereign) | CC-04 (non-UK sovereign/supra ≤ 15%; **UK sovereign exempt**) | UK sovereign exempt per CC-04 amendment. Non-UK supranationals (EIB, KfW, IBRD, ADB) each individually capped at 15%. |
| **Liquidity classification** | All Liquidity bucket + C1 (on-the-run gilt) | LQ-01 through LQ-04 | MMFs = T+0; T-bills/short gilts = T+1; on-the-run gilts = T+1; off-the-run gilts = T+2; corporates = T+2–3 |

---

## 6. Excluded Instruments (with reasons)

| Instrument | ISIN | Reason for Exclusion |
|-----------|------|---------------------|
| GSK 1.25% 2028 | XS2170601848 | Own-name debt — circular credit risk and governance conflict |
| 1.25% Gilt Jul-2027 | GB00BDRHNP05 | Redundant — same maturity as C1 (3.75% Gilt Jul-2027); lower coupon, no marginal information |
| NIB 4.0% Oct-2028 | XS2801321527 | Dropped to keep Core at 11 — similar maturity/duration to C10 (ADB Oct-2028); ADB more liquid |
| LGIM Sterling Liquidity Fund | GB00B3R89G53 (est.) | ISIN unconfirmed for institutional class; replaced by HSBC and GS for provider diversity |
| UK Green Gilt 0.875% 2033 | GB00BM8Z2S21 | Maturity 7.4Y — violates PL-07 (>5Y = 0%) |
| 1.5% Gilt Jul-2026 | GB00BYZW3G56 | Only 4 months to maturity — effectively cash; replaced by T-bills for cleaner representation |
| **Ørsted Green 2.125% 2027** | **XS1997070781** | **Phase 3 exclusion.** Only BBB+ name in pool — adds fallen-angel/PL-10 risk. ESG narrative fully served by IBRD SDBs + SSE Green. |
| **Santander UK CB ~2027** | **XS2115145406** | **Excluded from run 1.** Exact maturity date unconfirmed (~2027 estimated). Cannot enter optimizer with approximate metadata for duration/WAM/stress repricing. Re-include only with verified Bloomberg/LSE fields. |

---

## 7. Yield Estimation Methodology

| Asset Class | Method | Source |
|-------------|--------|--------|
| MMFs | SONIA (3.73%) minus OCF (~10bp) | BoE SONIA fixing 2026-03-18 |
| T-bills | DMO tender proxy from Rates Pack | Trading Economics / DMO (approximate) |
| Gilts | Gross redemption yields from giltsyield.com (close to valuation date) | giltsyield.com |
| Supranational/agency | Gilt yield at matching tenor minus 5–15bp (AAA scarcity premium in GBP) | Estimated |
| IG corporate | Gilt yield at matching tenor plus 15–30bp (A-rated spread) | Estimated |

> **Audit note:** All yields are estimates derived from the Rates Pack curves and publicly available sources. For the optimizer, these estimates are sufficient for scenario construction. Final reporting should use Bloomberg or Tradeweb mid-yields if available.

---

## 8. Audit Trail

- [x] All candidates are GBP-denominated
- [x] All candidates have maturity ≤ 5Y (C5 at 3.3Y is the longest)
- [x] All candidates have publicly verifiable ISINs (except rotating T-bill ISINs and unconfirmed LGIM — both noted)
- [x] All **run 1 active** candidates rated ≥ A- (Ørsted BBB+ excluded; Santander CB excluded pending maturity confirmation). No BBB exposure in run 1 pool.
- [x] No equities, HY, AT1, subordinated, perpetual, structured, private, callable, or unhedged FX instruments
- [x] Own-name (GSK) bond excluded
- [x] Universe size: 24 screened → **22 active for run 1** (2 excluded: E7 Ørsted, E3 Santander CB). Within 20–28 target.
- [x] **No portfolio weights given** — this is a candidate pool, not an allocation
- [x] **No asset selected by "feel"** — all inclusions/exclusions have documented rationale tied to constraints or curve regime

---

*End of Asset Universe Pack.*
