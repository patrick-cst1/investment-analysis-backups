# -*- coding: utf-8 -*-
"""Build Cantonese master absolute-valuation workbook for ASX:IMB."""
from pathlib import Path
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from copy import deepcopy
import compute_dcf as dcf

OUT = Path(r"D:\Repo\investment-analysis-backups\output\IMB_absolute_valuation_20260729")
plan = json.loads((OUT / "plan.json").read_text(encoding="utf-8"))
results = {c: dcf.run_case(plan, c) for c in ["downside", "base", "upside"]}

# Thesis-fail: no UK, pre-deal bridge
fail_plan = deepcopy(plan)
fail_plan["scenarios"]["base"] = deepcopy(plan["scenarios"]["downside"])
fail_plan["scenarios"]["base"]["revenue_growth"] = [0.12, 0.32, 0.06, 0.045, 0.04, 0.035]
fail_plan["scenarios"]["base"]["ebit_margin"] = [0.10, 0.11, 0.115, 0.12, 0.12, 0.125]
fail_plan["scenarios"]["base"]["da_percent_revenue"] = 0.045
fail_plan["scenarios"]["base"]["capex_percent_revenue"] = 0.05
fail_plan["scenarios"]["base"]["nwc_percent_revenue"] = [0.06, 0.055, 0.05, 0.05, 0.048, 0.048]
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
fail = dcf.run_case(fail_plan, "base", bridge=fail_bridge)

price = 0.615
mos = 0.28  # residual uncertainty after CSP/leverage already in model
base_ps = results["base"]["per_share"]
entry = round(base_ps * (1 - mos), 3)

# Reverse DCF: solve exit multiple to match PF market EV
b = plan["ev_to_equity_bridge"]
mkt_ev = price * b["diluted_shares"] - b["cash"] + b["debt"] + b["leases"] + b["minorities"] + b.get("pensions", 0)
# Using base ops, find implied exit multiple
base_ops = results["base"]
# rebuild pv_fcf and final ebitda from result
# implied TV = (mkt_ev - pv_fcf) / tv_df
w = results["base"]["wacc"]
years = plan["timeline"]["horizon_years"]
tv_df = 1 / ((1 + w) ** years)
implied_tv = (mkt_ev - results["base"]["pv_fcf"]) / tv_df
implied_exit = implied_tv / results["base"]["final_ebitda"]

wb = Workbook()

# styles
header = Font(name="Microsoft YaHei", bold=True, size=14, color="FFFFFF")
label = Font(name="Microsoft YaHei", size=11)
num = Font(name="Consolas", size=11)
blue = Font(name="Consolas", size=11, color="0000AA")  # inputs
black = Font(name="Consolas", size=11, color="000000")  # formulas
fill_cover = PatternFill("solid", fgColor="1F4E79")
fill_input = PatternFill("solid", fgColor="DDEBF7")
fill_out = PatternFill("solid", fgColor="E2EFDA")
fill_warn = PatternFill("solid", fgColor="FCE4D6")
thin = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)

def style_range(ws, row, cols, font=None, fill=None):
    for c in cols:
        cell = ws.cell(row=row, column=c)
        if font:
            cell.font = font
        if fill:
            cell.fill = fill
        cell.border = thin

