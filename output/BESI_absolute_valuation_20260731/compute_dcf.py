# -*- coding: utf-8 -*-
"""BESI cycle-aware FCFF DCF engine (advanced packaging / hybrid bonding drivers)."""
from __future__ import annotations

from copy import deepcopy
from typing import Any


CASES = {
    "bear": {
        "label": "Bear",
        "thesis": "AI packaging 消化 + hybrid bonding 競爭加劇 + 傳統 assembly 再轉弱；未能接近 LT revenue band。",
        "revenue": [920.0, 1050.0, 1150.0, 1200.0, 1220.0],
        "ebit_margin": [0.35, 0.36, 0.375, 0.38, 0.37],
        "gross_margin": [0.625, 0.625, 0.62, 0.62, 0.615],
        "hb_ai_order_share": [0.45, 0.40, 0.38, 0.35, 0.33],
        "da_pct_rev": 0.025,
        "reinvest_pct_rev": [0.045, 0.040, 0.035, 0.032, 0.030],
        "nwc_pct_rev": 0.18,
        "tax_rate": 0.14,
        "wacc_adj": 0.004,
        "terminal_g": 0.020,
        "terminal_ebit_margin": 0.34,
        "terminal_reinvest_pct": 0.028,
    },
    "base": {
        "label": "Standalone Base",
        "thesis": "Multi-year AI advanced packaging cycle 持續；hybrid bonding adoption 擴大；2030 到達 Investor Day revenue band 中低端、op margin 接近 midpoint；terminal 回落到 through-cycle margin（唔用 peak 作永續）。",
        "revenue": [1000.0, 1300.0, 1550.0, 1750.0, 1850.0],
        "ebit_margin": [0.40, 0.44, 0.47, 0.49, 0.50],
        "gross_margin": [0.64, 0.635, 0.635, 0.63, 0.63],
        "hb_ai_order_share": [0.58, 0.55, 0.52, 0.48, 0.45],
        "da_pct_rev": 0.025,
        "reinvest_pct_rev": [0.040, 0.038, 0.035, 0.032, 0.030],
        "nwc_pct_rev": 0.18,
        "tax_rate": 0.14,
        "wacc_adj": 0.0,
        "terminal_g": 0.025,
        "terminal_ebit_margin": 0.43,
        "terminal_reinvest_pct": 0.028,
    },
    "bull": {
        "label": "Bull",
        "thesis": "Hybrid bonding / CoWoS / photonics 滲透加速，接近 2026 Investor Day mid-high LT targets；opex leverage 充分發揮。",
        "revenue": [1080.0, 1400.0, 1750.0, 2000.0, 2100.0],
        "ebit_margin": [0.42, 0.48, 0.52, 0.53, 0.54],
        "gross_margin": [0.65, 0.645, 0.64, 0.64, 0.635],
        "hb_ai_order_share": [0.65, 0.62, 0.60, 0.58, 0.55],
        "da_pct_rev": 0.024,
        "reinvest_pct_rev": [0.042, 0.040, 0.038, 0.035, 0.032],
        "nwc_pct_rev": 0.17,
        "tax_rate": 0.14,
        "wacc_adj": 0.0,
        "terminal_g": 0.025,
        "terminal_ebit_margin": 0.48,
        "terminal_reinvest_pct": 0.028,
    },
    "thesis_fail": {
        "label": "Thesis-fail",
        "thesis": "Hybrid bonding share 失落 / AI packaging 長周期消化變成延長 downturn；同普通 Bear 喺 mid-cycle level 明顯更差。",
        "revenue": [850.0, 780.0, 820.0, 850.0, 880.0],
        "ebit_margin": [0.30, 0.26, 0.27, 0.28, 0.28],
        "gross_margin": [0.60, 0.59, 0.59, 0.60, 0.60],
        "hb_ai_order_share": [0.35, 0.28, 0.25, 0.25, 0.25],
        "da_pct_rev": 0.028,
        "reinvest_pct_rev": [0.035, 0.030, 0.028, 0.028, 0.028],
        "nwc_pct_rev": 0.20,
        "tax_rate": 0.15,
        "wacc_adj": 0.008,
        "terminal_g": 0.015,
        "terminal_ebit_margin": 0.26,
        "terminal_reinvest_pct": 0.025,
    },
}


WACC_INPUTS = {
    "risk_free_rate": 0.0275,  # German Bund ~2.6-3.1% band; analyst estimate 2.75%
    "beta": 1.30,  # fundamental business beta; TradingView 1Y beta ~2.46 reflects trading vol (not used in Base)
    "erp": 0.050,
    "size_premium": 0.0,
    "company_specific_premium": 0.0,  # Base: no stacking; cyclicality in beta + forecast path
    "pre_tax_cost_of_debt": 0.038,  # ~senior notes YTM cross-check (TradingView bond ~3.8%)
    "marginal_tax_rate": 0.15,
    "target_equity_weight": 0.90,
    "target_debt_weight": 0.10,
}


