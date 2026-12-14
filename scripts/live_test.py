#!/usr/bin/env python3
"""Full lifecycle live test on Studionet:
buyer escrows -> seller delivers LI.FI report -> Internet Court jury evaluates
(validators fetch LI.FI live) -> loser appeals -> final settlement.
Plus an expiry case refunded with no delivery. Test GEN only."""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import load_account, client, write, read, ROOT
from eth_account import Account

ADDR = json.loads((ROOT / "deployment.json").read_text())["contract_address"]
ESCROW = 10**16  # 0.01 test GEN
REPORT_URL = ("https://raw.githubusercontent.com/mdashikbabus159-sudo/"
              "genlayer-internet-court-lifi/main/report-eth-arb.json")
KEYFILE = Path.home() / ".local/share/genlayer-agent/mission-seller.key"

def seller(c):
    if KEYFILE.exists():
        acct = Account.from_key(KEYFILE.read_text().strip())
    else:
        acct = Account.create()
        KEYFILE.parent.mkdir(parents=True, exist_ok=True)
        KEYFILE.write_text(acct.key.hex()); os.chmod(KEYFILE, 0o600)
    bal = c.get_balance(acct.address)
    print("seller", acct.address, "balance GEN", bal / 10**18)
    if bal < 5 * 10**17:
        print("faucet tx", c.fund_account(acct.address, 10**18).hex())
        time.sleep(3)
    return acct

def main():
    buyer = load_account()
    c = client(buyer)
    sell = seller(c)
    results = {"contract": ADDR, "buyer": buyer.address, "seller": sell.address,
               "report_url": REPORT_URL}

    tx, _ = write(c, ADDR, "create_case", buyer,
                  [sell.address,
                   "Produce a routing report for moving assets from Ethereum to Arbitrum using LI.FI: confirm the connection exists, name bridges that serve it, and state how many tokens LI.FI lists on each side.",
                   "Report must be consistent with LI.FI live data: Ethereum chain 1 to Arbitrum chain 42161 connection exists, named bridges are real LI.FI tools serving Ethereum->Arbitrum, and token counts are plausible. Invented bridges or a missing connection fail. Note LI.FI API responses may be truncated in evidence; judge on the visible connection ids, token lists and bridge names, not exact counts.",
                   "ETH", "ARB", 3600], value=ESCROW)
    results["create_tx"] = tx
    listing = json.loads(read(c, ADDR, "list_cases", [0, 50]))
    cid = listing["cases"][-1]["id"]
    results["case_id"] = cid
    print("case", cid, listing["cases"][-1]["status"])

    tx, _ = write(c, ADDR, "submit_delivery", sell,
                  [cid, REPORT_URL,
                   "LI.FI lists a live Ethereum (1) -> Arbitrum (42161) connection; report JSON names the bridges serving 1->42161 from LI.FI tools and the from/to token counts from the LI.FI connections API."])
    results["deliver_tx"] = tx

    tx, _ = write(c, ADDR, "evaluate", buyer, [cid, 3600])
    results["evaluate_tx"] = tx
    case = json.loads(read(c, ADDR, "get_case", [cid]))
    print("after evaluate", case)
    results["verdict"] = case["verdict"]
    results["reason_code"] = case["reason_code"]
    results["confidence"] = case["confidence"]

    if case["verdict"] in ("DELIVERED", "NOT_DELIVERED"):
        loser = buyer if case["verdict"] == "DELIVERED" else sell
        tx, _ = write(c, ADDR, "appeal", loser,
                      [cid, "Appealing for a fresh Internet Court jury to re-check the report against LI.FI live connections and tools data before escrow settles."],
                      value=ESCROW)
        results["appeal_tx"] = tx
        case = json.loads(read(c, ADDR, "get_case", [cid]))
        print("after appeal", case)
        results["final_verdict"] = case["final_verdict"]
        results["final_status"] = case["status"]

    # expiry path: funded, never delivered, short window
    tx, _ = write(c, ADDR, "create_case", buyer,
                  [sell.address,
                   "Produce a routing report for Ethereum to Arbitrum using LI.FI data.",
                   "Report must match LI.FI live connections data for ETH to ARB.",
                   "ETH", "ARB", 30], value=ESCROW)
    results["create2_tx"] = tx
    listing = json.loads(read(c, ADDR, "list_cases", [0, 50]))
    cid2 = listing["cases"][-1]["id"]
    results["expiry_case_id"] = cid2
    print("expiry case", cid2, "waiting 40s...")
    time.sleep(40)
    tx, _ = write(c, ADDR, "expire_case", buyer, [cid2])
    results["expire_tx"] = tx
    print("after expire", read(c, ADDR, "get_case", [cid2]))
    print("stats", read(c, ADDR, "get_stats"))
    (ROOT / "live_test_results.json").write_text(json.dumps(results, indent=2))
    print("RESULTS", json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
