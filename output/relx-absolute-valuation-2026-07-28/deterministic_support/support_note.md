# DCF Valuation Report: RELX PLC

**Model status:** `screen-grade`  
**Workbook mode:** `deterministic_export`  
**Valuation date:** 2026-07-28  
**Currency / units:** GBP / £mm except per-share data (GBP)  

## Valuation range
- Scenario value per share range: **14.69 to 35.21**
- Basis: downside/base/upside scenario range

| Scenario | EV | Equity value | Value / share | Discount rate | TV % EV |
|---|---:|---:|---:|---:|---:|
| Base | 59,262.3 | 50,843.3 | 29.12 | 8.0% | 77.6% |
| Downside | 34,069.1 | 25,650.1 | 14.69 | 8.7% | 69.8% |
| Upside | 69,880.3 | 61,461.3 | 35.21 | 8.0% | 79.3% |

## Base-case DCF bridge
- PV of explicit cash flows: **13,270.9**
- PV of terminal value: **45,991.4**
- Enterprise value: **59,262.3**
- Equity value: **50,843.3**
- Value per share: **29.12**

## WACC and terminal value
- Cost of equity: **8.8%**
- WACC: **8.0%**
- Terminal method: **perpetual_growth**
- Terminal growth: **2.5%**
- Implied exit EBITDA multiple: **12.8x**

## Key value drivers
| Driver | Value/share range | Low | High |
|---|---:|---:|---:|
| WACC / Terminal Growth | 26.08 | 20.84 | 46.93 |
| Revenue Growth / EBIT Margin | 12.06 | 23.46 | 35.52 |
| WACC / Exit Multiple | 11.34 | 27.15 | 38.49 |

## QA checks
No hard failures detected.

**Warnings / senior-review items:**
- Terminal value is 77.6% of enterprise value; senior review should pressure-test terminal assumptions.
- Material valuation inputs rely on analyst estimates/placeholders: forecast, terminal_value, wacc

## Source basis
| Topic | Label | Source | As of | Confidence |
|---|---|---|---|---|
| historicals | reported | RELX Results for the year to 31 December 2025 (RNS / company press release PDF, 12 Feb 2026) | 2025-12-31 | high |
| historicals | reported | RELX Results for the six months to 30 June 2026 (SEC Form 6-K EX-99.1, accession 0000929869-26-000054, 23 Jul 2026) | 2026-06-30 | high |
| forecast | analyst_estimate | Evidence-weighted operating case from FY2025/H1 2026 company results, segment outlooks, and mix-shift thesis | 2026-07-28 | medium |
| management_guidance | company_guidance | RELX FY2025 and H1 2026 outlook statements | 2026-07-23 | high |
| wacc | analyst_estimate | UK 10Y gilt (Trading Economics 4.97% on 28 Jul 2026) + CAPM build; cost of debt anchored to recent USD issuance / H1 average interest context | 2026-07-28 | medium |
| terminal_value | analyst_estimate | Perpetual-growth TV with exit EBITDA multiple cross-check | 2026-07-28 | medium |
| net_debt | reported | RELX H1 2026 interim net debt bridge and debt composition (30 Jun 2026), plus post-balance-sheet buybacks disclosed to 22 Jul 2026 | 2026-06-30 | high |
| share_count | reported | RELX H1 2026 share count disclosure | 2026-07-22 | high |
| market_data | web_research | Yahoo Finance chart API REL.L regularMarketPrice | 2026-07-28 | high |
| historicals | reported | RELX Annual Report 2025 Overview PDF (company IR) | 2025-12-31 | high |

## Generated artifacts
- workbook: `D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\deterministic_support\model.xlsx`
- plan: `D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\deterministic_support\plan.json`
- run_log: `D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\deterministic_support\run_log.json`
- support_note: `D:\Repo\investment-analysis-backups\output\relx-absolute-valuation-2026-07-28\deterministic_support\support_note.md`

This deterministic export is value-based. It is not a fully linked banker formula workbook.
