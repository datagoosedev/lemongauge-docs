# LemonGauge — Used Vehicle Reliability, VIN Decoder & TSB MCP

[![LemonGauge MCP connector](https://glama.ai/mcp/connectors/com.lemongauge/used-car-reliability/badges/score.svg)](https://glama.ai/mcp/connectors/com.lemongauge/used-car-reliability)

Hosted Streamable-HTTP Model Context Protocol (`MCP`) server and `x402` v2 API providing used-vehicle engine and transmission reliability intelligence across **16 makes, 42 high-volume US models (2015–2024), 104 distinct powertrain cohorts, and 715 model-year reports**. Scores ground **154,578 sales-adjusted NHTSA ODI owner filings**, **35,637 deduplicated factory Technical Service Bulletins (TSBs)**, independent shop repair estimates, OEM part/fluid SKUs, and ISO-3779 + NHTSA vPIC 17-digit VIN screening.

## Endpoints & Discovery

- **Website & Buyer Intelligence:** https://lemongauge.com
- **Full A–Z Catalog Directory:** https://lemongauge.com/directory/
- **Streamable HTTP MCP Endpoint:** `https://lemongauge.com/mcp`
- **REST Batch VIN / Listing Screener (`x402` v2):** `POST https://lemongauge.com/api/v1/batch-screen`
- **Official MCP Registry ID:** `com.lemongauge/used-car-reliability` ([server.json](./server.json))
- **MCP Server Card:** https://lemongauge.com/.well-known/mcp.json
- **x402 Service Manifest (v2, Base USDC):** https://lemongauge.com/.well-known/x402.json
- **LLM Documentation Index:** https://lemongauge.com/llms.txt
- **Full Catalog Reference (Markdown):** https://lemongauge.com/llms-full.txt
- **Markdown Page Mirrors:** Append `.md` (or send `Accept: text/markdown`) to any vehicle, model, comparison, or defect URL — e.g. `https://lemongauge.com/ford/f-150/2019/3.5-ecoboost.md`
- **Privacy Policy & Terms:** [Privacy Policy](https://lemongauge.com/privacy/) | [Terms of Service](https://lemongauge.com/terms/)
- **Support:** `support@lemongauge.com`

## Quick Start (Zero-Config Free Preview)

Unauthenticated callers can discover all 42 supported models via `list_supported_vehicles` for free (`$0.00`) and run **15 free lookup calls/day per IP** across `get_engine_report`, `decode_vin_reliability`, `compare_engines`, and `search_defects_and_tsbs`. Overflow lookups (`$0.01` USDC) and 25-VIN batch screening (`$0.05` USDC) settle autonomously over `x402` v2 (Base Mainnet USDC).

### Claude Code

```bash
claude mcp add --transport http lemongauge https://lemongauge.com/mcp
```

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "lemongauge": {
      "url": "https://lemongauge.com/mcp"
    }
  }
}
```

### Cursor (`.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "lemongauge": {
      "url": "https://lemongauge.com/mcp"
    }
  }
}
```

### VS Code (`.vscode/mcp.json`)

```json
{
  "servers": {
    "lemongauge": {
      "type": "http",
      "url": "https://lemongauge.com/mcp"
    }
  }
}
```

## Direct `curl` & Markdown Mirror Examples

### Query Engine Report via JSON-RPC

```bash
curl -sS -X POST https://lemongauge.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "get_engine_report",
      "arguments": {
        "year": 2019,
        "make": "Ford",
        "model": "F-150",
        "engine": "3.5 EcoBoost"
      }
    }
  }'
```

### Decode a 17-Character VIN via JSON-RPC

```bash
curl -sS -X POST https://lemongauge.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "decode_vin_reliability",
      "arguments": {
        "vin": "1FTEW1E4XKFA11111"
      }
    }
  }'
```

### Fetch Clean Markdown Page Mirror

```bash
curl -sL https://lemongauge.com/ford/f-150/2019/3.5-ecoboost.md
```

## Runnable Zero-Dependency Examples (`examples/`)

Run directly with standard Python 3.10+ or Node.js 20+ (no external packages required):

```bash
# Python stdlib: MCP initialize, truck catalog discovery, engine report, and .md mirror
python3 examples/quickstart_mcp_rpc.py

# Node 20+ ESM: 17-char VIN vPIC decode + engine comparison lookup
node examples/decode_vin_and_compare.mjs
```

## MCP Tool Reference & `x402` v2 Pricing

When the 15 calls/day per-IP free preview quota is exceeded (or when calling `batch_screen_listings`), `POST /mcp` returns HTTP `402` with a standard `PAYMENT-REQUIRED` header settling in **USDC on Base Mainnet (`eip155:8453`, asset `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`)**.

| Tool | Pricing | Purpose |
|---|---|---|
| `list_supported_vehicles` | Free (`$0.00`) | List all 42 covered 2015–2024 models, categories, best/worst years, and URLs |
| `get_engine_report` | 15/day free preview, then `$0.01` USDC | Year-aware risk score (`0-100`), NHTSA complaint rate per 10k sold, TSBs, shop estimates, and lot checklist |
| `decode_vin_reliability` | 15/day free preview, then `$0.01` USDC | Validate ISO-3779 check digit, decode via NHTSA vPIC, and map the exact powertrain report |
| `compare_engines` | 15/day free preview, then `$0.01` USDC | Search and fetch side-by-side powertrain and rival vehicle comparisons (57 matchups) |
| `search_defects_and_tsbs` | 15/day free preview, then `$0.01` USDC | Search 20 factory defect hubs and 35,637 OEM Technical Service Bulletins across 104 engines |
| `batch_screen_listings` | `$0.05` USDC (`50000` atomic units) | Screen up to 25 candidate VINs or year/make/model specs ranked safest-to-riskiest with repair reserves |
| `submit_feedback_or_vehicle_request` | Free (`$0.00`) | Report shop factual corrections, bugs, or missing vehicle coverage requests |

## Data Pipeline, Open Benchmark & Transcript Grounding

The underlying statistical normalization methodology comparing raw NHTSA ODI complaint counts against fleet-size sales denominators is published as an open empirical benchmark at [lemongauge/used-car-reliability-dataset](https://github.com/lemongauge/used-car-reliability-dataset) (Zenodo DOI `10.5281/zenodo.24826475`).

Powertrain risk scores combine sales-adjusted NHTSA ODI filings, NHTSA vPIC VIN mappings, deduplicated factory TSBs, and timestamped mechanic teardown citations extracted with the [Supadata Transcript API](https://supadata.ai/?ref=lemongauge) *(partner link)*.

## License

Documentation and runnable examples in this repository are licensed under the [MIT License](./LICENSE).
