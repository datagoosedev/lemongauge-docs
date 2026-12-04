#!/usr/bin/env python3
"""Zero-dependency LemonGauge Streamable-HTTP MCP quickstart (Python 3.10+ stdlib)."""

from __future__ import annotations

import base64
import json
import sys
import urllib.error
import urllib.request
from typing import Any

MCP_URL = "https://lemongauge.com/mcp"
MD_URL = "https://lemongauge.com/ford/f-150/2019/3.5-ecoboost.md"
USER_AGENT = "lemongauge-docs-quickstart/1.0"


def post_mcp(method: str, params: dict[str, Any], req_id: int) -> tuple[int, dict[str, str], dict[str, Any]]:
    payload = json.dumps({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = json.loads(resp.read().decode("utf-8"))
            return resp.status, headers, body
    except urllib.error.HTTPError as err:
        headers = {k.lower(): v for k, v in err.headers.items()}
        raw = err.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"raw": raw}
        return err.code, headers, body


def extract_tool_payload(rpc_body: dict[str, Any]) -> dict[str, Any]:
    result = rpc_body.get("result") or {}
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    content = result.get("content") or []
    if content and isinstance(content[0], dict) and content[0].get("text"):
        return json.loads(content[0]["text"])
    return result


def print_402_challenge(headers: dict[str, str], body: dict[str, Any]) -> None:
    print("  -> HTTP 402 Payment Required (daily 15-call free preview quota exhausted).")
    header_val = headers.get("payment-required")
    if header_val:
        try:
            decoded = json.loads(base64.b64decode(header_val).decode("utf-8"))
            accepts = decoded.get("accepts") or []
            if accepts:
                first = accepts[0]
                print(
                    f"  -> x402 challenge: network={first.get('network')} "
                    f"amount={first.get('amount') or first.get('maxAmountRequired')} "
                    f"payTo={first.get('payTo')}"
                )
                return
        except Exception:
            pass
    print(f"  -> Challenge payload: {json.dumps(body)[:240]}")


def main() -> int:
    print("1) Initializing MCP session...")
    status, _, init_body = post_mcp(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "lemongauge-quickstart", "version": "1.0.0"},
        },
        req_id=1,
    )
    if status != 200 or "result" not in init_body:
        print(f"Initialize failed ({status}): {init_body}", file=sys.stderr)
        return 1
    init_res = init_body["result"]
    server_info = init_res.get("serverInfo") or {}
    print(
        f"   Connected to {server_info.get('name')} v{server_info.get('version')} "
        f"(protocol {init_res.get('protocolVersion')})"
    )

    print("\n2) Calling free tool `list_supported_vehicles` (category='truck')...")
    status, _, truck_body = post_mcp(
        "tools/call",
        {"name": "list_supported_vehicles", "arguments": {"category": "truck"}},
        req_id=2,
    )
    if status != 200:
        print(f"list_supported_vehicles failed ({status}): {truck_body}", file=sys.stderr)
        return 1
    trucks = extract_tool_payload(truck_body)
    models = trucks.get("models") or []
    sample = ", ".join(f"{m['make']} {m['model']}" for m in models[:4])
    print(f"   Covered trucks: {trucks.get('total_models')} models (sample: {sample})")

    print("\n3) Calling `get_engine_report` for 2019 Ford F-150 3.5L EcoBoost...")
    status, hdrs, report_body = post_mcp(
        "tools/call",
        {
            "name": "get_engine_report",
            "arguments": {"year": 2019, "make": "Ford", "model": "F-150", "engine": "3.5 EcoBoost"},
        },
        req_id=3,
    )
    if status == 402:
        print_402_challenge(hdrs, report_body)
    elif status == 200:
        report = extract_tool_payload(report_body)
        failures = report.get("failure_modes") or []
        top_issue = failures[0].get("title") if failures else "N/A"
        print(f"   Vehicle: {report.get('year')} {report.get('make')} {report.get('model')} ({report.get('engine')})")
        print(
            f"   Risk Score: {report.get('year_risk_score')}/100 ({report.get('scale_note')}) | "
            f"NHTSA rate: {report.get('complaints_per_10k_sold')}/10k sold | "
            f"TSBs: {report.get('distinct_tsbs')}"
        )
        print(f"   Top failure mode: {top_issue}")
        print(f"   Bottom line: {report.get('bottom_line')}")
        if "x-free-preview-remaining" in hdrs:
            print(f"   Free preview remaining today: {hdrs['x-free-preview-remaining']}")
    else:
        print(f"get_engine_report unexpected error ({status}): {report_body}", file=sys.stderr)
        return 1

    print(f"\n4) Fetching clean Markdown mirror: {MD_URL}")
    md_req = urllib.request.Request(MD_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(md_req, timeout=20) as resp:
        lines = resp.read().decode("utf-8").splitlines()
    for line in lines[:10]:
        print(f"   {line}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
