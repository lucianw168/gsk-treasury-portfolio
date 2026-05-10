#!/usr/bin/env python3
"""
GSK Treasury Portfolio Optimizer
=================================
UCL IFTE0005 Group Project — March 2026

Single self-contained script that:
  1. Reads universe_master.csv, constraint_matrix.csv, scenario_matrix.csv
  2. Builds asset metadata and return inputs
  3. Constructs a scenario-loss matrix
  4. Solves CVaR-optimal portfolio (Rockafellar-Uryasev) with soft penalties
  5. Solves MinVar benchmark for comparison
  6. Runs all stress tests (ST-01 through ST-06) with layered output
  7. Exports results to CSV
"""

import os
import re
import csv
import math
import warnings
from itertools import combinations

import numpy as np

try:
    import cvxpy as cp
except ImportError:
    raise SystemExit("cvxpy is required. Install with: pip install cvxpy")

# ---------------------------------------------------------------------------
# 0. Paths — auto-detect from script location (portable across machines)
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UNIVERSE_CSV = os.path.join(BASE_DIR, "universe_master.csv")
CONSTRAINT_CSV = os.path.join(BASE_DIR, "constraint_matrix.csv")
SCENARIO_CSV = os.path.join(BASE_DIR, "scenario_matrix.csv")
OUT_WEIGHTS = os.path.join(BASE_DIR, "results_portfolio_weights.csv")
OUT_STRESS = os.path.join(BASE_DIR, "results_stress_tests.csv")

# ---------------------------------------------------------------------------
# Frozen parameters
# ---------------------------------------------------------------------------
C_MIN = 0.04            # 4.00 %
CVAR_ALPHA = 0.95       # 95 % confidence
LAMBDA_L2 = 0.02        # L2 concentration penalty
MU_D = 5.0              # duration soft-penalty coefficient
MU_F = 2.0              # fixed-rate soft-penalty coefficient
MU_FL = 2.0             # floating-rate soft-penalty coefficient
DUR_HARD_MAX = 1.75
WAM_HARD_MAX = 2.5
HORIZON_DAYS = 180      # 6-month horizon for optimizer scenarios

# =========================================================================
# SECTION 1 — DATA LOADING
# =========================================================================
print("=" * 80)
print("SECTION 1: DATA LOADING")
print("=" * 80)


def read_csv(path):
    """Read CSV into list of dicts, stripping whitespace from keys/values."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            clean = {}
            for k, v in row.items():
                if k is None:
                    continue  # skip extra columns from misaligned CSVs
                k2 = k.strip()
                v2 = v.strip().strip('"') if isinstance(v, str) else v
                clean[k2] = v2
            rows.append(clean)
    return rows


universe_raw = read_csv(UNIVERSE_CSV)
constraints_raw = read_csv(CONSTRAINT_CSV)
scenarios_raw = read_csv(SCENARIO_CSV)

# Filter out excluded assets
assets_pre = [a for a in universe_raw if not a["name"].startswith("EXCLUDED")]

# Deduplicate by ISIN — C9 and E5 are the same bond (XS2365061931).
# Keep the Core version (C9) and drop the ESG duplicate (E5).
# The ESG label is preserved in metadata for narrative purposes.
# Only dedup on proper ISINs (12-char alphanumeric), not on placeholders like "GB00B-series".
seen_isins = {}
assets = []
for a in assets_pre:
    isin = a.get("isin", "").strip()
    aid = a.get("asset_id", "")
    # Only dedup on real ISINs (standard 12-char format, no wildcards/placeholders)
    is_real_isin = bool(isin) and len(isin) == 12 and isin.isalnum()
    if is_real_isin and isin in seen_isins:
        print(f"  [DEDUP] Dropping {aid} ({a['name'][:40]}) — same ISIN as {seen_isins[isin]}")
        continue
    if is_real_isin:
        seen_isins[isin] = aid
    assets.append(a)

n_assets = len(assets)
print(f"Active assets after exclusion and dedup: {n_assets}")
for i, a in enumerate(assets):
    print(f"  [{i:2d}] {a['asset_id']:5s}  {a['name'][:50]}")

# Parse constraints into a dict keyed by constraint_id
constraints = {}
for c in constraints_raw:
    cid = c["constraint_id"]
    lb = c.get("lower_bound", "").replace("%", "").replace("x", "").strip()
    ub = c.get("upper_bound", "").replace("%", "").replace("x", "").strip()
    constraints[cid] = {
        "description": c["description"],
        "parameter": c["parameter"],
        "limit_type": c["limit_type"],
        "lower": float(lb) / 100.0 if lb and lb not in ("", "A") else None,
        "upper": float(ub) / 100.0 if ub and ub not in ("", "A") else None,
        "raw_lower": c.get("lower_bound", ""),
        "raw_upper": c.get("upper_bound", ""),
    }

# Special handling for PL-08 (WAC rating floor = "A" => numeric 6)
constraints["PL-08"]["upper_numeric"] = 6.0

# Parse scenarios
opt_scenarios = []
stress_scenarios = []
for s in scenarios_raw:
    sid = s["scenario_id"]
    stype = s.get("type", "")
    # Parse spread shock — handle ST-06 special notation "150(BBB only)"
    spread_raw = s.get("ig_spread_shock_bp", "0")
    spread_match = re.match(r"([\d.]+)", spread_raw)
    spread_bp = float(spread_match.group(1)) if spread_match else 0.0
    is_bbb_only_spread = "BBB only" in spread_raw

    rec = {
        "id": sid,
        "name": s["scenario_name"],
        "type": stype,
        "short_bp": float(s.get("short_rate_shock_bp", 0) or 0),
        "long_bp": float(s.get("long_rate_shock_bp", 0) or 0),
        "spread_bp": spread_bp,
        "bbb_only_spread": is_bbb_only_spread,
        "liq_draw": float(s.get("liquidity_draw_pct", 0) or 0) / 100.0,
        "prob": float(s.get("probability_weight", 0) or 0),
        "mandatory": s.get("mandatory", "").strip().lower() == "yes",
    }
    if "optimizer" in stype:
        opt_scenarios.append(rec)
    if stype == "stress_only":
        stress_scenarios.append(rec)

print(f"\nOptimizer scenarios: {len(opt_scenarios)}")
for sc in opt_scenarios:
    print(f"  {sc['id']:5s}  {sc['name']:40s}  p={sc['prob']:.2f}")
print(f"Stress-test scenarios: {len(stress_scenarios)}")
for sc in stress_scenarios:
    print(f"  {sc['id']:6s}  {sc['name']}")

# =========================================================================
# SECTION 2 — ASSET CLASSIFICATION
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 2: ASSET CLASSIFICATION")
print("=" * 80)

# Rating mapping: S&P scale -> numeric (lower = better)
RATING_MAP = {
    "AAA": 1, "AAAm": 1, "Aaa": 1, "Aaa-mf": 1,
    "AA+": 2, "Aa1": 2,
    "AA": 3, "Aa2": 3, "Aa": 3,
    "AA-": 4, "Aa3": 4,
    "A+": 5, "A1": 5,
    "A": 6, "A2": 6,
    "A-": 7, "A3": 7,
    "BBB+": 8, "Baa1": 8,
    "BBB": 9, "Baa2": 9,
}


def parse_settlement(liq_str):
    """Return integer settlement days from string like 'T+0', 'T+1', 'T+2-3'."""
    if not liq_str:
        return 2  # default
    m = re.search(r"T\+(\d+)(?:\s*-\s*(\d+))?", liq_str)
    if m:
        if m.group(2):
            return int(m.group(2))  # take the longer end
        return int(m.group(1))
    return 2


def best_rating_numeric(a):
    """Return the best (lowest) numeric rating across Moody's, S&P, Fitch."""
    nums = []
    for col in ("rating_moodys", "rating_sp", "rating_fitch"):
        r = a.get(col, "").strip()
        if r in RATING_MAP:
            nums.append(RATING_MAP[r])
    if nums:
        return min(nums)
    # MMFs with AAAm/Aaa-mf
    for col in ("rating_moodys", "rating_sp"):
        r = a.get(col, "").strip()
        if r in RATING_MAP:
            nums.append(RATING_MAP[r])
    return min(nums) if nums else 6  # default A if unknown


