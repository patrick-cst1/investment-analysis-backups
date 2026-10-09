import json
from pathlib import Path
from copy import deepcopy

plan = json.loads(Path(r"D:\Repo\investment-analysis-backups\output\IMB_absolute_valuation_20260729\plan.json").read_text(encoding="utf-8"))


def wacc(plan, adj=0.0):
    w = plan["wacc"]
    ke = (
        w["risk_free_rate"]
        + w["beta"] * w["equity_risk_premium"]
        + w["size_premium"]
        + w.get("company_specific_premium", 0)
        + w.get("country_risk_premium", 0)
    )
    kd = w["pre_tax_cost_of_debt"] * (1 - w["marginal_tax_rate"])
    return w["target_equity_pct"] * ke + w["target_debt_pct"] * kd + adj


def run_case(plan, name, bridge=None):
    s = plan["scenarios"][name]
    rev0 = plan["historicals"]["revenue"]
    years = plan["timeline"]["horizon_years"]
    g = s["revenue_growth"]
    em = s["ebit_margin"]
    nwc = s["nwc_percent_revenue"]
    tax = s["tax_rate"]
    da_pct = s["da_percent_revenue"]
    capex_pct = s["capex_percent_revenue"]
    if not isinstance(da_pct, list):
        da_pct = [da_pct] * years
    if not isinstance(capex_pct, list):
        capex_pct = [capex_pct] * years
    mid = plan["forecast"]["mid_year_convention"]
    r = wacc(plan, s.get("wacc_adjustment", 0))
    tg = s.get("terminal_growth_rate", plan["terminal_value"]["perpetual_growth_rate"])
    revs = []
    ebits = []
    ufcfs = []
    prev_rev = rev0
    prev_nwc = plan["historicals"]["net_working_capital"]
    pv = 0.0
    for t in range(years):
        rev = prev_rev * (1 + g[t])
        ebit = rev * em[t]
        da = rev * da_pct[t]
        capex = rev * capex_pct[t]
        nwc_bal = rev * nwc[t]
        dnwc = nwc_bal - prev_nwc
        ufcf = ebit * (1 - tax) + da - capex - dnwc
        dt = (t + 0.5) if mid else (t + 1)
        df = 1 / ((1 + r) ** dt)
        pv += ufcf * df
        revs.append(rev)
        ebits.append(ebit)
        ufcfs.append(ufcf)
        prev_rev = rev
        prev_nwc = nwc_bal
    ebitda = ebits[-1] + revs[-1] * da_pct[-1]
    ufcf_t1 = ufcfs[-1] * (1 + tg)
    tv_gordon = ufcf_t1 / (r - tg)
    tv_exit = ebitda * plan["terminal_value"]["exit_ebitda_multiple"]
    tv = tv_exit if plan["terminal_value"].get("method") == "exit_multiple" else tv_gordon
    tv_df = 1 / ((1 + r) ** years)
    pv_tv = tv * tv_df
    ev = pv + pv_tv
    b = bridge or plan["ev_to_equity_bridge"]
    net_debt_like = (
        b["debt"]
        + b["leases"]
        + b["minorities"]
        + b.get("pensions", 0)
        + b.get("preferred_stock", 0)
        + b.get("options", 0)
        + b.get("other_debt_like_items", 0)
        - b["cash"]
        - b.get("associates", 0)
        - b.get("non_operating_assets", 0)
    )
    equity = ev - net_debt_like
    per_share = equity / b["diluted_shares"]
    ev_gordon = pv + tv_gordon * tv_df
    eq_gordon = ev_gordon - net_debt_like
    ps_gordon = eq_gordon / b["diluted_shares"]
    return {
        "case": name,
        "wacc": round(r, 4),
        "revs": [round(x, 1) for x in revs],
        "ufcfs": [round(x, 1) for x in ufcfs],
        "pv_fcf": round(pv, 1),
        "tv_gordon": round(tv_gordon, 1),
        "tv_exit": round(tv_exit, 1),
        "pv_tv": round(pv_tv, 1),
        "ev": round(ev, 1),
        "equity": round(equity, 1),
        "per_share": round(per_share, 3),
        "gordon_ps": round(ps_gordon, 3),
        "final_ebitda": round(ebitda, 1),
        "tv_share_of_ev": round(pv_tv / ev, 3),
        "tv_method": plan["terminal_value"].get("method"),
    }


results = {c: run_case(plan, c) for c in ["downside", "base", "upside"]}
print(json.dumps(results, indent=2))

price = 0.615
b = plan["ev_to_equity_bridge"]
mkt_equity = price * b["diluted_shares"]
mkt_ev = (
    mkt_equity
    - b["cash"]
    + b["debt"]
    + b["leases"]
    + b["minorities"]
    + b.get("pensions", 0)
)
print("PF-share market equity", round(mkt_equity, 1), "implied EV", round(mkt_ev, 1))

shares_now = 411.817621
spot_eq = price * shares_now
spot_ev = spot_eq - 36.174 + 99.045 + 12.073 + 0.211 + 1.0
print("Spot equity", round(spot_eq, 1), "spot EV", round(spot_ev, 1), "EV/FY26e45", round(spot_ev / 45, 2))

# Reverse: margin delta to match market EV on PF bridge
lo, hi = -0.12, 0.02
for _ in range(50):
    mid = (lo + hi) / 2
    p = deepcopy(plan)
    p["scenarios"]["base"]["ebit_margin"] = [max(0.01, m + mid) for m in plan["scenarios"]["base"]["ebit_margin"]]
    got = run_case(p, "base")["ev"]
    if got > mkt_ev:
        lo = mid
    else:
        hi = mid
delta = (lo + hi) / 2
print("Reverse EBIT margin delta", round(delta, 4))
print("Implied margins", [round(m + delta, 3) for m in plan["scenarios"]["base"]["ebit_margin"]])

# Thesis-fail: no UK step-up, pre-deal bridge
fail_plan = deepcopy(plan)
fail_plan["scenarios"]["base"] = deepcopy(plan["scenarios"]["downside"])
fail_plan["scenarios"]["base"]["revenue_growth"] = [0.12, 0.32, 0.06, 0.045, 0.04, 0.035]
fail_plan["scenarios"]["base"]["ebit_margin"] = [0.10, 0.11, 0.115, 0.12, 0.12, 0.125]
fail_plan["scenarios"]["base"]["wacc_adjustment"] = 0.005
fail_plan["scenarios"]["base"]["terminal_growth_rate"] = 0.02
fail_bridge = {
    "cash": 36.174,
    "debt": 99.045,
    "leases": 12.073,
    "minorities": 0.211,
    "pensions": 1.0,
    "preferred_stock": 0.0,
    "options": 0.0,
    "other_debt_like_items": 0.0,
    "associates": 0.0,
    "non_operating_assets": 0.0,
    "diluted_shares": 411.818,
}
fail = run_case(fail_plan, "base", bridge=fail_bridge)
print("Thesis-fail (no UK, spot bridge)", json.dumps(fail, indent=2))

base_ps = results["base"]["per_share"]
mos = 0.30
print("Base PS", base_ps, "MoS30 entry", round(base_ps * (1 - mos), 3))
print("Base WACC", wacc(plan))

# Independent challenge checks
print("Challenge: TV dependency base", results["base"]["tv_share_of_ev"])
print("Challenge: Bear/Base/Bull", results["downside"]["per_share"], results["base"]["per_share"], results["upside"]["per_share"])