BRIDGE = {
    "cash_and_deposits": 509.094,  # 349.094 + 160.000
    "gross_debt": 345.084,
    "leases": 12.929,  # 2.384 + 10.545
    "nci": 0.0,
    "associates": 0.0,
    "other_debt_like": 0.0,
    "diluted_shares_m": 80.930306,  # Q2-26 diluted share count
    "company_net_cash": 164.0,  # reported, excludes leases
}


MARKET = {
    "current_price": 197.50,
    "price_asof": "2026-07-30",
    "price_source": "TradingView EURONEXT:BESI close €197.50 (+4.22%); cross-check Stockopedia €196.30",
    "currency": "EUR",
    "valuation_date": "2026-07-31",
}


HISTORICALS = {
    "fy2024": {
        "revenue": 607.5,
        "orders": 586.7,
        "gross_margin": 0.652,
        "ebit": 195.6,
        "ebit_margin": 0.322,
        "net_income": 182.0,
        "source": "reported Q4-24 / FY-24 PR",
    },
    "fy2025": {
        "revenue": 591.3,
        "orders": 685.0,
        "gross_margin": 0.633,
        "ebit": 173.1,
        "ebit_margin": 0.293,
        "net_income": 131.6,
        "net_cash": 36.0,
        "source": "reported Q4-25 / FY-25 PR",
    },
    "h1_2026": {
        "revenue": 434.7,
        "orders": 562.6,
        "gross_margin": 0.647,
        "ebit": 172.7,
        "ebit_margin": 0.397,
        "net_income": 140.6,
        "net_cash": 164.0,
        "ltm_orders": 987.6,
        "hb_customers": 21,
        "ai_order_share": 0.60,
        "source": "reported Q2-26 / H1-26 PR + Half Year Report",
    },
    "q3_26_guide": {
        "revenue_growth_qoq": (0.10, 0.15),
        "gross_margin": (0.63, 0.65),
        "opex_vs_q2": (0.00, 0.05),
        "q2_revenue": 249.9,
        "q2_opex": 55.3,
        "source": "company_guidance Q2-26 PR",
    },
    "investor_day_2026": {
        "lt_revenue": (1700.0, 2200.0),
        "lt_op_margin": (0.45, 0.55),
        "source": "company Investor Day PR 18 Jun 2026",
    },
}


def wacc(adj: float = 0.0) -> dict[str, float]:
    w = WACC_INPUTS
    ke = (
        w["risk_free_rate"]
        + w["beta"] * w["erp"]
        + w["size_premium"]
        + w["company_specific_premium"]
    )
    kd_at = w["pre_tax_cost_of_debt"] * (1 - w["marginal_tax_rate"])
    base = w["target_equity_weight"] * ke + w["target_debt_weight"] * kd_at
    return {"ke": ke, "kd_at": kd_at, "wacc": base + adj}


def run_case(case_key: str, prior_revenue: float = 591.3) -> dict[str, Any]:
    c = deepcopy(CASES[case_key])
    w = wacc(c["wacc_adj"])
    years = [2026, 2027, 2028, 2029, 2030]
    rows = []
    pv_fcf = 0.0
    prev_rev = prior_revenue
    for i, yr in enumerate(years):
        rev = c["revenue"][i]
        ebit = rev * c["ebit_margin"][i]
        nopat = ebit * (1 - c["tax_rate"])
        da = rev * c["da_pct_rev"]
        reinvest = rev * c["reinvest_pct_rev"][i]
        dnwc = (rev - prev_rev) * c["nwc_pct_rev"]
        fcf = nopat + da - reinvest - dnwc
        df = 1 / ((1 + w["wacc"]) ** (i + 1))
        pv = fcf * df
        pv_fcf += pv
        rows.append(
            {
                "year": yr,
                "revenue": rev,
                "yoy": (rev / prev_rev - 1) if prev_rev else None,
                "gross_margin": c["gross_margin"][i],
                "ebit_margin": c["ebit_margin"][i],
                "ebit": ebit,
                "nopat": nopat,
                "da": da,
                "reinvest": reinvest,
                "dnwc": dnwc,
                "fcf": fcf,
                "df": df,
                "pv_fcf": pv,
                "hb_ai_order_share": c["hb_ai_order_share"][i],
            }
        )
        prev_rev = rev

    # Terminal: normalize to through-cycle margin / reinvestment supporting g
    final_rev = c["revenue"][-1]
    term_rev = final_rev * (1 + c["terminal_g"])
    term_ebit = term_rev * c["terminal_ebit_margin"]
    term_nopat = term_ebit * (1 - c["tax_rate"])
    term_da = term_rev * c["da_pct_rev"]
    term_reinvest = term_rev * c["terminal_reinvest_pct"]
    # ΔNWC for perpetual growth ≈ g * NWC; NWC = nwc_pct * rev
    term_dnwc = c["nwc_pct_rev"] * term_rev * c["terminal_g"]
    term_fcf = term_nopat + term_da - term_reinvest - term_dnwc
    tv = term_fcf / (w["wacc"] - c["terminal_g"])
    tv_df = 1 / ((1 + w["wacc"]) ** len(years))
    pv_tv = tv * tv_df
    ev = pv_fcf + pv_tv

    b = BRIDGE
    equity = (
        ev
        + b["cash_and_deposits"]
        - b["gross_debt"]
        - b["leases"]
        - b["nci"]
        - b["other_debt_like"]
        + b["associates"]
    )
    per_share = equity / b["diluted_shares_m"]

    return {
        "case": case_key,
        "label": c["label"],
        "thesis": c["thesis"],
        "assumptions": c,
        "wacc": w["wacc"],
        "ke": w["ke"],
        "rows": rows,
        "term_fcf": term_fcf,
        "tv": tv,
        "pv_tv": pv_tv,
        "pv_fcf": pv_fcf,
        "ev": ev,
        "equity": equity,
        "per_share": per_share,
        "tv_share_of_ev": pv_tv / ev if ev else None,
        "exit_implied_ev_ebit": tv / (final_rev * c["ebit_margin"][-1]),
    }


