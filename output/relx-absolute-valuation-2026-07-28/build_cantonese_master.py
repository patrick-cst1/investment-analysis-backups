"""Build Cantonese master RELX valuation workbook from banker formula workbook."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(r"D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28")
SRC = ROOT / "banker_formula_workbook.xlsx"
OUT = ROOT / "RELX_Absolute_Valuation_Master.xlsx"

# Official pipeline outputs
PIPE = {
    "spot": 28.03,
    "base": 29.12487340994729,
    "bear": 14.69329343224455,
    "bull": 35.20722976571658,
    "thesis_fail": 8.05,
    "wacc": 0.07962,
    "tv_pct": 0.7760652112489483,
    "mos_pct": 0.18,
}
PIPE["mos_entry"] = PIPE["base"] * (1 - PIPE["mos_pct"])

REV = json.loads((ROOT / "reverse_dcf_summary.json").read_text(encoding="utf-8"))

SHEET_RENAME = {
    "Cover": "封面 Cover",
    "Executive Summary": "行政摘要 Executive Summary",
    "Control Panel": "控制面板 Control Panel",
    "Historical Financials": "歷史財務 Historical Financials",
    "Revenue Build": "收入構建 Revenue Build",
    "Margin Cost Build": "利潤成本構建 Margin Cost Build",
    "Working Capital": "營運資金 Working Capital",
    "Capex D&A": "資本開支同折舊 Capex D&A",
    "Tax Schedule": "稅務附表 Tax Schedule",
    "Unlevered FCF": "無槓桿自由現金流 Unlevered FCF",
    "WACC": "加權平均資本成本 WACC",
    "Terminal Value": "終端價值 Terminal Value",
    "DCF Valuation": "DCF 估值 DCF Valuation",
    "Sensitivities": "敏感度 Sensitivities",
    "Checks": "檢查 Checks",
    "Source Notes": "來源附註 Source Notes",
}

# Common English UI labels -> Cantonese (keep technical terms)
PHRASES = [
    ("Company", "公司 Company"),
    ("Ticker", "股票代號 Ticker"),
    ("Valuation Date", "估值日 Valuation Date"),
    ("Current Share Price", "現價 Current Share Price"),
    ("Implied Value / Share", "隱含每股價值 Implied Value / Share"),
    ("Upside / (Downside)", "上升/(下跌)空間 Upside / (Downside)"),
    ("Enterprise Value", "企業價值 Enterprise Value"),
    ("Equity Value", "股本價值 Equity Value"),
    ("Value per Share", "每股價值 Value per Share"),
    ("Base Case", "基準情況 Base Case"),
    ("Downside Case", "下行情況 Bear / Downside"),
    ("Upside Case", "上行情況 Bull / Upside"),
    ("WACC", "WACC"),
    ("Terminal Growth", "終端增長率 Terminal Growth"),
    ("Source", "來源 Source"),
    ("Assumptions", "假設 Assumptions"),
    ("Revenue", "收入 Revenue"),
    ("EBIT", "EBIT"),
    ("EBITDA", "EBITDA"),
    ("Net Debt", "淨負債 Net Debt"),
    ("Diluted Shares", "攤薄股本 Diluted Shares"),
    ("Risk-Free Rate", "無風險利率 Risk-Free Rate"),
    ("Equity Risk Premium", "股權風險溢價 Equity Risk Premium"),
    ("Beta", "Beta"),
    ("Cost of Equity", "股本成本 Cost of Equity"),
    ("Cost of Debt", "債務成本 Cost of Debt"),
    ("Tax Rate", "稅率 Tax Rate"),
    ("Capex", "資本開支 Capex"),
    ("Working Capital", "營運資金 Working Capital"),
    ("Checks", "檢查 Checks"),
    ("Pass", "通過 Pass"),
    ("Fail", "失敗 Fail"),
    ("Warning", "警告 Warning"),
    ("Historical", "歷史 Historical"),
    ("Forecast", "預測 Forecast"),
    ("Scenario", "情景 Scenario"),
    ("Sensitivity", "敏感度 Sensitivity"),
]


def translate_cell_value(val):
    if not isinstance(val, str):
        return val
    out = val
    # Longer phrases first
    for eng, yue in sorted(PHRASES, key=lambda x: len(x[0]), reverse=True):
        if eng in out and yue not in out:
            out = out.replace(eng, yue)
    return out


def style_header(cell):
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E79")
    cell.alignment = Alignment(wrap_text=True, vertical="center")


def add_summary_sheet(wb):
    if "估值摘要 Valuation Summary" in wb.sheetnames:
        del wb["估值摘要 Valuation Summary"]
    ws = wb.create_sheet("估值摘要 Valuation Summary", 0)
    thin = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    rows = [
        ["欄位 Field", "輸出 Output", "假設 / Thesis"],
        [
            "Current price, timestamp and source",
            f"£{PIPE['spot']:.2f} (2,803 GBp); 2026-07-28 13:50 UTC; Yahoo Finance REL.L",
            "只用嚟比較同 Reverse DCF；唔用來校準 Standalone Base",
        ],
        [
            "Bear fair value per share",
            f"£{PIPE['bear']:.2f}",
            "低單位數增長、margin 受壓、terminal g 1.5%、WACC +75bps（AI/Open Access/定價壓力）",
        ],
        [
            "Standalone Base fair value per share",
            f"£{PIPE['base']:.2f}",
            "增長由 ~6.5% 回落至 ~4.5%；adj. EBIT margin 升至 ~36.8%；g=2.5%；WACC ~8.0%；無 extra risk premium",
        ],
        [
            "Bull fair value per share",
            f"£{PIPE['bull']:.2f}",
            "Legal/Risk/STM analytics 加速；margin 至 ~38.5%；g=2.8%；唔降低 WACC（避免 assumption stacking）",
        ],
        [
            "Thesis-fail reference",
            f"約 £{PIPE['thesis_fail']:.2f}",
            "結構性 AI 取代 Legal + STM Open Access 壓力 + Risk 定價壓縮；增長接近 0/-；margin 跌至 ~27%；WACC +125bps。同普通 Bear materially distinct",
        ],
        [
            "Thesis-success reference",
            "唔另列（同 Bull 無足够 material 差異）",
            "Bull 已反映 AI attach / mix-shift 成功路徑",
        ],
        [
            "Indicative margin-of-safety entry price",
            f"£{PIPE['mos_entry']:.2f}",
            f"選定 MoS {PIPE['mos_pct']:.0%}：高 TV 依賴（~78% EV）、AI narrative 不確定、beta/ERP 判斷、FX；部分被高質 recurring cash flow / IG 資產負債表抵銷。唔係用 Bear FV 代替",
        ],
        [
            "Confidence",
            "Medium / 62",
            "Filing 驗證強；但 WACC/beta 屬分析師判斷、缺三年完整 historical 展開、NWC 未拆分、TV 佔比高 → screen-grade 至 senior-review-ready",
        ],
        [
            "What current price implies",
            "現價約等於略低於 Base（約 -4% vs Base FV）",
            f"Reverse DCF：若維持 Base margin/WACC，隱含約 {REV['reverse_const_growth']:.1%} 恆定五年增長，或 terminal g ≈ {REV['reverse_terminal_g']:.1%}，或 EBIT margin 約低 {abs(REV['reverse_margin_delta'])*100:.1f}ppt。市場大致 price in 持續 mid-single-digit 增長 + 穩定高 margin，但未 price in Bull 加速",
        ],
    ]
    for r, row in enumerate(rows, 1):
        for c, val in enumerate(row, 1):
            cell = ws.cell(r, c, val)
            cell.border = thin
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if r == 1:
                style_header(cell)
    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 55
    ws.column_dimensions["C"].width = 70
    ws.row_dimensions[1].height = 22
    for i in range(2, len(rows) + 1):
        ws.row_dimensions[i].height = 55

    # Methodology block
    ws["A12"] = "方法論同判斷 Methodology & Judgment"
    style_header(ws["A12"])
    ws.merge_cells("A12:C12")
    notes = [
        "點解用 FCFF DCF：RELX 係成熟、高 recurring、投資級槓桿嘅 information analytics / decision tools 公司，唔係銀行/保險（唔用 DDM 作主方法），亦唔係資產型 NAV 公司。Adjusted operating profit 用作 EBIT proxy（剔除 acquired intangible amortisation），符合公司自身 APM 同現金創造現實。",
        "Base vs Bear/Bull：Base = evidence-weighted 最可能結果（mix-shift 持續、成本增長低於收入）；Bear = 顛覆同定價壓力令增長同 margin 同時惡化；Bull = AI attach 令增長同 margin 同時更好，但唔再額外降 WACC。",
        "最敏感 inputs：WACC × terminal growth（value range 最大）；其次 revenue growth × EBIT margin；TV 佔 EV ~78%。",
        "Margin of safety 有冇重複扣減：Base 無額外 company-specific premium；Bear 的 +75bps WACC 只反映未完全寫入 cash flow 的叙事風險。MoS 18% 針對剩餘 forecast/TV/AI 不確定，唔重複扣減已反映喺 net debt、tax、reinvestment 嘅項目。",
        "Source limitations：H1 2026 net debt 同 YE2025 associates/other investments 有 period mismatch；beta/ERP 非直接 market feed；缺完整三年 historical tab 同 AR/AP 拆分；Yahoo 現價非交易所官方 tape（已標 web_research）。",
        f"模型狀態：formula workbook hard failures = 0；官方 pipeline model_status = screen-grade；Standalone Base FV £{PIPE['base']:.2f} vs 現價 £{PIPE['spot']:.2f}。",
    ]
    for i, t in enumerate(notes):
        ws.cell(13 + i, 1, t)
        ws.merge_cells(start_row=13 + i, start_column=1, end_row=13 + i, end_column=3)
        ws.cell(13 + i, 1).alignment = Alignment(wrap_text=True)
        ws.row_dimensions[13 + i].height = 48


def add_reverse_sheet(wb):
    name = "反向DCF Reverse DCF"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name, 1)
    ws["A1"] = "反向 DCF（只分析市場定價；唔校準 Standalone Base）"
    style_header(ws["A1"])
    ws.merge_cells("A1:C1")
    data = [
        ["項目", "數值", "說明"],
        ["現價 Current price", PIPE["spot"], "GBP per share"],
        ["Standalone Base FV", round(PIPE["base"], 2), "Pipeline banker/deterministic output"],
        ["現價 / Base", round(PIPE["spot"] / PIPE["base"], 4), "約 96% of Base"],
        ["隱含恆定五年 revenue growth", round(REV["reverse_const_growth"], 4), "維持 Base margins / WACC / terminal g"],
        ["隱含 terminal growth", round(REV["reverse_terminal_g"], 4), "維持 Base operating path"],
        ["隱含 EBIT margin parallel shift", round(REV["reverse_margin_delta"], 4), "負值 = 低於 Base margin path"],
        ["市場隱含 thesis", "大致 price in 持續 mid-single-digit 有機增長 + 高三十段 margin；未要求 Bull 加速，亦未假設 Thesis-fail 結構破壞", ""],
    ]
    for r, row in enumerate(data, 3):
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v)
            if r == 3:
                style_header(cell)
            cell.alignment = Alignment(wrap_text=True)
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 60


def add_challenge_sheet(wb):
    name = "獨立挑戰 Challenge"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name, 2)
    ws["A1"] = "獨立挑戰（sequential challenge；非獨立 subagent）"
    style_header(ws["A1"])
    ws.merge_cells("A1:C1")
    rows = [
        ["議題", "發現", "對 Base 的處理"],
        ["Unsupported optimism", "增長 path 由 6.5%→4.5% 接近近期 underlying 7%，但 reported GBP 增長受 FX/print 拖累；有輕微偏樂觀風險", "保留 Base；敏感度已覆蓋 -200bps growth"],
        ["Unsupported conservatism", "未喺 Base 額外加 company-specific premium；Rf 已反映較高 gilt", "正確：唔雙重懲罰"],
        ["Assumption stacking", "Bull 同時更高 growth+margin+terminal g，但 WACC 不變；Bear 同時更差 operating + 更高 WACC", "Bull OK；Bear 的 +75bps 披露為殘餘叙事風險，可能有輕微同 cash-flow 風險重疊"],
        ["Double counting", "若將 AI 風險同時寫入低增長同高 WACC，有部分重疊", "已接受輕微重疊只在 Bear；Base 無"],
        ["Methodology fit", "FCFF + adjusted EBIT proxy 適合 RELX；SOTP 可作交叉但唔作主方法（segments 共享 tech/overhead）", "維持 FCFF 主方法"],
        ["Terminal dependency", f"TV ≈ {PIPE['tv_pct']:.0%} of EV", "用 exit multiple cross-check 14.5x；MoS 反映 TV 不確定"],
        ["Capital structure / dilution", "用 H1 net debt 組成 + 7/22 share count；剩餘 £400m buyback 未調整 shares", "FCFF EV 不受 buyback 影響；VPS 用最新 shares 合理"],
        ["Period mismatch", "Associates/other investments 用 YE2025；net debt 用 H1 2026", "金額相對 EV 細；已在 Source Notes 標示"],
    ]
    for r, row in enumerate(rows, 3):
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if r == 3:
                style_header(cell)
        ws.row_dimensions[r].height = 40
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 70
    ws.column_dimensions["C"].width = 45


def main():
    shutil.copy2(SRC, OUT)
    wb = load_workbook(OUT)

    # Translate sheet names
    for old, new in SHEET_RENAME.items():
        if old in wb.sheetnames:
            wb[old].title = new

    # Translate string cells (values only; keep formulas)
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and not str(cell.value).startswith("="):
                    cell.value = translate_cell_value(cell.value)

    add_summary_sheet(wb)
    add_reverse_sheet(wb)
    add_challenge_sheet(wb)

    # Cover note in Cantonese at top if Cover exists
    cover_name = "封面 Cover"
    if cover_name in wb.sheetnames:
        cover = wb[cover_name]
        cover["A1"] = "RELX PLC Absolute Valuation｜Standalone Base 證據加權 FCFF DCF｜workbook 內文廣東話（technical terms 保留英文）"
        cover["A1"].font = Font(bold=True, size=14, color="1F4E79")

    wb.save(OUT)
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
