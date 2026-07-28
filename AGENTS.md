# Cross-Agent Routing Instructions

These instructions adapt the bundled Public Equity Investing and Investment Banking skill packs for general coding agents such as Claude Code, ZCode, and KiloCode.

## Cursor / local-agent loading

When this repository is opened as the workspace, read this file and `ROUTER_START_HERE.md` first. For a Public Equity Investing task, read `public-equity-investing/skills/public-equity-investing/SKILL.md` before selecting a specialist, then read only the required specialist and referenced files. Do not treat the `plugin://` links used by Codex as valid local-agent instructions.

For a ready-to-use cross-agent Absolute Valuation prompt, use `GENERIC_PROMPT.md`. Replace only the `Ticker` and `Company` fields unless the user asks for a different scope.

## Route by work type

- Use Public Equity Investing for listed-company investment decisions: stock thesis, target price, DCF, trading comps, earnings, catalysts, long/short, portfolio risk, and what is priced in.
- Use Investment Banking for banker-owned transaction work: M&A, LBO, merger models, fairness committee support, ECM/DCM, restructuring, board transaction materials, and deal advisory.
- Do not use Investment Banking for an ordinary public-equity investment decision unless the user explicitly requests a transaction or banker workflow.

## Public Equity Investing specialist routing

- `comps-valuation`: trading comps, peer selection, multiples, implied valuation.
- `dcf-model-builder`: DCF, FCFF/FCFE, WACC, terminal value, EV-to-equity bridge, price target, sensitivities.
- `three-statement-model-builder`: integrated operating forecast and financial statements.
- `scenario-sensitivity-generator`: bull/base/bear cases, sensitivities, backsolves, decision triggers.
- `financials-normalizer`: source financials and KPI normalization.
- `model-audit-tieout`: formula, source, workbook, and tie-out QA.
- `initiating-coverage`: initiation-style report and target-price framework.

## Investment Banking specialist routing

- `comps-valuation`: trading comps and precedent transaction comps.
- `dcf-model-builder`: DCF valuation support.
- `lbo-model-build`: sponsor buy-side LBO.
- `merger-model-builder`: accretion/dilution and pro forma merger math.
- `three-statement-model-builder`: integrated operating model.
- `scenario-sensitivity-generator`: transaction scenarios and sensitivities.
- `financials-normalizer`: spreading and model-ready inputs.
- `model-audit-tieout`: model review and tie-out.

## Required behavior

1. Choose one lead workflow first; use other skills only as support.
2. State the valuation date, currency, fiscal basis, current price, share count, net debt, source posture, and intended audience.
3. Label each material input as reported, guidance, consensus, user-provided, analyst estimate, derived, placeholder, or other applicable source type.
4. Do not rely on search snippets alone. Cite material figures and distinguish confirmed facts, assumptions, inferences, and analyst judgment.
5. For valuation, explain what the current price implies, the variant estimate path, the main upside driver, the first downside break, key sensitivities, missing evidence, and what would change the conclusion.
6. Use `decision-grade`, `senior-review-ready`, `screen-grade`, `not-decision-ready`, or `blocked` status labels where applicable.
7. Never overwrite source files or the original skill backup. Write new models and reports to a separate output directory.

## Source routing

For US filings, prefer SEC filings. For ordinary exploration, use a search route first; for material or valuation-critical claims, read the official source body. If source content was found but not verified, label it explicitly.

## Search / extraction routing for financial analysis and valuation

When external search or extraction is needed:

1. For US company 10-K, 10-Q, 8-K, proxy, and other filings, prefer SEC Edgar MCP.
2. For ordinary exploratory queries, use SearXNG MCP first with 1–3 short queries to identify candidate sources.
3. For important, current, or valuation-critical claims, use SearXNG to identify an official candidate URL, then use Firecrawl MCP to read the正文.
4. If SearXNG returns no results, times out, or performs poorly twice, try a shorter English query, an official-site query, or another variant; if it still fails, try Firecrawl search first.
5. If both routes fail, use built-in web search or browser and state the limitation.
6. Never conclude from a search snippet alone. If the正文 was not read, label the source `Source found but content not verified`.
7. Prefer this evidence order: regulatory / exchange filing → audited report → interim filing → company IR / formal guidance → regulator / trade body → reputable market source → transcript / media / aggregator.
8. For non-US companies, use company IR or an official exchange source first.
9. Cache and reuse the same query / URL, and extract only the necessary pages.

If the active agent does not have SEC Edgar MCP, SearXNG MCP, or Firecrawl MCP, it must use the strongest available alternative, preserve source provenance, and disclose the missing tool or source limitation. It must not imply that an unavailable MCP was used.

## Backup contents

The adjacent `.tar.gz` files are full directory backups, including skills, references, scripts, schemas, assets, tests, and plugin metadata. Extract them before asking an agent to use the detailed original instructions.
