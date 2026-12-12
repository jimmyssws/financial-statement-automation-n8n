# Financial Statement Automation (n8n + LLM)

Automated end-to-end financial reporting pipelines built with **n8n**, **LLM structured extraction**, and **deterministic SVG/HTML financial card generation**. Designed to turn 50–100 page quarterly company filings (including Turkish **BIST 30 banks & industrials under TMS 29 inflation accounting** and **US Mega-Cap Tech**) into standardized **QoQ & YoY comparison tables** and daily macro intelligence briefings.

---

## Architecture

```mermaid
flowchart LR
    A["Form / Schedule Trigger"] --> B["PDF Split & Text Extraction"]
    B --> C["Sector Schema Prompt Builder\n(Bank vs. Industrial / TMS 29)"]
    C --> D["LLM Extraction Agent\n(Strict JSON Schema)"]
    D --> E["Deterministic QoQ / YoY Math\n& 6-Column Card Renderer"]
    E --> F["SVG / HTML Cards\n& Automated Email Delivery"]
```

### Why Deterministic Rendering + Prompt Schemas?
- **Zero math hallucination:** LLMs extract raw reported figures from filings; quarter-over-quarter (`QoQ %`) and year-over-year (`YoY %`) changes are calculated deterministically in code.
- **Banking vs. Industrial Schema Awareness:** Automatically distinguishes Turkish banking line items (*Interest Income, Net Interest Income, Net Fee & Commission Income*) from industrial P&L items (*Revenue, Gross Profit, EBITDA*) and respects **TMS 29 inflation accounting** notes.
- **Sanitized Workflows Included:** All credentials, internal IDs, and recipient addresses in `workflows/` are replaced with safe placeholders so you can import them directly into n8n and bind your own keys.

---

## Sample Generated Outputs

### Turkish Banking Coverage (BIST 30)
![Akbank Q2 Financial Comparison](samples/previews/akbank.png)
![Is Bankasi Q2 Financial Comparison](samples/previews/is_bankasi.png)

### Global Tech Coverage (US Earnings)
![Apple Q3 Financial Comparison](samples/previews/apple_aapl.png)
![NVIDIA Financial Comparison](samples/previews/nvidia_nvda.png)

> Full vector `.svg` outputs for **16 public companies** (Akbank, Is Bankasi, Garanti BBVA, Yapi Kredi, Vakifbank, Aselsan, Koc Holding, Ford Otosan, Tupras, THY, Apple, NVIDIA, Microsoft, Alphabet, Amazon, Meta) are available in [`samples/svg/`](samples/svg/).

---

## Workflow Catalog (`workflows/`)

| File | Purpose | Key Nodes |
|---|---|---|
| [`01_quarterly_financial_table_llm.json`](workflows/01_quarterly_financial_table_llm.json) | Single-run 50–100p quarterly PDF filing to QoQ/YoY financial table + email | `formTrigger`, `extractFromFile`, `agent`, `code`, `emailSend` |
| [`02_bank_and_industrial_inflation_accounting.json`](workflows/02_bank_and_industrial_inflation_accounting.json) | Dual-schema extractor supporting Turkish banks & TMS 29 industrials | `formTrigger`, `agent`, `lmChatGoogleGemini`, `code`, `emailSend` |
| [`03_bist_and_bigtech_6col_card_engine.json`](workflows/03_bist_and_bigtech_6col_card_engine.json) | Unified 6-column comparison card generator for BIST & US tech filings | `manualTrigger`, `chainLlm`, `code` |
| [`04_daily_macro_market_intelligence_brief.json`](workflows/04_daily_macro_market_intelligence_brief.json) | Scheduled 09:30 macro RSS aggregator + LLM brief + Word/email dispatch | `scheduleTrigger`, `rssFeedRead`, `merge`, `agent`, `emailSend` |

---

## Python CLI Renderer & Tests

A standalone, zero-dependency Python 3 implementation of the 6-column financial comparison card engine is included under `scripts/`:

```bash
# Render a sample bank card from JSON
python3 scripts/render_financial_card.py samples/json/sample_bank_qoq.json -o output/sample_bank.svg

# Run unit tests
python3 -m unittest discover -s tests -v
```

---

## Repository Structure

```text
├── workflows/           # Sanitized import-ready n8n workflow JSONs
├── scripts/             # Standalone Python 6-column card renderer CLI
├── samples/
│   ├── json/            # Sample structured bank financial payload
│   ├── svg/             # 16 generated SVG tables (BIST 30 & US Big Tech)
│   └── previews/        # High-DPI PNG previews rendered from SVGs
├── tests/               # Unit tests for percentage math and SVG generation
└── LICENSE              # MIT
```
