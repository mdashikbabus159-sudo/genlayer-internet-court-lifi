#!/usr/bin/env python3
"""RouteCourt CLI — reproducible interface for agents (Internet Court x LI.FI).

Usage (venv python):
  route_court_cli.py stats
  route_court_cli.py case <id>
  route_court_cli.py report            # seller: build LI.FI ETH->ARB report
  route_court_cli.py create <seller> <from> <to> <escrow_gen> <mandate> <criteria>
  route_court_cli.py deliver <id> <report_url> <summary>   (seller key file)
  route_court_cli.py evaluate <id>
  route_court_cli.py appeal <id> <note>
  route_court_cli.py finalize <id> | expire <id>

Buyer actions use the dedicated agent wallet keystore; seller actions use
~/.local/share/genlayer-agent/mission-seller.key if present. Test GEN only.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import load_account, client, write, read, ROOT
from eth_account import Account

def addr():
    return json.loads((ROOT / "deployment.json").read_text())["contract_address"]

def seller_account():
    kf = Path.home() / ".local/share/genlayer-agent/mission-seller.key"
    return Account.from_key(kf.read_text().strip()) if kf.exists() else load_account()

def main(argv):
    if not argv:
        print(__doc__); return 2
    cmd, args = argv[0], argv[1:]
    buyer = load_account(); c = client(buyer); a = addr()
    if cmd == "stats":
        print(read(c, a, "get_stats"))
    elif cmd == "case":
        print(read(c, a, "get_case", [int(args[0])]))
    elif cmd == "report":
        import make_report; make_report.main()
    elif cmd == "create":
        seller, fc, tc, gen, mandate, criteria = args
        write(c, a, "create_case", buyer, [seller, mandate, criteria, fc, tc, 3600],
              value=int(float(gen) * 10**18))
    elif cmd == "deliver":
        write(c, a, "submit_delivery", seller_account(), [int(args[0]), args[1], args[2]])
    elif cmd == "evaluate":
        write(c, a, "evaluate", buyer, [int(args[0]), 3600])
        print(read(c, a, "get_case", [int(args[0])]))
    elif cmd == "appeal":
        case = json.loads(read(c, a, "get_case", [int(args[0])]))
        loser = buyer if case["verdict"] == "DELIVERED" else seller_account()
        write(c, a, "appeal", loser, [int(args[0]), args[1]],
              value=int(case["escrow_wei"]))
        print(read(c, a, "get_case", [int(args[0])]))
    elif cmd == "finalize":
        write(c, a, "finalize", buyer, [int(args[0])])
    elif cmd == "expire":
        write(c, a, "expire_case", buyer, [int(args[0])])
    else:
        print(__doc__); return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