# Build classification arrays
asset_ids = []
asset_names = []
buckets = []
issuers = []
sectors = []
coupon_types = []
ttm = np.zeros(n_assets)
ytm = np.zeros(n_assets)
mod_dur = np.zeros(n_assets)
rating_num = np.zeros(n_assets)
settlement_days = np.zeros(n_assets, dtype=int)
is_sovereign = np.zeros(n_assets, dtype=bool)
is_uk_sovereign = np.zeros(n_assets, dtype=bool)
is_supranational = np.zeros(n_assets, dtype=bool)
is_corporate = np.zeros(n_assets, dtype=bool)
is_mmf = np.zeros(n_assets, dtype=bool)
is_fixed = np.zeros(n_assets, dtype=bool)
is_floating = np.zeros(n_assets, dtype=bool)
is_enhanced_bucket = np.zeros(n_assets, dtype=bool)
is_liquidity_bucket = np.zeros(n_assets, dtype=bool)
is_core_bucket = np.zeros(n_assets, dtype=bool)
is_bbb = np.zeros(n_assets, dtype=bool)

for i, a in enumerate(assets):
    asset_ids.append(a["asset_id"])
    asset_names.append(a["name"])
    buckets.append(a["bucket"].strip())
    issuers.append(a["issuer"].strip())
    sec = a.get("sector", "").strip().strip('"')
    sectors.append(sec)
    ct = a.get("coupon_type", "").strip()
    coupon_types.append(ct)

    ttm[i] = float(a["ttm_years"]) if a["ttm_years"] else 0.0
    ytm[i] = float(a["ytm_pct"]) if a["ytm_pct"] else 0.0
    mod_dur[i] = float(a["mod_duration"]) if a["mod_duration"] else 0.0
    rating_num[i] = best_rating_numeric(a)
    # Settlement data: in this CSV the T+X values appear in the 'why_included'
    # column due to a field-alignment shift (liquidity_settlement is empty).
    # Try liquidity_settlement first, fall back to why_included.
    settle_str = a.get("liquidity_settlement", "")
    if not settle_str or "T+" not in settle_str:
        settle_str = a.get("why_included", "")
    settlement_days[i] = parse_settlement(settle_str)

    issuer = a["issuer"].strip()
    is_uk_sovereign[i] = issuer == "HM Treasury"
    is_sovereign[i] = is_uk_sovereign[i]  # only UK sovereign in this universe
    is_supranational[i] = any(
        kw in sec for kw in ("Supranational", "Agency", "Quasi-sovereign")
    )
    is_mmf[i] = sec == "MMF"
    is_corporate[i] = not is_sovereign[i] and not is_supranational[i] and not is_mmf[i]

    is_fixed[i] = "Fixed" in ct or "Zero" in ct
    is_floating[i] = "Floating" in ct

    bkt = a["bucket"].strip()
    is_enhanced_bucket[i] = bkt in ("Enhanced", "ESG")
    is_liquidity_bucket[i] = bkt == "Liquidity"
    is_core_bucket[i] = bkt == "Core"

    # BBB check
    sp = a.get("rating_sp", "").strip()
    is_bbb[i] = "BBB" in sp

print(f"\nClassification summary:")
print(f"  Sovereign (UK):     {is_sovereign.sum()}")
print(f"  Supranational/Agency: {is_supranational.sum()}")
print(f"  Corporate:          {is_corporate.sum()}")
print(f"  MMF:                {is_mmf.sum()}")
print(f"  Fixed coupon:       {is_fixed.sum()}")
print(f"  Floating coupon:    {is_floating.sum()}")
print(f"  Liquidity bucket:   {is_liquidity_bucket.sum()}")
print(f"  Core bucket:        {is_core_bucket.sum()}")
print(f"  Enhanced/ESG bucket: {is_enhanced_bucket.sum()}")
print(f"  BBB-rated:          {is_bbb.sum()}")

# =========================================================================
# SECTION 3 — RETURN INPUTS
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 3: RETURN INPUTS")
print("=" * 80)

carry = ytm / 100.0  # annualized

# Roll-down estimate
roll_down = np.zeros(n_assets)
for i in range(n_assets):
    if is_mmf[i] or ttm[i] <= 0.5:
        roll_down[i] = 0.0
    elif is_fixed[i]:
        roll_down[i] = mod_dur[i] * 0.0002  # ~2bp/6mo average

# Expected loss
expected_loss = np.zeros(n_assets)
for i in range(n_assets):
    if is_sovereign[i] or is_supranational[i] or is_mmf[i]:
        expected_loss[i] = 0.0
    elif is_bbb[i]:
        expected_loss[i] = 0.0015 * 0.40  # 0.15% PD * 40% LGD
    else:
        expected_loss[i] = 0.0005 * 0.40  # 0.05% PD * 40% LGD

total_return = carry + roll_down - expected_loss

print(f"\n{'ID':5s} {'Name':40s} {'Carry%':>7s} {'Roll%':>7s} {'EL%':>7s} {'TotRet%':>8s}")
print("-" * 80)
for i in range(n_assets):
    print(
        f"{asset_ids[i]:5s} {asset_names[i][:40]:40s} "
        f"{carry[i]*100:7.3f} {roll_down[i]*100:7.4f} "
        f"{expected_loss[i]*100:7.4f} {total_return[i]*100:8.4f}"
    )

# =========================================================================
# SECTION 4 — SCENARIO LOSS MATRIX
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 4: SCENARIO LOSS MATRIX")
print("=" * 80)


