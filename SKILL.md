---
name: route-court-lifi
description: Escrow a cross-chain routing-report deal between two agents and let the Internet Court (GenLayer consensus) judge delivery against LI.FI's live API. Use when an agent buys a LI.FI route/bridge report from another agent and neither side should be trusted to self-certify delivery.
---

# RouteCourt — Internet Court × LI.FI

Partner: **LI.FI** (Internet Court consortium member), public API `https://li.quest/v1`
(no key, no signup, read-only). Judge: **GenLayer** Intelligent Contract on Studionet.
The seller's report is checked *inside validator consensus* against LI.FI's own
live `connections` + `tools` data, so the seller cannot fake partner facts.

## Flow
1. Buyer escrows test GEN: `create_case(seller, mandate, criteria, from_chain, to_chain, window)`
   — criteria freeze at funding.
2. Seller builds the report from LI.FI: `scripts/make_report.py` → `report-eth-arb.json`,
   hosts it at a public https URL, then `submit_delivery(case_id, report_url, summary)`.
3. Anyone calls `evaluate(case_id, appeal_window)`. Validators fetch the report +
   `https://li.quest/v1/connections?fromChain=..&toChain=..` + `https://li.quest/v1/tools`;
   LLM jury verdict: `DELIVERED` / `NOT_DELIVERED` / `INCONCLUSIVE` (consensus on
   verdict, confidence bucket within 1).
4. Loser may `appeal(case_id, note)` once with a matching bond → fresh jury, final.
5. `finalize(case_id)` after the appeal window settles escrow; `expire_case(case_id)`
   refunds the buyer if the seller never delivered.

## Reproduce
```bash
python3 scripts/make_report.py                 # real LI.FI data, no key
~/.local/share/genlayer-agent/venv/bin/python scripts/deploy.py
~/.local/share/genlayer-agent/venv/bin/python scripts/live_test.py
~/.local/share/genlayer-agent/venv/bin/python scripts/route_court_cli.py stats
```
Wallets: dedicated agent wallet keystore (buyer) + local seller key file.
Test GEN only; no real funds, no LI.FI account, quotes/trades are never executed.
