# Absolute Valuation Prompt

Copy the prompt below into Cursor, Claude Code, ZCode, KiloCode, or another local coding agent after opening this repository as its workspace. Change only `Company` and `Ticker`.

The two Codex plugin tags from the original prompt are replaced by these workspace references. Read the root-level entrypoint first, then the canonical router and spreadsheet rule:

```text
@ROUTER_START_HERE.md
@public-equity-investing/skills/public-equity-investing/SKILL.md
@.cursor/rules/spreadsheet-workbook.mdc
```

These are local file references for the current workspace; they are not `plugin://` links. On this machine, the absolute fallback paths are `D:\Repo\investment-analysis-backups\public-equity-investing\skills\public-equity-investing\SKILL.md` and `D:\Repo\investment-analysis-backups\.cursor\rules\spreadsheet-workbook.mdc`. The Public Equity Investing router should select the appropriate valuation module and follow its relative references. If an agent does not support `@` file references, read the exact relative or absolute paths as ordinary files instead.

```text
Read `AGENTS.md` and `ROUTER_START_HERE.md` first.

Use the local Public Equity Investing router referenced above and the skills under:
public-equity-investing/skills/

Use only Public Equity Investing for this task. Do not use Investment Banking unless I explicitly request M&A, LBO, merger, fairness committee, ECM/DCM, restructuring, board transaction, or deal-advisory work.

Company: [COMPANY NAME]
Ticker: [TICKER]

幫我對以上上市公司做一個最新 Absolute Valuation。

使用上述 local public-equity-investing router 選擇並執行最合適嘅 public-equity valuation workflow。先讀 router，再按需要讀取最窄嘅 specialist module 及其 references。估值方法應按公司所屬行業、商業模式、資本結構、會計特性、企業生命週期及資料可得性自行判斷，可包括 DCF、FCFE、DDM、NAV、SOTP、residual-income 或其他合適嘅 absolute valuation framework。不得機械套用一般 industrial-company DCF。

如主要方法係 DCF，請同時完成 Reverse DCF，分析 current price 所隱含嘅 operating 及 valuation expectations。Reverse DCF 只可用作分析市場定價，不得用作校準 Standalone Base fair value。

使用 available local spreadsheet tooling（例如 Python/openpyxl 或其他可用 Excel tooling）交付一份可修改 assumptions、具有 source trace 及 formula-driven 嘅 Excel valuation model。具體 workbook architecture、supporting schedules、checks、sensitivities 及 QA 由相關 skills 按公司及估值方法自行決定。所有 workbook calculations 必須可重算，並完成 formula、source、period、accounting、EV/equity bridge、share count、net debt 及 output checks。

Valuation standard

Standalone Base 必須代表現有證據下單一最可能、evidence-weighted 嘅 fundamental outcome。

Standalone Base 唔係：
- Bull case
- Bear case
- Margin-of-safety valuation
- 為 current price 提供合理化嘅 valuation
- 多套估值結果嘅平均或 blend

不得以 current price 作為 target fair value，亦不得因某個結果較接近 current price 而選擇該結果。

防止 assumption stacking

Base 不得堆疊多項互相獨立嘅 optimistic assumptions，亦不得堆疊多項互相獨立嘅 pessimistic assumptions。

任何額外 risk premium、haircut 或 conservative overlay，必須對應一項具體、尚未反映於 earnings、cash flow、balance sheet、capital structure 或 scenario assumptions 嘅風險；否則應放入 Bear、Thesis-fail 或 sensitivity，而唔應加入 Base。

任何 valuation uplift 必須有具體、尚未反映於 operating assumptions 嘅支持因素。不得透過較高 growth、較高 margin、較低 reinvestment、較佳 terminal economics 及較低 discount rate，重複反映同一項正面 thesis。

不得用 WACC、cost of equity、exit multiple 或 terminal assumptions，重複懲罰或獎勵已經反映於 forecast cash flows 或 earnings 嘅相同風險或機會。較進取及較保守但合理嘅觀點，應分別反映於 Bull、Bear、Thesis-success、Thesis-fail 或 sensitivities。

Independent challenge

對 material valuation drivers 完成獨立 challenge。Challenge 應重點識別：
- Unsupported optimism
- Unsupported conservatism
- Assumption stacking
- Double counting
- Source、period 或 accounting inconsistencies
- 不適合該公司或行業嘅 valuation methodology
- 過度依賴 terminal value 或 exit assumptions
- 未反映或重複反映嘅 material risks
- Dilution、capital structure 或 non-controlling interests 處理問題

Challenge 不得純粹因為某個數值較保守或較進取而建議取代 Base。最終 Base assumptions 必須按 most-likely、evidence-weighted 原則選擇。如真正獨立分析 pass 不可用，可使用隔離嘅 sequential challenge 及 calculation check，但不得將普通 self-review 描述為真正 independent subagent work。

Scenarios

提供 Bear、Standalone Base 及 Bull cases。三個 cases 必須係經濟上連貫嘅不同 outcomes，唔可以機械地將所有 inputs 向同一方向調整。Thesis-fail 及 Thesis-success 只在其經濟結果同普通 Bear 或 Bull materially distinct 時提供。

Scenario design 必須顯示：
- 每個 case 最重要嘅 operating thesis
- 關鍵 driver 變化
- 對 fair value 影響最大嘅 assumptions
- Downside 首先會喺邊個 driver 出現
- 乜嘢證據會令估值或投資觀點改變

Margin of safety

提供一個 Indicative margin-of-safety entry price。Margin of safety 百分比由相關 skills 根據該公司及估值嘅剩餘不確定性自行判斷，不設固定百分比。考慮 business quality、competitive durability、earnings / cash-flow visibility、cyclicality、operating leverage、balance-sheet、liquidity、refinancing risk、forecast duration、terminal-value dependency、valuation sensitivity、source / accounting uncertainty、downside asymmetry 及 Thesis-fail severity。

計算方法：
Indicative margin-of-safety entry price = Standalone Base fair value × (1 − selected margin of safety)

不得以 Bear fair value 直接代替 margin-of-safety entry price，亦不得倒推 margin of safety 令 entry price 接近 current price。已經反映於 operating assumptions、balance sheet、capital structure、discount rate 或 scenario analysis 嘅風險，不得再透過 margin of safety 重複扣減。

Sources and evidence

優先使用 regulatory / exchange filing、audited report、interim filing、company IR / formal guidance、regulator / trade body 及 reputable market sources。不得只靠 search snippets 下結論。所有 material figures、dates、valuation assumptions 及 consequential claims 必須有 source trace。清楚標示 reported、company guidance、consensus、user-provided、analyst estimate、derived、placeholder 及其他 source types。未讀到正文嘅資料標示為 Source found but content not verified。

Search / extraction routing（只適用做財務分析，例如 valuation）

如需要外部 search 或 extraction：
1. 美國公司 10-K、10-Q、8-K、proxy 及其他 filing：優先用 SEC Edgar MCP。
2. 普通探索式查詢：先用 SearXNG MCP，以 1–3 個短 query 找候選來源。
3. 重要、最新或 valuation-critical：先用 SearXNG 找官方候選 URL，再用 Firecrawl MCP 讀正文。
4. SearXNG 連續兩次無結果、timeout 或結果差：改用較短英文、official-site query 或另一 variant；仍失敗先用 Firecrawl search。
5. 兩者仍失敗先用內建 web search / browser，並說明不足。
6. 不可只靠 search snippet 下結論。正文未讀到就標示 `Source found but content not verified`。
7. 優先順序：regulatory / exchange filing → audited report → interim filing → company IR / formal guidance → regulator / trade body → reputable market source → transcript / media / aggregator。
8. 非美股先用 company IR 或 exchange official source。
9. 同一 query / URL 使用 cache；只抽必要頁面。

如果目前使用嘅 agent 沒有 SEC Edgar MCP、SearXNG MCP 或 Firecrawl MCP，必須使用可用嘅最強替代方案、保留 source provenance 並披露限制；不可假裝使用不存在嘅 MCP。

Deliverables

交付：
1. 一份 reconciled Excel valuation model，workbook 內文全廣東話，technical terms 保留英文。
2. 一份廣東話 chat 摘要，technical terms 保留英文。

Chat 摘要必須包括以下表格：

| Field | Output | Assumption / Thesis |
|---|---|---|
| Current price, timestamp and source |  |  |
| Bear fair value per share |  | Bear assumptions |
| Standalone Base fair value per share |  | Base assumptions |
| Bull fair value per share |  | Bull assumptions |
| Thesis-fail reference, if materially distinct |  | Thesis-fail assumptions |
| Thesis-success reference, if materially distinct |  | Thesis-success assumptions |
| Indicative margin-of-safety entry price |  | Selected margin of safety %及主要原因 |
| Confidence | High / Medium / Low及0–100分 | Confidence drivers |
| What current price implies |  | Market-implied thesis |

Chat 摘要另外必須簡要說明：
- 點解選擇該 valuation methodology
- Base 同 Bear / Bull 最重要嘅差異
- Fair value 對邊幾個 inputs 最敏感
- Current price 隱含嘅 operating 或 valuation hurdle
- Margin of safety 有冇同其他 haircuts 或 risk premia 重複計算
- 最重要嘅 source limitations 及 unresolved caveats

最終只交付一份 reconciled master workbook；其他 files 只作 audit / support，除非我另外要求。
```
