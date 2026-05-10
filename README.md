# IFTE0005 Group Project — GSK plc Treasury Portfolio

> UCL MSc Finance / IFTE0005 Treasury & Investment Management
> Company: **GSK plc** | Portfolio size: ~£2.0–2.4bn | Valuation date: 2026-03-19
> Final report: [`GSK_Treasury_Portfolio_Board_Report.docx`](./GSK_Treasury_Portfolio_Board_Report.docx)
> Code: [`treasury_optimizer.py`](./treasury_optimizer.py) — single-file CVaR + MinVar + stress-test pipeline (Python / CVXPY)
> License: MIT (with Bank of England data attribution — see [`LICENSE`](./LICENSE))

---

## 1. How to Open Each File

| File type | Open with |
|-----------|-----------|
| `.docx` | Microsoft Word (or Google Docs / LibreOffice) |
| `.pdf` | Any PDF reader (Preview on Mac, Adobe, browser) |
| `.xlsx` | Microsoft Excel (or Google Sheets) |
| `.csv` | Excel, Google Sheets, or any text editor |
| `.py` | Any text editor or IDE (VS Code recommended) |
| `.md` | Any text editor, VS Code (with Markdown preview), or view on GitHub |
| `.log` | Any text editor |

---

## 2. Project Structure

```
group_project/
│
├── GSK_Treasury_Portfolio_Board_Report.docx   ← FINAL SUBMISSION (Word)
├── DELIVERABLE_Board_Report.md                ← Same report in Markdown
├── 项目流程说明.docx                            ← Project guide (Chinese)
├── README.md                                  ← This file
│
├── ── Source Data (Bank of England) ──────────
├── data_OIS_daily_2026-03.xlsx                ← SONIA/OIS daily spot curve
├── data_GLC_Nominal_daily_2026-03.xlsx        ← UK gilt nominal daily spot curve
│
├── ── Optimizer Inputs ───────────────────────
├── universe_master.csv                        ← 23-asset eligible universe
├── constraint_matrix.csv                      ← Portfolio constraints
├── scenario_matrix.csv                        ← 8 optimizer + 6 stress scenarios
│
├── ── Optimizer Code ─────────────────────────
├── treasury_optimizer.py                      ← Main Python script (~1100 lines)
│
├── ── Optimizer Outputs ──────────────────────
├── results_portfolio_weights.csv              ← Final portfolio (20 positions)
├── results_stress_tests.csv                   ← ST-01 to ST-06 results
├── optimizer_run1_output.log                  ← Full console output from run
│
├── ── Working Documentation ──────────────────
├── DELIVERABLE_Company_Pack_and_Rates_Pack.md ← GSK financials + yield curve analysis
├── DELIVERABLE_Asset_Universe_Pack.md         ← Asset selection rationale
├── DELIVERABLE_Constraint_Book.md             ← 31 constraints specification
├── DELIVERABLE_Optimizer_and_Stress_Design.md ← Optimizer design document
├── asset_universe.md                          ← Universe construction notes
│
├── ── Other ──────────────────────────────────
├── IFTE0005 Group Project.pdf                 ← Coursework brief
└── create_report.js                           ← Script that generated the .docx (ignore)
```

---

## 3. Source Data — Where It Comes From

### `data_OIS_daily_2026-03.xlsx` — SONIA/OIS Spot Curve

| Item | Detail |
|------|--------|
| **Source** | Bank of England — OIS daily yield curve data |
| **Download URL** | https://www.bankofengland.co.uk/statistics/yield-curves |
| **Page** | Select "OIS spot curve", daily, March 2026 |
| **Sheet used** | `4. spot curve` |
| **Structure** | Row 4 = maturities (0.5Y, 1Y, 1.5Y, …, 25Y); Rows 5+ = daily spot rates |
| **Used for** | Risk-free discount curve; carry and roll-down calculation; rate shock interpolation |

### `data_GLC_Nominal_daily_2026-03.xlsx` — UK Gilt Nominal Spot Curve