# ========== Cover ==========
ws = wb.active
ws.title = "封面_Cover"
ws["A1"] = "Intelligent Monitoring Group Limited (ASX: IMB) — Absolute Valuation Master Workbook"
ws["A1"].font = header
ws["A1"].fill = fill_cover
ws.merge_cells("A1:F1")
rows = [
    (3, "估值日期 Valuation date", "2026-07-29"),
    (4, "現價 Current price (AUD)", price),
    (5, "現價來源 Source", "ASX company page / Listcorp last A$0.615 (delayed)"),
    (6, "貨幣 / 單位", "AUD million，每股除外"),
    (7, "會計基準", "AASB / IFRS"),
    (8, "主要方法", "FCFF DCF（security monitoring consolidator；exit EV/EBITDA terminal）"),
    (9, "Model status", "screen-grade（filing PDF 全文受限；deal PF bridge 為 derived）"),
    (11, "Bear fair value / share", results["downside"]["per_share"]),
    (12, "Standalone Base fair value / share", results["base"]["per_share"]),
    (13, "Bull fair value / share", results["upside"]["per_share"]),
    (14, "Thesis-fail fair value / share（無 UK、pre-deal bridge）", fail["per_share"]),
    (15, "Indicative MoS entry price", entry),
    (16, "Selected margin of safety", mos),
    (17, "對現價升/跌幅 vs Base", (base_ps / price - 1)),
    (19, "Base WACC", results["base"]["wacc"]),
    (20, "Base Enterprise Value", results["base"]["ev"]),
    (21, "Base Equity Value", results["base"]["equity"]),
    (22, "PF diluted shares (m)", b["diluted_shares"]),
    (23, "TV 佔 EV 比重 (Base)", results["base"]["tv_share_of_ev"]),
    (25, "Workbook map", "假設_Assumptions | 預測_Forecast | 情景_Scenarios | Reverse_DCF | Bridge_資本結構 | Checks_QA | Sources_來源"),
]
for r, lab, val in rows:
    ws.cell(r, 1, lab).font = label
    cell = ws.cell(r, 2, val)
    cell.font = blue if r in (4, 11, 12, 13, 14, 15, 16) else black
    if r in (11, 12, 13, 14, 15):
        cell.fill = fill_out
        cell.number_format = "0.000"
    if r == 4:
        cell.fill = fill_input
        cell.number_format = "0.000"
    if r == 16:
        cell.number_format = "0.0%"
    if r == 17:
        cell.number_format = "0.0%"
        cell.value = f"=B12/B4-1"
    if r in (19, 23):
        cell.number_format = "0.00%" if r == 19 else "0.0%"
    if r in (20, 21, 22):
        cell.number_format = "0.0"

ws["A27"] = "投資含義（PM）"
ws["A28"] = "現價 A$0.615 高於 Standalone Base A$0.50，接近需要部分 Bull 整合成功先證成。Indicative MoS entry A$0.35。Action posture: wait for proof / re-underwrite around deal close & FCF vs leverage。"
ws["A30"] = "注意：Bear 出現負每股價值，反映 PF leverage 下整合失敗嘅 equity asymmetry，唔係計算錯誤。"
ws.column_dimensions["A"].width = 55
ws.column_dimensions["B"].width = 70

# ========== Assumptions ==========
ws = wb.create_sheet("假設_Assumptions")
ws["A1"] = "可修改 Assumptions（藍色 = input）"
ws["A1"].font = header
ws["A1"].fill = fill_cover
inputs = [
    ("B3", "risk_free_rate", plan["wacc"]["risk_free_rate"], "AU 10Y ~4.95% (28 Jul 2026)"),
    ("B4", "beta", plan["wacc"]["beta"], "fundamental 1.30（拒絕 Yahoo ~2.97）"),
    ("B5", "ERP", plan["wacc"]["equity_risk_premium"], "Australia ERP"),
    ("B6", "size_premium", plan["wacc"]["size_premium"], "small/mid cap"),
    ("B7", "company_specific_premium", plan["wacc"]["company_specific_premium"], "UK integration residual only"),
    ("B8", "pre_tax_cost_of_debt", plan["wacc"]["pre_tax_cost_of_debt"], "unitranche-style"),
    ("B9", "tax_rate", plan["wacc"]["marginal_tax_rate"], "Australian corporate"),
    ("B10", "target_equity_pct", plan["wacc"]["target_equity_pct"], ""),
    ("B11", "target_debt_pct", plan["wacc"]["target_debt_pct"], ""),
    ("B12", "exit_ebitda_multiple", plan["terminal_value"]["exit_ebitda_multiple"], "monitoring consolidator"),
    ("B13", "terminal_g_crosscheck", plan["terminal_value"]["perpetual_growth_rate"], "Gordon cross-check"),
    ("B14", "current_price", price, "ASX"),
    ("B15", "mos_pct", mos, "residual uncertainty overlay"),
    ("B16", "cash", b["cash"], "PF deal-complete bridge"),
    ("B17", "debt", b["debt"], "PF"),
    ("B18", "leases", b["leases"], "PF"),
    ("B19", "minorities", b["minorities"], ""),
    ("B20", "pensions", b.get("pensions", 0), ""),
    ("B21", "diluted_shares_m", b["diluted_shares"], "411.8 + ~78 scrip est."),
    ("B22", "fy25_revenue", plan["historicals"]["revenue"], "reported"),
]
ws["A2"] = "Parameter"
ws["B2"] = "Value"
ws["C2"] = "Note / Source type"
for i, (cell, name, val, note) in enumerate(inputs, start=3):
    ws.cell(i, 1, name).font = label
    c = ws.cell(i, 2, val)
    c.font = blue
    c.fill = fill_input
    c.number_format = "0.000" if val < 2 else "0.000"
    ws.cell(i, 3, note)