def compute_asset_loss(asset_idx, scenario, horizon_days=180, include_carry=True):
    """
    Compute the mark-to-market loss for a single asset under a scenario.
    Positive loss = the portfolio lost money.

    Parameters
    ----------
    include_carry : bool
        If True (default), includes carry accrual over the horizon — use for
        optimizer scenarios (6-month return-based optimisation).
        If False, returns the instantaneous capital gain/loss from repricing
        only — use for stress tests (point-in-time MtM shock).
    """
    ttm_i = ttm[asset_idx]
    md_i = mod_dur[asset_idx]
    carry_i = carry[asset_idx]

    short_bp = scenario["short_bp"]
    long_bp = scenario["long_bp"]
    spread_bp = scenario["spread_bp"]
    bbb_only = scenario.get("bbb_only_spread", False)

    # Rate shock interpolation based on TTM
    if ttm_i <= 1.0:
        rate_shock = short_bp
    elif ttm_i >= 5.0:
        rate_shock = long_bp
    else:
        rate_shock = short_bp + (long_bp - short_bp) * (ttm_i - 1.0) / (5.0 - 1.0)

    # Spread shock
    if bbb_only:
        # ST-06: spread only applies to BBB assets
        if is_bbb[asset_idx]:
            s_shock = spread_bp
        else:
            s_shock = 0.0
    elif is_sovereign[asset_idx]:
        s_shock = 0.0
    elif is_supranational[asset_idx]:
        s_shock = spread_bp * 0.10  # supras widen ~10% of IG
    elif is_mmf[asset_idx]:
        s_shock = 0.0
    else:
        s_shock = spread_bp  # corporates take full IG spread shock

    total_shock_bp = rate_shock + s_shock

    # Price change (instantaneous MtM)
    shock_dec = total_shock_bp / 10000.0
    if is_mmf[asset_idx]:
        price_change = -md_i * shock_dec
    else:
        convexity_est = (md_i ** 2) / 100.0
        price_change = -md_i * shock_dec + 0.5 * convexity_est * (shock_dec ** 2)

    if include_carry:
        # Carry accrual over horizon (for optimizer)
        carry_accrual = carry_i * (horizon_days / 365.0)
        loss = -(price_change + carry_accrual)
    else:
        # Instantaneous MtM only (for stress tests)
        loss = -price_change
    return loss


# Build optimizer loss matrix
n_opt = len(opt_scenarios)
loss_matrix = np.zeros((n_opt, n_assets))
prob_weights = np.zeros(n_opt)

for s_idx, sc in enumerate(opt_scenarios):
    prob_weights[s_idx] = sc["prob"]
    for i in range(n_assets):
        loss_matrix[s_idx, i] = compute_asset_loss(i, sc, HORIZON_DAYS)

# Normalise probability weights to sum to 1
prob_weights = prob_weights / prob_weights.sum()

print(f"\nOptimizer loss matrix shape: {loss_matrix.shape}")
print(f"Probability weights (normalised): {np.round(prob_weights, 4)}")
print(f"\nLoss matrix sample (first 3 scenarios x first 5 assets):")
print(np.round(loss_matrix[:3, :5] * 100, 4), "(% terms)")

# Build stress-test loss matrix — INSTANTANEOUS MtM (no carry)
# Stress tests show the point-in-time capital impact of rate/spread shocks,
# not the 6-month horizon return. This is the standard for treasury stress reporting.
n_stress = len(stress_scenarios)
stress_loss_matrix = np.zeros((n_stress, n_assets))
for s_idx, sc in enumerate(stress_scenarios):
    for i in range(n_assets):
        stress_loss_matrix[s_idx, i] = compute_asset_loss(i, sc, HORIZON_DAYS, include_carry=False)

# =========================================================================
# SECTION 5 — CVaR OPTIMIZER (PRIMARY)
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 5: CVaR OPTIMISATION (PRIMARY)")
print("=" * 80)

# Decision variables
w = cp.Variable(n_assets, name="w")
alpha = cp.Variable(name="alpha")  # VaR threshold
z = cp.Variable(n_opt, name="z")   # auxiliary for CVaR

# Portfolio scenario losses: L_s = loss_matrix[s,:] @ w
port_losses = loss_matrix @ w  # shape (n_opt,)

# CVaR linearisation (Rockafellar-Uryasev)
cvar = alpha + (1.0 / (1.0 - CVAR_ALPHA)) * (prob_weights @ z)

# L2 concentration penalty
l2_penalty = LAMBDA_L2 * cp.sum_squares(w)

# Soft penalties
port_duration = mod_dur @ w
dur_pen_low = cp.pos(1.0 - port_duration)
dur_pen_high = cp.pos(port_duration - 1.5)
dur_penalty = MU_D * (cp.square(dur_pen_low) + cp.square(dur_pen_high))

fixed_frac = w[is_fixed] @ np.ones(is_fixed.sum()) if is_fixed.sum() > 0 else 0
# Use boolean indexing via numpy mask applied to w
fixed_mask = np.where(is_fixed)[0]
float_mask = np.where(is_floating)[0]

fixed_sum = cp.sum(w[fixed_mask])
float_sum = cp.sum(w[float_mask])

fixed_pen = MU_F * (cp.square(cp.pos(0.55 - fixed_sum)) + cp.square(cp.pos(fixed_sum - 0.70)))
float_pen = MU_FL * (cp.square(cp.pos(0.30 - float_sum)) + cp.square(cp.pos(float_sum - 0.45)))

# Total objective
objective = cp.Minimize(cvar + l2_penalty + dur_penalty + fixed_pen + float_pen)

# Hard constraints
hard_constraints = []

# CVaR auxiliary constraints
for s in range(n_opt):
    hard_constraints.append(z[s] >= port_losses[s] - alpha)
    hard_constraints.append(z[s] >= 0)

# Budget and long-only
hard_constraints.append(cp.sum(w) == 1.0)
hard_constraints.append(w >= 0)

# Minimum carry (PL: c_min = 4%)
hard_constraints.append(carry @ w >= C_MIN)

# Duration hard max (PL-05)
hard_constraints.append(mod_dur @ w <= DUR_HARD_MAX)

# WAM hard max (PL-06)
hard_constraints.append(ttm @ w <= WAM_HARD_MAX)

# WAC rating (PL-08): weighted average rating <= 6 (A)
hard_constraints.append(rating_num @ w <= 6.0)

# BBB cap (PL-10)
bbb_idx = np.where(is_bbb)[0]
if len(bbb_idx) > 0:
    hard_constraints.append(cp.sum(w[bbb_idx]) <= 0.075)

# Non-government credit cap (PL-11): non-sovereign/supra exposure <= 30%
non_govt = np.where(is_corporate)[0]
if len(non_govt) > 0:
    hard_constraints.append(cp.sum(w[non_govt]) <= 0.30)

# Enhanced/ESG bucket cap (PL-12)
enh_idx = np.where(is_enhanced_bucket)[0]
if len(enh_idx) > 0:
    hard_constraints.append(cp.sum(w[enh_idx]) <= 0.20)

# LQ-01: T+1 liquid assets >= 35%
t1_idx = np.where(settlement_days <= 1)[0]
hard_constraints.append(cp.sum(w[t1_idx]) >= 0.35)

# LQ-02: 7-day liquid >= 50% (all assets settle within 7 days)
t7_idx = np.where(settlement_days <= 7)[0]
hard_constraints.append(cp.sum(w[t7_idx]) >= 0.50)

# LQ-03: 30-day liquid >= 80% — all assets are 30-day liquid (tradeable bonds)
# Non-binding, but include defensively
hard_constraints.append(cp.sum(w) >= 0.80)  # trivially satisfied since sum == 1