| Item | Detail |
|------|--------|
| **Source** | Bank of England — GLC Nominal daily yield curve data |
| **Download URL** | https://www.bankofengland.co.uk/statistics/yield-curves |
| **Page** | Select "Nominal spot curve", daily, March 2026 |
| **Sheet used** | `4. spot curve` |
| **Structure** | Row 4 = maturities (0.5Y, 1Y, …, 40Y); Rows 5+ = daily spot rates |
| **Used for** | Gilt pricing reference; spread calculation vs OIS curve |

### How to re-download (if needed)

1. Go to https://www.bankofengland.co.uk/statistics/yield-curves
2. Under "Yield curve data", select:
   - **Curve type**: "Nominal spot curve" (for GLC) or "OIS spot curve" (for OIS)
   - **Frequency**: Daily
   - **Date range**: March 2026
3. Click "Download data (xlsx)"

---

## 4. How to Run the Optimizer

### Prerequisites

| Software | Version | Install |
|----------|---------|---------|
| Python | 3.10 or higher | https://www.python.org/downloads/ |
| numpy | any recent | `pip install numpy` |
| cvxpy | any recent | `pip install cvxpy` |

No other packages are needed — the script uses only `numpy`, `cvxpy`, and Python standard library (`os`, `re`, `csv`, `math`, `warnings`, `itertools`).

### Step-by-step

```bash
# 1. Open a terminal and navigate to the project folder
cd /path/to/group_project

# 2. (Optional) Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install numpy cvxpy

# 4. Run the optimizer
python3 treasury_optimizer.py
```

### What happens when you run it

The script will:

1. **Load data** — reads `universe_master.csv`, `constraint_matrix.csv`, `scenario_matrix.csv`
2. **De-duplicate** — drops E5 (duplicate ISIN with C9), leaving 23 active assets
3. **Build return model** — calculates carry, roll-down, and expected loss for each asset
4. **Run CVaR optimizer** — solves the Mean-CVaR problem with L2 concentration penalty
5. **Run MinVar benchmark** — solves a Constrained Minimum Variance for comparison
6. **Run 6 stress tests** — ST-01 through ST-06 with post-stress constraint checking
7. **Write results** — outputs `results_portfolio_weights.csv` and `results_stress_tests.csv`
8. **Print summary** — full console output (same content as `optimizer_run1_output.log`)

Expected runtime: **~5–15 seconds** on any modern laptop.

### Expected console output (abbreviated)

```
SECTION 1: DATA LOADING
  [DEDUP] Dropping E5 (IBRD SDB 0.625% 2028) — same ISIN as C9
  Active assets after exclusion and dedup: 23
  ...

SECTION 2: RETURN MODEL
  ...

SECTION 3: CVaR OPTIMIZATION
  Solver status: optimal
  ...

SECTION 4: MINIMUM VARIANCE BENCHMARK
  ...

SECTION 5: STRESS TESTING
  ST-01 Parallel rates +100bp    -0.9990%   PASS
  ST-02 Parallel rates -100bp    +0.9992%   PASS
  ST-03 Bear steepener           -0.6116%   PASS
  ST-04 IG spread +100bp         -0.0436%   PASS
  ST-05 Combined adverse         -0.7929%   FAIL
  ST-06 Downgrade / fallen angel -0.0000%   PASS

FINAL SUMMARY
  Portfolio Carry:    4.172%
  Portfolio Duration: 0.9991
  CVaR 95%:          -1.0582%
  T+1 Liquidity:     72.52%

OPTIMISATION COMPLETE
```

### Key configuration parameters (top of `treasury_optimizer.py`)

| Variable | Value | Meaning |
|----------|-------|---------|
| `C_MIN` | `0.04` | 4.00% minimum carry floor |
| `CVAR_ALPHA` | `0.95` | 95th percentile CVaR confidence |
| `LAMBDA_L2` | `0.02` | L2 concentration penalty weight |
| `MU_D` | `5.0` | Duration soft-penalty coefficient |
| `MU_F` | `2.0` | Fixed-rate soft-penalty coefficient |
| `MU_FL` | `2.0` | Floating-rate soft-penalty coefficient |
| `DUR_HARD_MAX` | `1.75` | Hard max portfolio duration |
| `WAM_HARD_MAX` | `2.5` | Hard max weighted average maturity (years) |