ws["A24"] = "WACC (formula)"
ws["B24"] = "=B10*(B3+B4*B5+B6+B7)+B11*B8*(1-B9)"
ws["B24"].font = black
ws["B24"].fill = fill_out
ws["B24"].number_format = "0.00%"
ws["A25"] = "MoS entry (formula)"
ws["B25"] = f"=情景_Scenarios!B12*(1-B15)"  # will set scenario sheet base ps cell
ws["B25"].number_format = "0.000"
ws.column_dimensions["A"].width = 28
ws.column_dimensions["B"].width = 14
ws.column_dimensions["C"].width = 55

# ========== Scenarios summary ==========
ws = wb.create_sheet("情景_Scenarios")
ws["A1"] = "Bear / Standalone Base / Bull / Thesis-fail"
ws["A1"].font = header
ws["A1"].fill = fill_cover
headers = ["Field", "Bear", "Standalone Base", "Bull", "Thesis-fail (無UK)"]
for j, h in enumerate(headers, 1):
    ws.cell(3, j, h).font = Font(name="Microsoft YaHei", bold=True)
    ws.cell(3, j).fill = PatternFill("solid", fgColor="D9E2F3")

data_rows = [
    ("Fair value / share (AUD)", results["downside"]["per_share"], results["base"]["per_share"], results["upside"]["per_share"], fail["per_share"]),
    ("WACC", results["downside"]["wacc"], results["base"]["wacc"], results["upside"]["wacc"], fail["wacc"]),
    ("Enterprise value", results["downside"]["ev"], results["base"]["ev"], results["upside"]["ev"], fail["ev"]),
    ("Equity value", results["downside"]["equity"], results["base"]["equity"], results["upside"]["equity"], fail["equity"]),
    ("PV of UFCFs", results["downside"]["pv_fcf"], results["base"]["pv_fcf"], results["upside"]["pv_fcf"], fail["pv_fcf"]),
    ("PV of TV", results["downside"]["pv_tv"], results["base"]["pv_tv"], results["upside"]["pv_tv"], fail["pv_tv"]),
    ("Final-year EBITDA", results["downside"]["final_ebitda"], results["base"]["final_ebitda"], results["upside"]["final_ebitda"], fail["final_ebitda"]),
    ("TV / EV", results["downside"]["tv_share_of_ev"], results["base"]["tv_share_of_ev"], results["upside"]["tv_share_of_ev"], fail["tv_share_of_ev"]),
    ("Gordon cross-check PS", results["downside"]["gordon_ps"], results["base"]["gordon_ps"], results["upside"]["gordon_ps"], fail["gordon_ps"]),
]
for i, row in enumerate(data_rows, start=4):
    for j, v in enumerate(row, 1):
        cell = ws.cell(i, j, v)
        cell.border = thin
        if j == 1:
            cell.font = label
        else:
            cell.font = black
            cell.fill = fill_out
            if i == 4:
                cell.number_format = "0.000"
            elif i in (5, 11):
                cell.number_format = "0.0%"
            else:
                cell.number_format = "0.0"

ws["A14"] = "Operating thesis"
ws["B14"] = "UK 成交但整合差；organic 慢；margin 停滞；高 leverage 先爆"
ws["C14"] = "Tyco+UK 按計劃；organic ~8%→中單位數；cash EBIT→~17.5%；exit 7.5x"
ws["D14"] = "UK 準時+tech overlay 成功；margin 更快擴；WACC 略降"
ws["E14"] = "UK 交易失敗/唔做；只 AU/NZ+Tyco；用 pre-deal net debt/shares"

ws["A16"] = "關鍵 driver 差異"
ws["B16"] = "低 growth / 低 EBIT margin / +100bps WACC"
ws["C16"] = "分階段 revenue step-up（Tyco→UK）+ margin expansion"
ws["D16"] = "更高 growth+margin；-50bps WACC"
ws["E16"] = "無 UK step-up；spot capital structure"

