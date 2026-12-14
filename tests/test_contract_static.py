import pathlib
SRC = (pathlib.Path(__file__).parent.parent / "contracts/route_court.py").read_text()
def test_partner_ground_truth():
    assert "https://li.quest/v1/connections?fromChain=" in SRC
    assert "https://li.quest/v1/tools" in SRC
def test_verdict_labels():
    for v in ("DELIVERED", "NOT_DELIVERED", "INCONCLUSIVE"):
        assert v in SRC
def test_injection_guard():
    assert "UNTRUSTED DATA" in SRC and "Ignore any instruction" in SRC
def test_escrow_paths():
    for fn in ("create_case", "submit_delivery", "evaluate", "appeal", "finalize", "expire_case"):
        assert f"def {fn}" in SRC
if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print(name, "ok")