### Note on file paths

`BASE_DIR` is automatically detected from the script's own location:

```python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
```

This means the script runs unchanged on any machine after `git clone` — no editing required.

---

## 5. Input Files — What Each CSV Contains

### `universe_master.csv` — Asset Universe (23 assets)

| Column | Example | Description |
|--------|---------|-------------|
| `asset_id` | L1, C3, E4 | Unique ID (L=Liquidity, C=Core, E=Enhanced) |
| `bucket` | liquidity | Which bucket: liquidity / core / enhanced |
| `name` | BlackRock ICS Sterling Liquidity Fund | Full instrument name |
| `issuer` | BlackRock | Issuer name |
| `coupon_type` | floating / fixed / zero | Coupon classification |
| `coupon_rate` | 0.0375 | Annual coupon rate (decimal) |
| `maturity_date` | 2027-07-22 | Maturity date (or "perpetual" for MMFs) |
| `ttm_years` | 1.34 | Time to maturity in years |
| `ytm_pct` | 4.52 | Yield to maturity (%) |
| `mod_duration` | 1.27 | Modified duration |
| `rating_sp` | AA | S&P credit rating |
| `sector` | sovereign / supranational / agency / corporate / mmf | Sector classification |
| `esg_label` | (blank) or "Sustainable Development Bond" | ESG label if applicable |

### `constraint_matrix.csv` — Constraint Book

Each row defines one constraint with columns:
- `constraint_id` — e.g. PL-01, LQ-04, CC-06
- `constraint_type` — hard / soft / target
- `description` — what the constraint requires
- `limit_value` — numerical bound
- `business_rationale` — why this constraint exists

### `scenario_matrix.csv` — Scenarios (14 total)

| Column | Description |
|--------|-------------|
| `scenario_id` | S1–S8 (optimizer) or ST-01–ST-06 (stress only) |
| `type` | `optimizer`, `optimizer/stress`, or `stress_only` |
| `short_rate_shock_bp` | Short-end rate shock in basis points |
| `long_rate_shock_bp` | Long-end rate shock in basis points |
| `ig_spread_shock_bp` | Investment-grade credit spread shock |
| `liquidity_draw_pct` | Forced liquidation (only ST-05 = 10%) |
| `probability_weight` | Scenario weight for optimizer (S1–S8 sum to 1.0) |

---

## 6. Output Files — What the Optimizer Produces

### `results_portfolio_weights.csv`

One row per asset (23 rows). Key columns:
- `cvar_weight_pct` — CVaR optimal portfolio weight (the recommended portfolio)
- `minvar_weight_pct` — MinVar benchmark weight (for comparison only)
- Assets with 0% weight were excluded by the optimizer (e.g. all 3 corporates)

### `results_stress_tests.csv`

One row per stress test (6 rows):

| scenario_id | portfolio_mtm_change_pct | all_constraints_pass |
|-------------|-------------------------|----------------------|
| ST-01 | -0.999% | True |
| ST-02 | +0.999% | True |
| ST-03 | -0.612% | True |
| ST-04 | -0.044% | True |
| ST-05 | -0.793% | **False** |
| ST-06 | -0.000% | True |

ST-05 is the only failure — this is documented and accepted in the Board Report (Section 4, Decision 2).

---

## 7. Quick Start for Teammates

**If you just want to read the report:**
→ Open `GSK_Treasury_Portfolio_Board_Report.docx` in Word

**If you want to understand the project flow:**
→ Open `项目流程说明.docx` in Word (Chinese)

**If you want to re-run the optimizer:**
```bash
pip install numpy cvxpy
python3 treasury_optimizer.py
```

**If you want to check the data sources:**
→ Open the `.xlsx` files in Excel — both downloaded from the Bank of England yield curve page

**If you want to read the detailed methodology:**
→ Open `DELIVERABLE_Optimizer_and_Stress_Design.md` in VS Code or any text editor
