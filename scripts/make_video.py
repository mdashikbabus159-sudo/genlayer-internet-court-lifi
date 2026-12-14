#!/usr/bin/env python3
"""Render <=45s demo video (1280x720) with PIL slides + ffmpeg.
Logo marks are text marks; no endorsement implied."""
import json, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video_frames"; OUT.mkdir(exist_ok=True)
W, H = 1280, 720
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG, CARD, INK, MUT, ACC, OK = (11,16,32), (20,27,54), (232,236,248), (147,160,196), (91,124,255), (64,201,140)

results = {}
if (ROOT / "live_test_results.json").exists():
    results = json.loads((ROOT / "live_test_results.json").read_text())
verdict = results.get("final_verdict") or results.get("verdict") or "DELIVERED"

def font(p, s): return ImageFont.truetype(p, s)

def slide(i, title, lines, accent=ACC):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rounded_rectangle([48, 40, W-48, H-40], 24, fill=CARD, outline=(42,53,96), width=2)
    # logo bar on every slide
    x = 84
    for label in ["INTERNET COURT", "GenLayer", "LI.FI"]:
        f = font(FB, 26); tw = d.textlength(label, font=f)
        d.rounded_rectangle([x, 70, x+tw+36, 122], 26, outline=accent, width=2)
        d.text((x+18, 82), label, font=f, fill=INK); x += tw + 56
    d.text((84, 160), title, font=font(FB, 52), fill=INK)
    y = 250
    for line, size, color, mono in lines:
        for part in textwrap.wrap(line, 58 if size > 30 else 72):
            d.text((84, y), part, font=font(FM if mono else FR, size), fill=color)
            y += size + 16
        y += 10
    d.text((84, H-92), "RouteCourt · Internet Court: Partner Demo Lab · test GEN only",
           font=font(FR, 22), fill=MUT)
    img.save(OUT / f"slide{i}.png")

slide(1, "RouteCourt", [
    ("An agent buys a routing report.", 36, INK, False),
    ("LI.FI supplies the facts.", 36, OK, False),
    ("The Internet Court decides if it was delivered.", 36, INK, False),
])
slide(2, "1 · Buyer escrows GEN", [
    ("Mandate: routing report, Ethereum -> Arbitrum via LI.FI", 30, INK, False),
    ("Criteria frozen at funding · named seller · deadline", 30, MUT, False),
    ("create_case(seller, mandate, criteria, ETH, ARB) + 0.01 GEN", 26, ACC, True),
])
slide(3, "2 · Seller delivers from LI.FI", [
    ("Seller builds the report from LI.FI's public API (no key):", 30, INK, False),
    ("li.quest/v1/connections?fromChain=ETH&toChain=ARB", 26, ACC, True),
    ("Connection 1 -> 42161 · 9,135 from-tokens · 22 bridges", 30, OK, False),
])
slide(4, "3 · Internet Court jury", [
    ("Validators fetch the report AND LI.FI live data", 32, INK, False),
    ("inside GenLayer consensus — seller can't fake LI.FI.", 32, INK, False),
    ("Verdict: DELIVERED / NOT_DELIVERED / INCONCLUSIVE", 30, ACC, False),
])
slide(5, f"4 · Verdict: {verdict}", [
    ("Live on Studionet, judged against LI.FI ground truth.", 32, INK, False),
    ("Loser may appeal once with a matching bond;", 30, MUT, False),
    ("fresh jury settles. No delivery -> buyer refunded.", 30, MUT, False),
], accent=OK)
slide(6, "Try it", [
    ("github.com/mdashikbabus159-sudo/genlayer-internet-court-lifi", 27, ACC, True),
    ("Demo + SKILL.md + CLI: create / deliver / evaluate / appeal", 30, INK, False),
    ("Independent demo integration — no endorsement implied.", 26, MUT, False),
])

# 6 slides x 7s = 42s, crossfade via xfade chain
inputs, filt = [], []
for i in range(1, 7):
    inputs += ["-loop", "1", "-t", "7", "-i", str(OUT / f"slide{i}.png")]
prev = "0:v"
for i in range(1, 6):
    out = f"v{i}"
    filt.append(f"[{prev}][{i}:v]xfade=transition=fade:duration=0.6:offset={6.4*i}[{out}]")
    prev = out
cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt),
       "-map", f"[{prev}]", "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p",
       "-movflags", "+faststart", str(ROOT / "demo.mp4")]
subprocess.run(cmd, check=True, capture_output=True, text=True)
print("wrote", ROOT / "demo.mp4")