# LQ-04: residual maturity <= 3M floor >= 35%
short_mat_idx = np.where(ttm <= 0.25)[0]
hard_constraints.append(cp.sum(w[short_mat_idx]) >= 0.35)

# CC-01: Single corporate issuer <= 5%
corporate_issuers = {}
for i in range(n_assets):
    if is_corporate[i]:
        iss = issuers[i]
        corporate_issuers.setdefault(iss, []).append(i)
for iss, idxs in corporate_issuers.items():
    hard_constraints.append(cp.sum(w[idxs]) <= 0.05)

# CC-02: Single banking group <= 5% (no banking groups in run 1 after Santander excluded)
# Defensive: check for any financial issuers
banking_groups = {}
for i in range(n_assets):
    sec = sectors[i]
    if "Financial" in sec or "Banking" in sec:
        iss = issuers[i]
        banking_groups.setdefault(iss, []).append(i)
for grp, idxs in banking_groups.items():
    hard_constraints.append(cp.sum(w[idxs]) <= 0.05)

# CC-03: Single MMF provider <= 12%
mmf_providers = {}
for i in range(n_assets):
    if is_mmf[i]:
        iss = issuers[i]
        mmf_providers.setdefault(iss, []).append(i)
for prov, idxs in mmf_providers.items():
    hard_constraints.append(cp.sum(w[idxs]) <= 0.12)

# CC-04: Non-UK sovereign/supranational <= 15% per issuer (UK exempt)
supra_issuers = {}
for i in range(n_assets):
    if (is_sovereign[i] or is_supranational[i]) and not is_uk_sovereign[i]:
        iss = issuers[i]
        supra_issuers.setdefault(iss, []).append(i)
for iss, idxs in supra_issuers.items():
    hard_constraints.append(cp.sum(w[idxs]) <= 0.15)

# CC-05: Sector cap <= 15%, excluding sovereigns, supranationals, agencies, and MMFs.
# Per Constraint Book CC-05: "Exposure to any single industry sector (GICS Level 1 or
# equivalent) must not exceed 15% of portfolio market value, excluding sovereigns and
# supranationals."  MMFs are diversified pools (not a sector exposure); agency/quasi-
# sovereign issuers are constrained by CC-04 instead.
EXEMPT_SECTORS = {"Sovereign", "Supranational", "Agency", "Quasi-sovereign", "MMF"}
sector_groups = {}
for i in range(n_assets):
    sec = sectors[i]
    if sec and sec not in EXEMPT_SECTORS:
        sector_groups.setdefault(sec, []).append(i)
for sec, idxs in sector_groups.items():
    hard_constraints.append(cp.sum(w[idxs]) <= 0.15)

# CC-06: Top 5 non-sovereign, non-supranational issuers combined <= 20%
# Per Constraint Book CC-06: "The combined exposure to the five largest non-sovereign,
# non-supranational issuers must not exceed 20%."
# This covers: corporates, MMF providers, and banking groups.
# Excluded: UK sovereign (HM Treasury) and supranational/agency issuers (EIB, KfW,
# IBRD, ADB, Network Rail).
non_sov_issuer_groups = {}
for i in range(n_assets):
    if not is_sovereign[i] and not is_supranational[i]:
        iss = issuers[i]
        non_sov_issuer_groups.setdefault(iss, []).append(i)

non_sov_issuer_list = list(non_sov_issuer_groups.keys())
n_ns = len(non_sov_issuer_list)

if n_ns >= 5:
    # For each combination of 5 non-sovereign issuers, their sum <= 0.20
    # Since we want TOP 5 <= 0.20, we constrain every combo of 5
    # If n_ns <= 10, C(n,5) is manageable
    issuer_weight_vars = []
    for iss in non_sov_issuer_list:
        idxs = non_sov_issuer_groups[iss]
        issuer_weight_vars.append(cp.sum(w[idxs]))

    for combo in combinations(range(n_ns), 5):
        combo_sum = sum(issuer_weight_vars[j] for j in combo)
        hard_constraints.append(combo_sum <= 0.20)
elif n_ns > 0:
    # Fewer than 5 non-sovereign issuers: just cap the total
    all_ns_idx = []
    for idxs in non_sov_issuer_groups.values():
        all_ns_idx.extend(idxs)
    hard_constraints.append(cp.sum(w[all_ns_idx]) <= 0.20)

# Bucket allocation bands
liq_idx = np.where(is_liquidity_bucket)[0]
core_idx = np.where(is_core_bucket)[0]
enh_idx_bucket = np.where(is_enhanced_bucket)[0]

hard_constraints.append(cp.sum(w[liq_idx]) >= 0.40)
hard_constraints.append(cp.sum(w[liq_idx]) <= 0.50)
hard_constraints.append(cp.sum(w[core_idx]) >= 0.35)
hard_constraints.append(cp.sum(w[core_idx]) <= 0.45)
hard_constraints.append(cp.sum(w[enh_idx_bucket]) >= 0.10)
hard_constraints.append(cp.sum(w[enh_idx_bucket]) <= 0.20)

# No > 5Y residual maturity (PL-07)
long_idx = np.where(ttm > 5.0)[0]
if len(long_idx) > 0:
    hard_constraints.append(cp.sum(w[long_idx]) <= 0.0)

# Solve
prob = cp.Problem(objective, hard_constraints)
print("\nSolving CVaR optimisation ...")

solved = False
for solver_name in [cp.ECOS, cp.SCS, cp.CLARABEL, cp.OSQP]:
    try:
        prob.solve(solver=solver_name, verbose=False)
        if prob.status in ("optimal", "optimal_inaccurate"):
            print(f"  Solver {solver_name} => status: {prob.status}, obj = {prob.value:.6f}")
            solved = True
            break
        else:
            print(f"  Solver {solver_name} => status: {prob.status}")
    except (cp.SolverError, Exception) as e:
        print(f"  Solver {solver_name} failed: {e}")

if not solved:
    raise SystemExit("ERROR: No solver found a feasible solution for CVaR problem.")

w_cvar = np.array(w.value).flatten()
w_cvar = np.maximum(w_cvar, 0)  # clip numerical noise
w_cvar = w_cvar / w_cvar.sum()  # re-normalise

alpha_cvar = float(alpha.value)
cvar_value = float(cvar.value)

print(f"\n  CVaR (95%) = {cvar_value*100:.4f}%")
print(f"  VaR (95%) (alpha) = {alpha_cvar*100:.4f}%")
print(f"  Portfolio carry = {(carry @ w_cvar)*100:.4f}%")
print(f"  Portfolio duration = {(mod_dur @ w_cvar):.4f}")
print(f"  Portfolio WAM = {(ttm @ w_cvar):.4f}")

print(f"\n  Optimal weights (CVaR):")
for i in np.argsort(-w_cvar):
    if w_cvar[i] > 1e-5:
        print(f"    {asset_ids[i]:5s} {asset_names[i][:45]:45s}  {w_cvar[i]*100:7.3f}%")

# =========================================================================
# SECTION 6 — MinVar BENCHMARK
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 6: MinVar BENCHMARK")
print("=" * 80)