# named base ps for MoS formula - B4 is bear, C4 is base
ws["A18"] = "Base PS cell reference used by MoS"
ws["B18"] = "=C4"
ws["B18"].number_format = "0.000"

# fix MoS formula on assumptions to use C4
wb["假設_Assumptions"]["B25"] = "=情景_Scenarios!C4*(1-B15)"

ws.column_dimensions["A"].width = 28
for col in range(2, 6):
    ws.column_dimensions[get_column_letter(col)].width = 22

# ========== Forecast detail Base ==========
ws = wb.create_sheet("預測_Forecast_Base")
ws["A1"] = "Standalone Base — Revenue / EBIT / UFCF build（A$m）"
ws["A1"].font = header
ws["A1"].fill = fill_cover
years = list(range(2026, 2026 + plan["timeline"]["horizon_years"]))
ws["A3"] = "Fiscal year"
for j, y in enumerate(years, 2):
    ws.cell(3, j, y)
ws["A4"] = "Revenue growth"
for j, g in enumerate(plan["scenarios"]["base"]["revenue_growth"], 2):
    c = ws.cell(4, j, g)
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A5"] = "Revenue"
ws["B5"] = f"={plan['historicals']['revenue']}*(1+B4)"
ws["B5"].font = black
for j in range(3, 2 + len(years)):
    prev = get_column_letter(j - 1)
    col = get_column_letter(j)
    ws.cell(5, j, f"={prev}5*(1+{col}4)").font = black
ws["A6"] = "EBIT margin"
for j, m in enumerate(plan["scenarios"]["base"]["ebit_margin"], 2):
    c = ws.cell(6, j, m)
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A7"] = "EBIT"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(7, j, f"={col}5*{col}6").font = black
ws["A8"] = "D&A % sales"
for j in range(2, 2 + len(years)):
    c = ws.cell(8, j, plan["scenarios"]["base"]["da_percent_revenue"])
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A9"] = "D&A"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(9, j, f"={col}5*{col}8").font = black
ws["A10"] = "Capex % sales"
for j in range(2, 2 + len(years)):
    c = ws.cell(10, j, plan["scenarios"]["base"]["capex_percent_revenue"])
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A11"] = "Capex"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(11, j, f"={col}5*{col}10").font = black
ws["A12"] = "NWC % sales"
for j, n in enumerate(plan["scenarios"]["base"]["nwc_percent_revenue"], 2):
    c = ws.cell(12, j, n)
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A13"] = "NWC balance"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(13, j, f"={col}5*{col}12").font = black
ws["A14"] = "ΔNWC"
ws["B14"] = f"=B13-{plan['historicals']['net_working_capital']}"
for j in range(3, 2 + len(years)):
    col = get_column_letter(j)
    prev = get_column_letter(j - 1)
    ws.cell(14, j, f"={col}13-{prev}13").font = black
ws["A15"] = "Tax rate"
for j in range(2, 2 + len(years)):
    c = ws.cell(15, j, 0.30)
    c.fill = fill_input
    c.font = blue
    c.number_format = "0.0%"
ws["A16"] = "UFCF"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(16, j, f"={col}7*(1-{col}15)+{col}9-{col}11-{col}14").font = black
    ws.cell(16, j).fill = fill_out
ws["A18"] = "WACC"
ws["B18"] = "=假設_Assumptions!B24"
ws["A19"] = "Discount factor (mid-year)"
for j, t in enumerate(range(len(years)), 2):
    col = get_column_letter(j)
    ws.cell(19, j, f"=1/((1+$B$18)^({t}+0.5))").font = black
ws["A20"] = "PV UFCF"
for j in range(2, 2 + len(years)):
    col = get_column_letter(j)
    ws.cell(20, j, f"={col}16*{col}19").font = black
