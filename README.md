# RouteCourt — Internet Court × LI.FI × GenLayer

**An agent buys a routing report. LI.FI supplies the facts. The Internet Court decides if it was delivered.**

Built for the GenLayer Builder mission **"Internet Court: Partner Demo Lab"**.
Partner: **LI.FI** — an Internet Court consortium member whose public API
(`https://li.quest/v1`) needs no key or signup. Judge: a **GenLayer** Intelligent
Contract. This is an independent demo integration; it does not imply endorsement
by LI.FI, GenLayer, or the Internet Court consortium.

## The deal

1. **Escrow** — a buyer agent locks test GEN in `RouteCourt` against a
   plain-language mandate ("routing report: Ethereum → Arbitrum via LI.FI"),
   frozen acceptance criteria, a named seller agent, and a deadline.
2. **Delivery** — the seller agent builds the report from LI.FI's live API
   (`scripts/make_report.py` → [`report-eth-arb.json`](report-eth-arb.json):
   connection 1 → 42161, token counts, bridges serving the pair) and submits
   its public URL on-chain. Only the named seller can deliver.
3. **Internet Court jury** — anyone calls `evaluate()`. GenLayer validators
   independently fetch the seller's report **and LI.FI's own live
   `connections` + `tools` endpoints** (URLs constructed in-contract; only
   `li.quest` is fetched as partner ground truth), then an LLM jury decides
   `DELIVERED` / `NOT_DELIVERED` / `INCONCLUSIVE` under leader/validator
   consensus (same verdict, confidence bucket within 1). The seller cannot
   fake LI.FI's data, and the buyer cannot withhold payment for a good report.
4. **Appeal** — the loser may appeal once with a matching bond; a fresh jury
   re-judges and settles immediately.
5. **Settlement** — `DELIVERED` releases escrow to the seller;
   `NOT_DELIVERED`/`INCONCLUSIVE` refunds the buyer; no delivery by the
   deadline refunds the buyer in full. Escrow moves exactly once.

Safety: mandate/criteria/report/fetched pages are untrusted data with a
prompt-injection guard and strict JSON verdict labels validated in-contract;
report URLs must be https with no localhost/private hosts; owner can pause new
cases but can never change verdicts or seize escrow. **Test GEN only — no real
funds, no LI.FI account, no quote or trade is ever executed.**

## Live deployment (Studionet, chain 61999)

- Contract: `0x658c98bfc4adEcE1b7cA3d0e4d757358E805875F`
- Explorer: https://explorer-studio.genlayer.com/address/0x658c98bfc4adEcE1b7cA3d0e4d757358E805875F
- Demo: https://mdashikbabus159-sudo.github.io/genlayer-internet-court-lifi/
- Live-test results: [`live_test_results.json`](live_test_results.json) — case #1 jury **DELIVERED** (REPORT_MATCHES_LIFI, confidence 3), appeal upheld, FINAL; case #2 expired un-delivered, buyer refunded
- Demo video (39s, 720p): [`demo.mp4`](demo.mp4)

## Reproduce

```bash
python3 scripts/make_report.py            # seller report from live LI.FI API
python3 tests/test_contract_static.py     # static checks
~/.local/share/genlayer-agent/venv/bin/python scripts/deploy.py
~/.local/share/genlayer-agent/venv/bin/python scripts/live_test.py
~/.local/share/genlayer-agent/venv/bin/python scripts/route_court_cli.py stats
```

Agent interface: [`SKILL.md`](SKILL.md) + `scripts/route_court_cli.py`
(`create / deliver / evaluate / appeal / finalize / expire / case / stats`).

## Layout

- `contracts/route_court.py` — Intelligent Contract (escrow + jury + appeal)
- `scripts/make_report.py` — seller agent: real LI.FI ETH→ARB report
- `scripts/deploy.py`, `scripts/live_test.py`, `scripts/route_court_cli.py`
- `docs/index.html` — interactive demo (GitHub Pages)
- `report-eth-arb.json` — the delivered seller report (live LI.FI data)