# Estimate covariance from scenario loss matrix
# Sigma = L^T diag(p) L  (probability-weighted)
P_diag = np.diag(prob_weights)
Sigma = loss_matrix.T @ P_diag @ loss_matrix
# Regularise for numerical stability
Sigma += 1e-8 * np.eye(n_assets)

w_mv = cp.Variable(n_assets, name="w_mv")

mv_objective = cp.Minimize(cp.quad_form(w_mv, Sigma))

# Reuse the same hard constraints (rebuilt for w_mv)
mv_constraints = []

# Budget and long-only
mv_constraints.append(cp.sum(w_mv) == 1.0)
mv_constraints.append(w_mv >= 0)

# Carry
mv_constraints.append(carry @ w_mv >= C_MIN)

# Duration hard max
mv_constraints.append(mod_dur @ w_mv <= DUR_HARD_MAX)

# WAM hard max
mv_constraints.append(ttm @ w_mv <= WAM_HARD_MAX)

# WAC rating
mv_constraints.append(rating_num @ w_mv <= 6.0)

# BBB cap
if len(bbb_idx) > 0:
    mv_constraints.append(cp.sum(w_mv[bbb_idx]) <= 0.075)

# Non-govt credit cap
if len(non_govt) > 0:
    mv_constraints.append(cp.sum(w_mv[non_govt]) <= 0.30)

# Enhanced cap
if len(enh_idx) > 0:
    mv_constraints.append(cp.sum(w_mv[enh_idx]) <= 0.20)

# LQ-01
mv_constraints.append(cp.sum(w_mv[t1_idx]) >= 0.35)

# LQ-02
mv_constraints.append(cp.sum(w_mv[t7_idx]) >= 0.50)

# LQ-03 (trivially satisfied)
mv_constraints.append(cp.sum(w_mv) >= 0.80)

# LQ-04
mv_constraints.append(cp.sum(w_mv[short_mat_idx]) >= 0.35)

# CC-01: single corporate
for iss, idxs in corporate_issuers.items():
    mv_constraints.append(cp.sum(w_mv[idxs]) <= 0.05)

# CC-02: banking
for grp, idxs in banking_groups.items():
    mv_constraints.append(cp.sum(w_mv[idxs]) <= 0.05)

# CC-03: MMF
for prov, idxs in mmf_providers.items():
    mv_constraints.append(cp.sum(w_mv[idxs]) <= 0.12)

# CC-04: non-UK sov/supra
for iss, idxs in supra_issuers.items():
    mv_constraints.append(cp.sum(w_mv[idxs]) <= 0.15)

# CC-05: sector
for sec, idxs in sector_groups.items():
    mv_constraints.append(cp.sum(w_mv[idxs]) <= 0.15)

# CC-06: top 5 non-sovereign
if n_ns >= 5:
    mv_issuer_wts = []
    for iss in non_sov_issuer_list:
        idxs = non_sov_issuer_groups[iss]
        mv_issuer_wts.append(cp.sum(w_mv[idxs]))
    for combo in combinations(range(n_ns), 5):
        combo_sum = sum(mv_issuer_wts[j] for j in combo)
        mv_constraints.append(combo_sum <= 0.20)
elif n_ns > 0:
    all_ns_idx = []
    for idxs in non_sov_issuer_groups.values():
        all_ns_idx.extend(idxs)
    mv_constraints.append(cp.sum(w_mv[all_ns_idx]) <= 0.20)

# Bucket bands
mv_constraints.append(cp.sum(w_mv[liq_idx]) >= 0.40)
mv_constraints.append(cp.sum(w_mv[liq_idx]) <= 0.50)
mv_constraints.append(cp.sum(w_mv[core_idx]) >= 0.35)
mv_constraints.append(cp.sum(w_mv[core_idx]) <= 0.45)
mv_constraints.append(cp.sum(w_mv[enh_idx_bucket]) >= 0.10)
mv_constraints.append(cp.sum(w_mv[enh_idx_bucket]) <= 0.20)

# PL-07
if len(long_idx) > 0:
    mv_constraints.append(cp.sum(w_mv[long_idx]) <= 0.0)

mv_prob = cp.Problem(mv_objective, mv_constraints)
print("\nSolving MinVar benchmark ...")

mv_solved = False
for solver_name in [cp.ECOS, cp.SCS, cp.CLARABEL, cp.OSQP]:
    try:
        mv_prob.solve(solver=solver_name, verbose=False)
        if mv_prob.status in ("optimal", "optimal_inaccurate"):
            print(f"  Solver {solver_name} => status: {mv_prob.status}, obj = {mv_prob.value:.8f}")
            mv_solved = True
            break
        else:
            print(f"  Solver {solver_name} => status: {mv_prob.status}")
    except (cp.SolverError, Exception) as e:
        print(f"  Solver {solver_name} failed: {e}")

if not mv_solved:
    raise SystemExit("ERROR: No solver found a feasible solution for MinVar problem.")

w_minvar = np.array(w_mv.value).flatten()
w_minvar = np.maximum(w_minvar, 0)
w_minvar = w_minvar / w_minvar.sum()

print(f"\n  MinVar weights:")
for i in np.argsort(-w_minvar):
    if w_minvar[i] > 1e-5:
        print(f"    {asset_ids[i]:5s} {asset_names[i][:45]:45s}  {w_minvar[i]*100:7.3f}%")

# =========================================================================
# SECTION 7 — RESULTS COMPARISON
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 7: RESULTS COMPARISON")
print("=" * 80)


def portfolio_metrics(weights, label="Portfolio"):
    """Compute standard portfolio metrics for a weight vector."""
    p_carry = carry @ weights
    p_dur = mod_dur @ weights
    p_wam = ttm @ weights
    p_wac = rating_num @ weights
    p_fixed = weights[fixed_mask].sum()
    p_float = weights[float_mask].sum()
    p_liq = weights[liq_idx].sum()
    p_core = weights[core_idx].sum()
    p_enh = weights[enh_idx_bucket].sum()
    p_t1 = weights[t1_idx].sum()

    # CVaR/VaR from scenario losses
    port_loss_scenarios = loss_matrix @ weights
    # VaR at 95% => the 95th percentile loss (weighted)
    # Sort by loss, accumulate probability until >= 0.95
    sorted_idx = np.argsort(port_loss_scenarios)
    cum_prob = 0.0
    var_95 = port_loss_scenarios[sorted_idx[-1]]
    for si in sorted_idx:
        cum_prob += prob_weights[si]
        if cum_prob >= CVAR_ALPHA:
            var_95 = port_loss_scenarios[si]
            break

    # CVaR = E[loss | loss >= VaR]
    tail_losses = []
    tail_probs = []
    for si in range(n_opt):
        if port_loss_scenarios[si] >= var_95 - 1e-12:
            tail_losses.append(port_loss_scenarios[si])
            tail_probs.append(prob_weights[si])
    if sum(tail_probs) > 0:
        cvar_95 = sum(l * p for l, p in zip(tail_losses, tail_probs)) / sum(tail_probs)
    else:
        cvar_95 = var_95

    # Top 5 holdings
    top5_idx = np.argsort(-weights)[:5]
    top5 = [(asset_ids[j], weights[j]) for j in top5_idx]

    # Rating letter from numeric
    rating_letters = {1: "AAA", 2: "AA+", 3: "AA", 4: "AA-", 5: "A+", 6: "A", 7: "A-", 8: "BBB+", 9: "BBB"}

    wac_num = p_wac
    wac_letter = "N/A"
    for n_val in sorted(rating_letters.keys()):
        if wac_num <= n_val + 0.5:
            wac_letter = rating_letters[n_val]
            break

    return {
        "carry": p_carry,
        "duration": p_dur,
        "wam": p_wam,
        "wac_num": wac_num,
        "wac_letter": wac_letter,
        "cvar_95": cvar_95,
        "var_95": var_95,
        "fixed_pct": p_fixed,
        "float_pct": p_float,
        "liq_pct": p_liq,
        "core_pct": p_core,
        "enh_pct": p_enh,
        "t1_pct": p_t1,
        "top5": top5,
    }