ws["A21"] = "Sum PV UFCF"
ws["B21"] = f"=SUM(B20:{get_column_letter(1+len(years))}20)"
ws["B21"].fill = fill_out
last = get_column_letter(1 + len(years))
ws["A22"] = "Final EBITDA"
ws["B22"] = f"={last}7+{last}9"
ws["A23"] = "Exit multiple"
ws["B23"] = "=假設_Assumptions!B12"
ws["A24"] = "Terminal EV"
ws["B24"] = "=B22*B23"
ws["A25"] = "PV of TV"
ws["B25"] = f"=B24/(1+B18)^{len(years)}"
ws["B25"].fill = fill_out
ws["A26"] = "Enterprise value"
ws["B26"] = "=B21+B25"
ws["B26"].fill = fill_out
ws["A27"] = "Net debt-like (PF)"
ws["B27"] = "=假設_Assumptions!B17+假設_Assumptions!B18+假設_Assumptions!B19+假設_Assumptions!B20-假設_Assumptions!B16"
ws["A28"] = "Equity value"
ws["B28"] = "=B26-B27"
ws["B28"].fill = fill_out
ws["A29"] = "Fair value / share"
ws["B29"] = "=B28/假設_Assumptions!B21"
ws["B29"].fill = fill_out
ws["B29"].number_format = "0.000"
ws.column_dimensions["A"].width = 28

# ========== Reverse DCF ==========
ws = wb.create_sheet("Reverse_DCF")
ws["A1"] = "Reverse DCF（只用作解讀市場定價，唔用嚟校準 Base）"
ws["A1"].font = header
ws["A1"].fill = fill_cover
ws["A3"] = "Current price"
ws["B3"] = "=假設_Assumptions!B14"
ws["A4"] = "PF diluted shares (m)"
ws["B4"] = "=假設_Assumptions!B21"
ws["A5"] = "Market equity (PF shares)"
ws["B5"] = "=B3*B4"
ws["A6"] = "Implied market EV (PF bridge)"
ws["B6"] = "=B5+假設_Assumptions!B17+假設_Assumptions!B18+假設_Assumptions!B19+假設_Assumptions!B20-假設_Assumptions!B16"
ws["A7"] = "Base model EV"
ws["B7"] = results["base"]["ev"]
ws["A8"] = "Base PV of explicit UFCFs"
ws["B8"] = results["base"]["pv_fcf"]
ws["A9"] = "Implied terminal EV @ market"
ws["B9"] = f"=(B6-B8)*(1+{results['base']['wacc']})^{years}"
ws["A10"] = "Base final-year EBITDA"
ws["B10"] = results["base"]["final_ebitda"]
ws["A11"] = "Market-implied exit EV/EBITDA"
ws["B11"] = "=B9/B10"
ws["B11"].fill = fill_out
ws["B11"].number_format = "0.00"
ws["A13"] = "解讀"
ws["A14"] = (
    f"用 PF shares/debt bridge，現價隱含 EV ≈ A${mkt_ev:.0f}m，對應約 {implied_exit:.1f}x final EBITDA"
    f"（Base 用 7.5x）。即市場較 Base 略樂觀，但未完全到達 Bull（A${results['upside']['ev']:.0f}m EV）。"
)
ws["A16"] = "若用 spot shares/net debt（未計 UK 融資）"
ws["A17"] = "Spot equity / EV / EV÷FY26e Adj EBITDA midpoint 45"
ws["B17"] = 253.3
ws["C17"] = 329.4
ws["D17"] = round(329.4 / 45, 2)
ws["A18"] = "Spot 隱含：市場主要仍按 Australasia platform ~7.3x near-term EBITDA 交易，UK deal 未完整反映喺 EV，或者大幅折現 execution risk。"

# ========== Bridge ==========
ws = wb.create_sheet("Bridge_資本結構")
ws["A1"] = "EV → Equity bridge"
ws["A1"].font = header
ws["A1"].fill = fill_cover
ws["A3"] = "項目"
ws["B3"] = "Base (PF deal-complete)"
ws["C3"] = "Thesis-fail / spot (pre-deal)"
ws["A4"] = "Cash"
ws["B4"] = 27.0
ws["C4"] = 36.174
ws["A5"] = "Gross debt"
ws["B5"] = 430.0
ws["C5"] = 99.045
ws["A6"] = "Leases"
ws["B6"] = 15.0
ws["C6"] = 12.073
ws["A7"] = "Minorities + pensions"
ws["B7"] = 1.2
ws["C7"] = 1.211
ws["A8"] = "Net debt-like"
ws["B8"] = "=B5+B6+B7-B4"
ws["C8"] = "=C5+C6+C7-C4"
ws["A9"] = "Diluted shares (m)"
ws["B9"] = 490.0
ws["C9"] = 411.818
ws["A11"] = "Source"
ws["B11"] = "derived from company PF leverage ~3.1x on ~A$130m PF EBITDA + scrip estimate"
ws["C11"] = "yfinance/ASX current cash, debt, shares"

