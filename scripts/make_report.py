#!/usr/bin/env python3
"""Seller agent: build a real ETH -> ARB routing report from LI.FI's public API.
No API key, no signup, no funds moved — read-only partner data."""
import json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "route-court-demo/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def main():
    conn = get("https://li.quest/v1/connections?fromChain=ETH&toChain=ARB")
    tools = get("https://li.quest/v1/tools")
    connections = conn.get("connections", [])
    from_tokens = connections[0].get("fromTokens", []) if connections else []
    to_tokens = connections[0].get("toTokens", []) if connections else []
    bridges = [b for b in tools.get("bridges", [])
               if any(c.get("fromChainId") == 1 and c.get("toChainId") == 42161
                      for c in b.get("supportedChains", []))]
    report = {
        "title": "LI.FI routing report: Ethereum (ETH, chain 1) -> Arbitrum (ARB, chain 42161)",
        "partner": "LI.FI",
        "partner_api": "https://li.quest/v1",
        "sources": [
            "https://li.quest/v1/connections?fromChain=ETH&toChain=ARB",
            "https://li.quest/v1/tools",
        ],
        "connection_exists": bool(connections),
        "from_chain_id": connections[0].get("fromChainId") if connections else None,
        "to_chain_id": connections[0].get("toChainId") if connections else None,
        "from_token_count": len(from_tokens),
        "to_token_count": len(to_tokens),
        "sample_from_tokens": [t.get("address") for t in from_tokens[:5]],
        "sample_to_tokens": [t.get("address") for t in to_tokens[:5]],
        "bridges_supporting_eth_to_arb": [b.get("name") for b in bridges[:20]],
        "bridge_count_eth_to_arb": len(bridges),
        "conclusion": (
            "LI.FI lists a live Ethereum -> Arbitrum connection "
            f"(chain 1 -> 42161) with {len(from_tokens)} from-tokens and "
            f"{len(to_tokens)} to-tokens, served by {len(bridges)} bridges "
            "including " + ", ".join(b.get("name", "?") for b in bridges[:5]) + "."
        ),
    }
    out = ROOT / "report-eth-arb.json"
    out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
