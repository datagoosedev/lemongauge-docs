#!/usr/bin/env node
/**
 * Zero-dependency LemonGauge VIN decoder & comparison quickstart (Node 20+ ESM).
 */

const MCP_URL = "https://lemongauge.com/mcp";
const USER_AGENT = "lemongauge-docs-quickstart/1.0";

async function callTool(id, name, args) {
  const res = await fetch(MCP_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": USER_AGENT,
    },
    body: JSON.stringify({
      jsonrpc: "2.0",
      id,
      method: "tools/call",
      params: { name, arguments: args },
    }),
  });
  const body = await res.json().catch(() => ({}));
  return { status: res.status, headers: res.headers, body };
}

function extractPayload(rpcBody) {
  const result = rpcBody?.result || {};
  if (result.structuredContent && typeof result.structuredContent === "object") {
    return result.structuredContent;
  }
  const text = result.content?.[0]?.text;
  return text ? JSON.parse(text) : result;
}

function log402(toolName, headers, body) {
  console.log(`  -> ${toolName}: HTTP 402 Payment Required (daily free preview limit reached).`);
  const paymentRequired = headers.get("payment-required");
  if (paymentRequired) {
    try {
      const decoded = JSON.parse(Buffer.from(paymentRequired, "base64").toString("utf8"));
      const first = decoded.accepts?.[0];
      if (first) {
        console.log(
          `  -> x402 offer: network=${first.network} amount=${first.amount || first.maxAmountRequired} payTo=${first.payTo}`
        );
        return;
      }
    } catch {
      // fall through
    }
  }
  console.log(`  -> Challenge: ${JSON.stringify(body).slice(0, 240)}`);
}

async function main() {
  const sampleVin = "1FTEW1E4XKFA11111"; // Valid ISO-3779 check digit: 2019 Ford F-150 3.5L EcoBoost
  console.log(`1) Decoding VIN ${sampleVin} via \`decode_vin_reliability\`...`);
  const vinResp = await callTool(1, "decode_vin_reliability", { vin: sampleVin });
  if (vinResp.status === 402) {
    log402("decode_vin_reliability", vinResp.headers, vinResp.body);
  } else if (vinResp.status === 200) {
    const data = extractPayload(vinResp.body);
    if (vinResp.body?.result?.isError) {
      console.error("   Tool returned error:", data);
      process.exitCode = 1;
      return;
    }
    console.log(`   Matched: ${data.year} ${data.make} ${data.model} — ${data.engine} (${data.transmission})`);
    console.log(
      `   Year Risk Score: ${data.year_risk_score}/100 | Repair Reserve: ${data.repair_reserve_usd} | Canonical: ${data.canonical_url}`
    );
    const remaining = vinResp.headers.get("x-free-preview-remaining");
    if (remaining !== null) console.log(`   Free preview remaining today: ${remaining}`);
  } else {
    console.error(`Unexpected HTTP ${vinResp.status}:`, vinResp.body);
    process.exitCode = 1;
    return;
  }

  console.log("\n2) Comparing engines via \`compare_engines\` (query='F-150 3.5 vs 5.0')...");
  const cmpResp = await callTool(2, "compare_engines", { query: "F-150 3.5 vs 5.0" });
  if (cmpResp.status === 402) {
    log402("compare_engines", cmpResp.headers, cmpResp.body);
  } else if (cmpResp.status === 200) {
    const data = extractPayload(cmpResp.body);
    const matches = data.matches || [];
    console.log(`   Matches returned: ${matches.length}`);
    for (const m of matches.slice(0, 2)) {
      console.log(`   - ${m.title}`);
      console.log(`     Winner: ${m.winner_label} | ${m.canonical_url}`);
    }
  } else {
    console.error(`Unexpected HTTP ${cmpResp.status}:`, cmpResp.body);
    process.exitCode = 1;
  }
}

await main();