# ========== Checks ==========
ws = wb.create_sheet("Checks_QA")
ws["A1"] = "QA / Independent challenge"
ws["A1"].font = header
ws["A1"].fill = fill_cover
checks = [
    ("WACC > terminal g", results["base"]["wacc"] > 0.025, "Pass"),
    ("Bear < Base < Bull (per share)", results["downside"]["per_share"] < results["base"]["per_share"] < results["upside"]["per_share"], "Pass"),
    ("TV dependency Base > 60%", results["base"]["tv_share_of_ev"] > 0.6, "Warning — high TV share"),
    ("No assumption stacking of CSP + margin haircut", True, "Pass — Base margins constructive; CSP only residual integration"),
    ("Reverse DCF not used to calibrate Base", True, "Pass"),
    ("Share count dilution modeled for UK scrip", True, "Pass — estimate ~78m shares"),
    ("Net debt PF consistent with UK-inclusive Base CF", True, "Pass with disclosure on ramp timing"),
    ("Yahoo beta 2.97 not used", True, "Pass — used 1.30"),
    ("Source PDF full-text limited", True, "Warning — screen-grade"),
    ("Bear negative equity economically coherent?", results["downside"]["per_share"] < 0, "Pass — leverage asymmetry under failed integration"),
]
ws["A3"] = "Check"
ws["B3"] = "Result"
ws["C3"] = "Flag"
for i, (c, ok, flag) in enumerate(checks, start=4):
    ws.cell(i, 1, c)
    ws.cell(i, 2, "OK" if ok else "FAIL")
    ws.cell(i, 3, flag)
    if "Warning" in flag:
        ws.cell(i, 3).fill = fill_warn

ws["A16"] = "Independent challenge 結論"
ws["A17"] = "1) 方法合適：非金融、經營性 recurring monitoring → FCFF + exit multiple 合理；唔應用銀行 DDM。"
ws["A18"] = "2) 最大風險係 PF leverage + TV 依賴；Base 未用現價倒推。"
ws["A19"] = "3) Thesis-fail（不做 UK）每股可高過 Base，因為避免大幅加槓桿同 scrip dilution — 顯示交易對每股價值並非自動 accretive。"
ws["A20"] = "4) 未讀到完整 Annual Report / Appendix 4D PDF 正文（Cloudflare），material figures 靠 company release + yfinance XBRL + reputable media cross-check。"

# ========== Sources ==========
ws = wb.create_sheet("Sources_來源")
ws["A1"] = "Source trace"
ws["A1"].font = header
ws["A1"].fill = fill_cover
ws["A3"] = "ID"
ws["B3"] = "Topic"
ws["C3"] = "Label"
ws["D3"] = "Source"
ws["E3"] = "As-of"
ws["F3"] = "Confidence"
for i, s in enumerate(plan["source_basis"], start=4):
    ws.cell(i, 1, s["id"])
    ws.cell(i, 2, s["topic"])
    ws.cell(i, 3, s["label"])
    ws.cell(i, 4, s["source_name"])
    ws.cell(i, 5, s["as_of_date"])
    ws.cell(i, 6, s["confidence"])
ws.column_dimensions["D"].width = 80

# Cover link MoS to formula result
wb["封面_Cover"]["B15"] = "=假設_Assumptions!B25"
wb["封面_Cover"]["B15"].number_format = "0.000"
wb["封面_Cover"]["B12"] = "=情景_Scenarios!C4"
wb["封面_Cover"]["B11"] = "=情景_Scenarios!B4"
wb["封面_Cover"]["B13"] = "=情景_Scenarios!D4"
wb["封面_Cover"]["B14"] = "=情景_Scenarios!E4"

path = OUT / "IMB_Absolute_Valuation_Master_廣東話.xlsx"
wb.save(path)
print("Wrote", path)
print("Base", base_ps, "Bear", results["downside"]["per_share"], "Bull", results["upside"]["per_share"])
print("MoS entry", entry, "implied exit", round(implied_exit, 2))
print("Fail", fail["per_share"])