m_cvar = portfolio_metrics(w_cvar, "CVaR")
m_minvar = portfolio_metrics(w_minvar, "MinVar")

print(f"\n{'Metric':<35s} {'CVaR Portfolio':>18s} {'MinVar Portfolio':>18s}")
print("-" * 73)
print(f"{'Portfolio Carry (%)':<35s} {m_cvar['carry']*100:>17.3f}% {m_minvar['carry']*100:>17.3f}%")
print(f"{'Portfolio Duration':<35s} {m_cvar['duration']:>18.4f} {m_minvar['duration']:>18.4f}")
print(f"{'Portfolio WAM (Y)':<35s} {m_cvar['wam']:>18.4f} {m_minvar['wam']:>18.4f}")
print(f"{'Wtd Avg Rating (numeric)':<35s} {m_cvar['wac_num']:>18.4f} {m_minvar['wac_num']:>18.4f}")
print(f"{'Wtd Avg Rating (letter)':<35s} {m_cvar['wac_letter']:>18s} {m_minvar['wac_letter']:>18s}")
print(f"{'CVaR 95% (%)':<35s} {m_cvar['cvar_95']*100:>17.4f}% {m_minvar['cvar_95']*100:>17.4f}%")
print(f"{'VaR 95% (%)':<35s} {m_cvar['var_95']*100:>17.4f}% {m_minvar['var_95']*100:>17.4f}%")
print(f"{'Fixed / Floating split':<35s} {m_cvar['fixed_pct']*100:>7.1f}/{m_cvar['float_pct']*100:.1f}%{'':>3s} {m_minvar['fixed_pct']*100:>7.1f}/{m_minvar['float_pct']*100:.1f}%")
print(f"{'Liq / Core / Enh split':<35s} {m_cvar['liq_pct']*100:>4.1f}/{m_cvar['core_pct']*100:.1f}/{m_cvar['enh_pct']*100:.1f}%{'':>3s} {m_minvar['liq_pct']*100:>4.1f}/{m_minvar['core_pct']*100:.1f}/{m_minvar['enh_pct']*100:.1f}%")
print(f"{'T+1 Liquidity (%)':<35s} {m_cvar['t1_pct']*100:>17.2f}% {m_minvar['t1_pct']*100:>17.2f}%")
print(f"\n  Top 5 Holdings (CVaR):  ", end="")
for aid, wt in m_cvar["top5"]:
    print(f"{aid} ({wt*100:.1f}%)  ", end="")
print(f"\n  Top 5 Holdings (MinVar):", end="")
for aid, wt in m_minvar["top5"]:
    print(f" {aid} ({wt*100:.1f}%) ", end="")
print()

# --- Structural finding: PL-13/PL-14 ---
print(f"\n  NOTE — PL-13/PL-14 Structural Finding:")
print(f"    Fixed-rate allocation: CVaR {m_cvar['fixed_pct']*100:.1f}% | MinVar {m_minvar['fixed_pct']*100:.1f}%")
print(f"    Floating-rate allocation: CVaR {m_cvar['float_pct']*100:.1f}% | MinVar {m_minvar['float_pct']*100:.1f}%")
print(f"    PL-13 soft band (fixed): 55%–70%  |  PL-14 soft band (float): 30%–45%")
print(f"    The 30–45% floating band is STRUCTURALLY UNACHIEVABLE in this universe.")
print(f"    Only 3 MMFs carry floating coupons (each ≤12% by CC-03).")
print(f"    T-bills and short gilts have fixed/zero coupons even though they behave like")
print(f"    cash-equivalent instruments. Maximum achievable floating = ~36% (3 × 12%).")
print(f"    Actual allocation driven by L2 penalty and bucket constraints to ~{m_cvar['float_pct']*100:.0f}%.")
print(f"    RECOMMENDATION: Reclassify T-bills and ≤6M gilts as 'quasi-floating' for")
print(f"    PL-13/PL-14 purposes, or formally document this as an accepted deviation.")

# =========================================================================
# SECTION 8 — STRESS TESTING
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 8: STRESS TESTING")
print("=" * 80)

# Use the CVaR portfolio for stress testing
w_stress = w_cvar.copy()


