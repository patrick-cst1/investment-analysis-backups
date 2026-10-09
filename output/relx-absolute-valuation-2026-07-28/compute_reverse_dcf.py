"""Reverse DCF, thesis-fail, and MoS calculations for RELX."""
from __future__ import annotations

import json
from pathlib import Path

plan = json.loads(
    Path(r"D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\plan.json").read_text(
        encoding="utf-8"
    )
)


def wacc(plan_obj, adj=0.0):
    w = plan_obj["wacc"]
    coe = (
        w["risk_free_rate"]
        + w["beta"] * w["equity_risk_premium"]
        + w.get("size_premium", 0)
        + w.get("company_specific_premium", 0)
        + w.get("country_risk_premium", 0)
    )
    kod = w["pre_tax_cost_of_debt"] * (1 - w["marginal_tax_rate"])
    return w["target_equity_pct"] * coe + w["target_debt_pct"] * kod + adj


def bridge_net(plan_obj):
    b = plan_obj["ev_to_equity_bridge"]
    net = (
        b["debt"]
        + b["leases"]
        + b["minorities"]
        + b["pensions"]
        + b["preferred_stock"]
        + b["options"]
        + b["other_debt_like_items"]
        - b["cash"]
        - b["associates"]
        - b["non_operating_assets"]
    )
    return net, b["diluted_shares"]


def value_case(
    plan_obj,
    scen_name,
    growth_override=None,
    margin_override=None,
    g_override=None,
    wacc_adj_override=None,
):
    h = plan_obj["historicals"]
    scen = plan_obj["scenarios"][scen_name]
    years = plan_obj["timeline"]["horizon_years"]
    growth = list(growth_override if growth_override is not None else scen["revenue_growth"])
    margins = list(margin_override if margin_override is not None else scen["ebit_margin"])
    if len(growth) < years:
        growth += [growth[-1]] * (years - len(growth))
    if len(margins) < years:
        margins += [margins[-1]] * (years - len(margins))
    tax = scen["tax_rate"] if not isinstance(scen["tax_rate"], list) else scen["tax_rate"][0]
    da_pct = (
        scen["da_percent_revenue"]
        if not isinstance(scen["da_percent_revenue"], list)
        else scen["da_percent_revenue"][0]
    )
    capex_pct = (
        scen["capex_percent_revenue"]
        if not isinstance(scen["capex_percent_revenue"], list)
        else scen["capex_percent_revenue"][0]
    )
    nwc = list(
        scen["nwc_percent_revenue"]
        if isinstance(scen["nwc_percent_revenue"], list)
        else [scen["nwc_percent_revenue"]] * years
    )
    if len(nwc) < years:
        nwc += [nwc[-1]] * (years - len(nwc))
    g = g_override if g_override is not None else scen["terminal_growth_rate"]
    wadj = wacc_adj_override if wacc_adj_override is not None else scen.get("wacc_adjustment", 0)
    disc = wacc(plan_obj, wadj)
    mid = plan_obj["forecast"]["mid_year_convention"]
    rev = h["revenue"]
    nwc_bal = h["net_working_capital"]
    fcfs = []
    for i in range(years):
        rev = rev * (1 + growth[i])
        ebit = rev * margins[i]
        nopat = ebit * (1 - tax)
        da = rev * da_pct
        capex = rev * capex_pct
        nwc_new = rev * nwc[i]
        dnwc = nwc_new - nwc_bal
        nwc_bal = nwc_new
        fcfs.append(nopat + da - capex - dnwc)
    tv = fcfs[-1] * (1 + g) / (disc - g)
    pv = 0.0
    for t, f in enumerate(fcfs, start=1):
        exp = (t - 0.5) if mid else t
        pv += f / ((1 + disc) ** exp)
    tv_exp = (years - 0.5) if mid else years
    pv_tv = tv / ((1 + disc) ** tv_exp)
    ev = pv + pv_tv
    net, shares = bridge_net(plan_obj)
    eq = ev - net
    vps = eq / shares
    return {
        "ev": ev,
        "equity": eq,
        "vps": vps,
        "wacc": disc,
        "tv_pct": pv_tv / ev,
        "pv_ex_tv": pv,
        "fcfs": fcfs,
        "final_rev": rev,
        "final_margin": margins[-1],
        "g": g,
    }


