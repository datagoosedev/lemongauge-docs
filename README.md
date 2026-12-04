# LemonGauge — Used Vehicle Reliability, VIN Decoder & TSB MCP

Empirical used-car reliability database and Streamable-HTTP MCP / x402 API at [lemongauge.com](https://lemongauge.com).

## Endpoints
- **Streamable HTTP MCP:** `https://lemongauge.com/mcp`
- **MCP Server Card:** `https://lemongauge.com/.well-known/mcp.json`
- **x402 Service Manifest (v2, Base USDC):** `https://lemongauge.com/.well-known/x402.json`
- **LLM Documentation Index:** `https://lemongauge.com/llms.txt`
- **Full Catalog Reference (Markdown):** `https://lemongauge.com/llms-full.txt`
- **Markdown Page Mirrors:** Append `.md` to any vehicle, model, comparison, or defect URL (e.g. `https://lemongauge.com/ford/f-150/2019/3.5-ecoboost.md`)

## Data Pipeline & Transcript Grounding
Powertrain risk scores combine sales-adjusted NHTSA ODI filings, NHTSA vPIC VIN mappings, deduplicated factory TSBs, and timestamped mechanic teardown citations extracted with the [Supadata Transcript API](https://supadata.ai/?ref=lemongauge) *(partner link)*.

## Tools
| Tool | Pricing | Purpose |
|---|---|---|
| `list_supported_vehicles` | Free (`$0.00`) | List all 42 covered 2015-2024 models and best/worst model years |
| `get_engine_report` | 15/day free preview, then `$0.01` USDC | Full year-aware engine score, NHTSA complaint rate, TSBs, and shop estimates |
| `decode_vin_reliability` | 15/day free preview, then `$0.01` USDC | Decode 17-char VIN via NHTSA vPIC and map exact powertrain report |
| `compare_engines` | 15/day free preview, then `$0.01` USDC | Side-by-side engine and rival vehicle reliability comparisons |
| `search_defects_and_tsbs` | 15/day free preview, then `$0.01` USDC | Search factory defect guides and OEM TSBs across 104 engines |
| `batch_screen_listings` | `$0.05` USDC | Screen up to 25 VINs or vehicle specs ranked safest-to-riskiest |
| `submit_feedback_or_vehicle_request` | Free (`$0.00`) | Report factual corrections, bugs, or vehicle coverage requests |