def check_all_constraints(weights):
    """Check all hard constraints on a weight vector. Returns list of (constraint_id, metric_value, limit, pass/fail)."""
    results = []
    p_carry = carry @ weights
    p_dur = mod_dur @ weights
    p_wam = ttm @ weights
    p_wac = rating_num @ weights
    tot_w = weights.sum()

    results.append(("Carry >= 4%", f"{p_carry*100:.3f}%", ">=4.00%", p_carry >= C_MIN - 1e-6))
    results.append(("Duration <= 1.75", f"{p_dur:.4f}", "<=1.75", p_dur <= DUR_HARD_MAX + 1e-6))
    results.append(("WAM <= 2.5Y", f"{p_wam:.4f}", "<=2.50", p_wam <= WAM_HARD_MAX + 1e-6))
    results.append(("WAC <= 6 (A)", f"{p_wac:.4f}", "<=6.00", p_wac <= 6.0 + 1e-6))

    bbb_w = weights[bbb_idx].sum() if len(bbb_idx) > 0 else 0
    results.append(("BBB <= 7.5%", f"{bbb_w*100:.2f}%", "<=7.50%", bbb_w <= 0.075 + 1e-6))

    ng = weights[non_govt].sum() if len(non_govt) > 0 else 0
    results.append(("Non-govt credit <= 30%", f"{ng*100:.2f}%", "<=30.00%", ng <= 0.30 + 1e-6))

    enh_w = weights[enh_idx_bucket].sum()
    results.append(("Enhanced/ESG <= 20%", f"{enh_w*100:.2f}%", "<=20.00%", enh_w <= 0.20 + 1e-6))

    t1_w = weights[t1_idx].sum()
    results.append(("T+1 liquid >= 35%", f"{t1_w*100:.2f}%", ">=35.00%", t1_w >= 0.35 - 1e-6))

    t7_w = weights[t7_idx].sum()
    results.append(("7-day liquid >= 50%", f"{t7_w*100:.2f}%", ">=50.00%", t7_w >= 0.50 - 1e-6))

    sm = weights[short_mat_idx].sum()
    results.append(("<=3M maturity >= 35%", f"{sm*100:.2f}%", ">=35.00%", sm >= 0.35 - 1e-6))

    liq_w = weights[liq_idx].sum()
    results.append(("Liquidity bucket 40-50%", f"{liq_w*100:.2f}%", "40-50%", 0.40 - 1e-6 <= liq_w <= 0.50 + 1e-6))

    core_w = weights[core_idx].sum()
    results.append(("Core bucket 35-45%", f"{core_w*100:.2f}%", "35-45%", 0.35 - 1e-6 <= core_w <= 0.45 + 1e-6))

    enh_bucket = weights[enh_idx_bucket].sum()
    results.append(("Enhanced/ESG bucket 10-20%", f"{enh_bucket*100:.2f}%", "10-20%", 0.10 - 1e-6 <= enh_bucket <= 0.20 + 1e-6))

    # CC constraints
    for iss, idxs in corporate_issuers.items():
        iw = weights[idxs].sum()
        results.append((f"CC-01 {iss[:20]} <= 5%", f"{iw*100:.2f}%", "<=5.00%", iw <= 0.05 + 1e-6))

    for prov, idxs in mmf_providers.items():
        iw = weights[idxs].sum()
        results.append((f"CC-03 {prov[:20]} <= 12%", f"{iw*100:.2f}%", "<=12.00%", iw <= 0.12 + 1e-6))

    for iss, idxs in supra_issuers.items():
        iw = weights[idxs].sum()
        results.append((f"CC-04 {iss[:20]} <= 15%", f"{iw*100:.2f}%", "<=15.00%", iw <= 0.15 + 1e-6))

    # CC-05: Sector cap (ex-sovereign/supra/MMF) <= 15%
    for sec, idxs in sector_groups.items():
        sw = weights[idxs].sum()
        results.append((f"CC-05 {sec[:20]} <= 15%", f"{sw*100:.2f}%", "<=15.00%", sw <= 0.15 + 1e-6))

    # CC-06: Top 5 non-sovereign issuers combined <= 20%
    non_sov_weights = []
    for iss, idxs in non_sov_issuer_groups.items():
        non_sov_weights.append(weights[idxs].sum())
    if len(non_sov_weights) >= 5:
        top5 = sorted(non_sov_weights, reverse=True)[:5]
        top5_sum = sum(top5)
    elif len(non_sov_weights) > 0:
        top5_sum = sum(non_sov_weights)
    else:
        top5_sum = 0.0
    results.append((f"CC-06 Top5 non-sov <= 20%", f"{top5_sum*100:.2f}%", "<=20.00%", top5_sum <= 0.20 + 1e-6))

    return results


# Stress test results storage
stress_results_all = []

for s_idx, sc in enumerate(stress_scenarios):
    sid = sc["id"]
    sname = sc["name"]

    print(f"\n{'='*70}")
    print(f"STRESS TEST: {sid} — {sname}")
    print(f"{'='*70}")

    # Layer 1: Asset-level impact (instantaneous MtM, no carry)
    asset_losses = np.zeros(n_assets)
    for i in range(n_assets):
        asset_losses[i] = compute_asset_loss(i, sc, HORIZON_DAYS, include_carry=False)

    # Weighted loss per asset
    w_losses = w_stress * asset_losses

    print(f"\n  Layer 1 — Asset-Level MtM Impact:")
    print(f"  {'ID':5s} {'Name':40s} {'Weight%':>8s} {'MtM%':>8s} {'Contrib%':>9s}")
    print(f"  {'-'*72}")
    for i in np.argsort(-np.abs(w_losses)):
        if w_stress[i] > 1e-5:
            print(
                f"  {asset_ids[i]:5s} {asset_names[i][:40]:40s} "
                f"{w_stress[i]*100:8.3f} {-asset_losses[i]*100:8.4f} "
                f"{-w_losses[i]*100:9.5f}"
            )

    # Layer 2: Bucket-level
    print(f"\n  Layer 2 — Bucket-Level Aggregation:")
    bucket_names = ["Liquidity", "Core", "Enhanced/ESG"]
    bucket_masks = [is_liquidity_bucket, is_core_bucket, is_enhanced_bucket]
    total_port_loss = (w_stress * asset_losses).sum()

    print(f"  {'Bucket':20s} {'Weight%':>8s} {'Bucket MtM%':>12s} {'Contrib%':>10s}")
    print(f"  {'-'*52}")
    for bname, bmask in zip(bucket_names, bucket_masks):
        bidx = np.where(bmask)[0]
        bw = w_stress[bidx].sum()
        if bw > 1e-8:
            bloss = (w_stress[bidx] * asset_losses[bidx]).sum() / bw
        else:
            bloss = 0.0
        bcontrib = (w_stress[bidx] * asset_losses[bidx]).sum()
        print(
            f"  {bname:20s} {bw*100:8.2f} {-bloss*100:12.4f} {-bcontrib*100:10.5f}"
        )

    print(f"\n  Layer 3 — Portfolio Total:")
    print(f"  Total portfolio MtM change: {-total_port_loss*100:.4f}%")

    # For ST-05: liquidity draw simulation with market-impact costs
    post_stress_w = w_stress.copy()
    if sc["liq_draw"] > 0:
        draw_pct = sc["liq_draw"]
        print(f"\n  Liquidity draw: {draw_pct*100:.0f}% of pre-stress NAV")

        # Market-impact cost by asset type (from Optimizer Design ST-05 spec)
        # MMFs: 0bp, T-bills: 0.5bp mid, On-the-run gilts: 1.5bp, Off-the-run gilts: 3.5bp,
        # Supranational: 7.5bp, Corporate: 17.5bp  (midpoints of spec ranges)
        def market_impact_bp(idx):
            if is_mmf[idx]:
                return 0.0
            sec = sectors[idx]
            sd = settlement_days[idx]
            if is_sovereign[idx]:
                if sd <= 1 and ttm[idx] <= 0.5:
                    return 0.5   # T-bills
                elif sd <= 1:
                    return 1.5   # on-the-run gilts
                else:
                    return 3.5   # off-the-run gilts
            elif is_supranational[idx]:
                return 7.5
            else:
                return 17.5      # corporates

        # Apply MtM shocks to get post-shock values
        post_shock_values = w_stress * (1 - asset_losses)

        # Amount to liquidate
        liquidate_amount = draw_pct  # as fraction of original NAV

        # Sell most liquid first (lowest settlement days)
        sell_order = np.argsort(settlement_days)
        remaining_to_sell = liquidate_amount
        sold = np.zeros(n_assets)
        impact_cost_total = 0.0

        for i in sell_order:
            if remaining_to_sell <= 1e-10:
                break
            available = post_shock_values[i]
            sell_amt = min(available, remaining_to_sell)
            # Apply market-impact cost: proceeds = sell_amt * (1 - impact_bp/10000)
            impact = market_impact_bp(i) / 10000.0
            proceeds = sell_amt * (1 - impact)
            impact_cost = sell_amt * impact
            impact_cost_total += impact_cost
            sold[i] = sell_amt
            remaining_to_sell -= proceeds  # need to sell more to cover impact cost

        # Residual portfolio
        residual_values = post_shock_values - sold
        residual_total = residual_values.sum()

        if residual_total > 1e-10:
            post_stress_w = residual_values / residual_total
        else:
            post_stress_w = np.zeros(n_assets)

        print(f"  Liquidated: {sold.sum()*100:.2f}% of NAV (gross)")
        print(f"  Market-impact cost: {impact_cost_total*100:.4f}% of NAV")
        print(f"  Net proceeds: {(sold.sum() - impact_cost_total)*100:.2f}% of NAV")
        print(f"  Residual NAV: {residual_total*100:.2f}% of original")
        print(f"  Sold by settlement priority:")
        for i in sell_order:
            if sold[i] > 1e-6:
                print(
                    f"    {asset_ids[i]:5s} T+{settlement_days[i]}  "
                    f"sold {sold[i]*100:.3f}%  impact {market_impact_bp(i):.1f}bp"
                )

    # Constraint check on post-stress portfolio
    print(f"\n  Constraint Compliance (post-stress):")
    constraint_checks = check_all_constraints(post_stress_w)
    all_pass = True
    print(f"  {'Constraint':35s} {'Value':>12s} {'Limit':>12s} {'Status':>8s}")
    print(f"  {'-'*70}")
    for cname, cval, clim, cpf in constraint_checks:
        status = "PASS" if cpf else "FAIL"
        if not cpf:
            all_pass = False
        print(f"  {cname:35s} {cval:>12s} {clim:>12s} {status:>8s}")

    verdict = "DOES" if all_pass else "DOES NOT"
    print(f"\n  >> Under {sname}, the portfolio {verdict} remain within all mandatory constraints.")

    # Store for CSV
    stress_results_all.append({
        "scenario_id": sid,
        "scenario_name": sname,
        "portfolio_mtm_pct": -total_port_loss * 100,
        "all_constraints_pass": all_pass,
        "post_stress_carry_pct": (carry @ post_stress_w) * 100,
        "post_stress_duration": mod_dur @ post_stress_w,
        "post_stress_wam": ttm @ post_stress_w,
    })