spot = 28.03
base = value_case(plan, "base")
bear = value_case(plan, "downside")
bull = value_case(plan, "upside")
print("BASE", {k: round(v, 4) if isinstance(v, float) else v for k, v in base.items() if k != "fcfs"})
print("BEAR", {k: round(v, 4) if isinstance(v, float) else v for k, v in bear.items() if k != "fcfs"})
print("BULL", {k: round(v, 4) if isinstance(v, float) else v for k, v in bull.items() if k != "fcfs"})

plan["scenarios"]["thesis_fail"] = {
    "revenue_growth": [0.0, -0.01, -0.01, 0.0, 0.01],
    "ebit_margin": [0.32, 0.30, 0.28, 0.275, 0.27],
    "tax_rate": 0.225,
    "da_percent_revenue": 0.055,
    "capex_percent_revenue": 0.065,
    "nwc_percent_revenue": [-0.12, -0.11, -0.10, -0.09, -0.08],
    "terminal_growth_rate": 0.01,
    "wacc_adjustment": 0.0125,
}
tf = value_case(plan, "thesis_fail")
print("THESIS_FAIL", {k: round(v, 4) if isinstance(v, float) else v for k, v in tf.items() if k != "fcfs"})

lo, hi = -0.02, 0.12
for _ in range(60):
    midg = (lo + hi) / 2
    v = value_case(plan, "base", growth_override=[midg] * 5)["vps"]
    if v > spot:
        hi = midg
    else:
        lo = midg
implied_g = (lo + hi) / 2
print(
    "REVERSE const growth",
    round(implied_g, 4),
    "vps",
    round(value_case(plan, "base", growth_override=[implied_g] * 5)["vps"], 4),
)

lo, hi = 0.0, 0.06
for _ in range(60):
    midg = (lo + hi) / 2
    v = value_case(plan, "base", g_override=midg)["vps"]
    if v > spot:
        hi = midg
    else:
        lo = midg
impl_tg = (lo + hi) / 2
print(
    "REVERSE terminal g",
    round(impl_tg, 4),
    "vps",
    round(value_case(plan, "base", g_override=impl_tg)["vps"], 4),
)

lo, hi = -0.05, 0.05
for _ in range(60):
    midm = (lo + hi) / 2
    margins = [m + midm for m in plan["scenarios"]["base"]["ebit_margin"]]
    v = value_case(plan, "base", margin_override=margins)["vps"]
    if v > spot:
        hi = midm
    else:
        lo = midm
impl_m = (lo + hi) / 2
print(
    "REVERSE margin delta",
    round(impl_m, 4),
    "abs y5",
    round(plan["scenarios"]["base"]["ebit_margin"][-1] + impl_m, 4),
)

mos_pct = 0.18
entry = base["vps"] * (1 - mos_pct)
out = {
    "spot": spot,
    "base_vps": base["vps"],
    "bear_vps": bear["vps"],
    "bull_vps": bull["vps"],
    "thesis_fail_vps": tf["vps"],
    "wacc": wacc(plan),
    "tv_pct_base": base["tv_pct"],
    "reverse_const_growth": implied_g,
    "reverse_terminal_g": impl_tg,
    "reverse_margin_delta": impl_m,
    "mos_pct": mos_pct,
    "mos_entry": entry,
    "upside_to_base": base["vps"] / spot - 1,
    "downside_to_bear": bear["vps"] / spot - 1,
}
Path(r"D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\reverse_dcf_summary.json").write_text(
    json.dumps(out, indent=2), encoding="utf-8"
)
print("MoS", mos_pct, "entry", round(entry, 2))
print("upside to base", round(out["upside_to_base"], 4))
print("downside to bear", round(out["downside_to_bear"], 4))
print("WACC", round(out["wacc"], 5))
print("Wrote reverse_dcf_summary.json")