def reverse_dcf_implied_terminal_g(
    price: float | None = None,
    case_key: str = "base",
    g_lo: float = -0.02,
    g_hi: float = 0.06,
    tol: float = 1e-6,
) -> dict[str, Any]:
    """Solve terminal g such that Base operating path + TV = market EV."""
    price = MARKET["current_price"] if price is None else price
    b = BRIDGE
    mkt_equity = price * b["diluted_shares_m"]
    mkt_ev = (
        mkt_equity
        - b["cash_and_deposits"]
        + b["gross_debt"]
        + b["leases"]
        + b["nci"]
        + b["other_debt_like"]
        - b["associates"]
    )
    base = run_case(case_key)
    # binary search g that reproduces mkt_ev holding explicit forecast fixed
    c = deepcopy(CASES[case_key])
    w = wacc(c["wacc_adj"])["wacc"]
    final_rev = c["revenue"][-1]
    tax = c["tax_rate"]
    da_pct = c["da_pct_rev"]
    nwc = c["nwc_pct_rev"]
    term_margin = c["terminal_ebit_margin"]
    term_reinvest = c["terminal_reinvest_pct"]
    years = 5

    def ev_at_g(g: float) -> float:
        if g >= w - 1e-6:
            return float("inf")
        term_rev = final_rev * (1 + g)
        term_nopat = term_rev * term_margin * (1 - tax)
        term_fcf = (
            term_nopat
            + term_rev * da_pct
            - term_rev * term_reinvest
            - nwc * term_rev * g
        )
        tv = term_fcf / (w - g)
        pv_tv = tv / ((1 + w) ** years)
        return base["pv_fcf"] + pv_tv

    lo, hi = g_lo, g_hi
    # expand if needed
    for _ in range(40):
        if ev_at_g(lo) <= mkt_ev <= ev_at_g(min(hi, w - 0.001)):
            break
        lo -= 0.01
        hi = min(hi + 0.01, w - 0.0015)
    for _ in range(80):
        mid = (lo + hi) / 2
        if ev_at_g(mid) < mkt_ev:
            lo = mid
        else:
            hi = mid
        if abs(hi - lo) < tol:
            break
    g_star = (lo + hi) / 2
    # also solve implied terminal EBIT margin at Base g
    g_fix = c["terminal_g"]

    def ev_at_margin(m: float) -> float:
        term_rev = final_rev * (1 + g_fix)
        term_nopat = term_rev * m * (1 - tax)
        term_fcf = (
            term_nopat
            + term_rev * da_pct
            - term_rev * term_reinvest
            - nwc * term_rev * g_fix
        )
        tv = term_fcf / (w - g_fix)
        return base["pv_fcf"] + tv / ((1 + w) ** years)

    m_lo, m_hi = 0.15, 0.70
    for _ in range(80):
        mid = (m_lo + m_hi) / 2
        if ev_at_margin(mid) < mkt_ev:
            m_lo = mid
        else:
            m_hi = mid
    m_star = (m_lo + m_hi) / 2

    return {
        "market_price": price,
        "market_equity": mkt_equity,
        "market_ev": mkt_ev,
        "base_ev": base["ev"],
        "base_ps": base["per_share"],
        "implied_terminal_g_holding_base_ops": g_star,
        "implied_terminal_ebit_margin_at_base_g": m_star,
        "upside_vs_base": base["per_share"] / price - 1,
    }


def mos_entry(base_ps: float, mos_pct: float) -> float:
    return base_ps * (1 - mos_pct)


if __name__ == "__main__":
    for k in ["bear", "base", "bull", "thesis_fail"]:
        r = run_case(k)
        print(k, round(r["per_share"], 2), round(r["ev"], 1), round(r["wacc"], 4), round(r["tv_share_of_ev"], 3))
    print(reverse_dcf_implied_terminal_g())