# =========================================================================
# SECTION 9 — OUTPUT / EXPORT
# =========================================================================
print("\n" + "=" * 80)
print("SECTION 9: EXPORT RESULTS")
print("=" * 80)

# Export portfolio weights
print(f"\nWriting portfolio weights to: {OUT_WEIGHTS}")
with open(OUT_WEIGHTS, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "asset_id", "name", "bucket", "issuer", "sector",
        "ttm_years", "ytm_pct", "mod_duration", "rating_sp",
        "carry_pct", "total_return_pct",
        "cvar_weight_pct", "minvar_weight_pct"
    ])
    for i in range(n_assets):
        writer.writerow([
            asset_ids[i],
            asset_names[i],
            buckets[i],
            issuers[i],
            sectors[i],
            f"{ttm[i]:.2f}",
            f"{ytm[i]:.2f}",
            f"{mod_dur[i]:.2f}",
            assets[i].get("rating_sp", ""),
            f"{carry[i]*100:.4f}",
            f"{total_return[i]*100:.4f}",
            f"{w_cvar[i]*100:.4f}",
            f"{w_minvar[i]*100:.4f}",
        ])
print(f"  Wrote {n_assets} rows.")

# Export stress test results
print(f"Writing stress test results to: {OUT_STRESS}")
with open(OUT_STRESS, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "scenario_id", "scenario_name",
        "portfolio_mtm_change_pct", "all_constraints_pass",
        "post_stress_carry_pct", "post_stress_duration", "post_stress_wam"
    ])
    for r in stress_results_all:
        writer.writerow([
            r["scenario_id"],
            r["scenario_name"],
            f"{r['portfolio_mtm_pct']:.4f}",
            r["all_constraints_pass"],
            f"{r['post_stress_carry_pct']:.4f}",
            f"{r['post_stress_duration']:.4f}",
            f"{r['post_stress_wam']:.4f}",
        ])
print(f"  Wrote {len(stress_results_all)} rows.")

# =========================================================================
# FINAL SUMMARY
# =========================================================================
print("\n" + "=" * 80)
print("FINAL SUMMARY")
print("=" * 80)

print(f"\n{'Metric':<35s} {'CVaR Portfolio':>18s} {'MinVar Portfolio':>18s}")
print("-" * 73)
print(f"{'Portfolio Carry (%)':<35s} {m_cvar['carry']*100:>17.3f}% {m_minvar['carry']*100:>17.3f}%")
print(f"{'Portfolio Duration':<35s} {m_cvar['duration']:>18.4f} {m_minvar['duration']:>18.4f}")
print(f"{'Portfolio WAM (Y)':<35s} {m_cvar['wam']:>18.4f} {m_minvar['wam']:>18.4f}")
print(f"{'Wtd Avg Rating':<35s} {m_cvar['wac_letter']:>18s} {m_minvar['wac_letter']:>18s}")
print(f"{'CVaR 95% (%)':<35s} {m_cvar['cvar_95']*100:>17.4f}% {m_minvar['cvar_95']*100:>17.4f}%")
print(f"{'VaR 95% (%)':<35s} {m_cvar['var_95']*100:>17.4f}% {m_minvar['var_95']*100:>17.4f}%")
print(f"{'Fixed / Floating (%)':<35s} {m_cvar['fixed_pct']*100:>7.1f} / {m_cvar['float_pct']*100:<6.1f}{'':>4s} {m_minvar['fixed_pct']*100:>7.1f} / {m_minvar['float_pct']*100:<6.1f}")
print(f"{'Liq / Core / Enh (%)':<35s} {m_cvar['liq_pct']*100:>4.1f}/{m_cvar['core_pct']*100:.1f}/{m_cvar['enh_pct']*100:.1f}{'':>8s} {m_minvar['liq_pct']*100:>4.1f}/{m_minvar['core_pct']*100:.1f}/{m_minvar['enh_pct']*100:.1f}")
print(f"{'T+1 Liquidity (%)':<35s} {m_cvar['t1_pct']*100:>17.2f}% {m_minvar['t1_pct']*100:>17.2f}%")

print("\nTop 5 Holdings:")
print(f"  CVaR:   ", end="")
for aid, wt in m_cvar["top5"]:
    print(f"{aid} ({wt*100:.1f}%)  ", end="")
print(f"\n  MinVar: ", end="")
for aid, wt in m_minvar["top5"]:
    print(f"{aid} ({wt*100:.1f}%)  ", end="")
print()

print("\nStress Test Summary:")
print(f"  {'Scenario':35s} {'MtM Change':>12s} {'All Pass?':>10s}")
print(f"  {'-'*60}")
for r in stress_results_all:
    pf = "YES" if r["all_constraints_pass"] else "NO"
    print(f"  {r['scenario_name']:35s} {r['portfolio_mtm_pct']:>11.4f}% {pf:>10s}")

print("\n" + "=" * 80)
print("OPTIMISATION COMPLETE")
print("=" * 80)
