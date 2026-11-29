#!/usr/bin/env python3
"""Local verifier for THE SATURDAY GLOBE v6 (news-image-20261128).

Checks, all local (no pairwise judge gate — GLM/Nemotron discredited):
 1. determinism — generate.py run twice gives byte-identical entry.png
 2. geometry — 1024x1024 RGB, entry.png in the 300–700 KB band, <=1 MiB
 3. burst regression — no Riyadh/Kyiv arc-coloured pixels outside
    their scene rects (the v3 R2 defect class)
 4. gap rows — the 2–4px gaps between sections stay clean paper
 5. fact badges — a dark badge pill on all 13 scene cards
 6. numbers band — 6/6 cells carry digits + label pixels
 7. crops — full page, 300px downscale, masthead, numbers, leads,
    small rows, ALSO, map, written to tools/verify-out/ for the
    visual read (human/eye check, not scripted)

Usage: python3 tools/verify.py
Exit 0 only when every scripted check passes.
"""
import hashlib
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENTRY = os.path.join(ROOT, "entry.png")
OUTDIR = os.path.join(HERE, "verify-out")
W = H = 1024
PAPER = (250, 246, 238)

FAILURES = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    if not ok:
        FAILURES.append(name)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run_generate(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    env = dict(os.environ)
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    proc = subprocess.run([sys.executable, os.path.join(HERE, "generate.py")],
                          env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(f"generate.py failed: {proc.returncode}")
    return os.path.join(out_dir, "entry.png")


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    # 1. determinism: two fresh runs must be byte-identical, and must
    # match the committed entry.png.
    p1 = run_generate(os.path.join(OUTDIR, "run1"))
    p2 = run_generate(os.path.join(OUTDIR, "run2"))
    h1, h2, h0 = sha256(p1), sha256(p2), sha256(ENTRY)
    check("determinism", h1 == h2 == h0, f"{h0[:12]} (run1 {h1[:12]}, "
          f"run2 {h2[:12]})")

    img = Image.open(ENTRY)
    check("geometry", img.size == (W, H) and img.mode == "RGB",
          f"{img.size} {img.mode}")
    size = os.path.getsize(ENTRY)
    check("size-band", 300_000 <= size <= 700_000 and size <= 1024 * 1024,
          f"{size} bytes")
    px = img.load()

    # Scene rects, from the render layout (masthead 120, numbers 56+4,
    # chips 22+4, utc 14+4, header 18 -> leads start at y=242).
    lead_y, lead_h = 242, 180
    lead_w = (992 - 2 * 8) // 3
    sec_y, sec_h = 426, 118
    sec_w = (992 - 4 * 8) // 5

    def scene_rect(idx):
        """(x, y, w, h) of the scene layer for scene index idx (0-based)."""
        if idx < 3:
            x = 16 + idx * (lead_w + 8)
            return (x + 1, lead_y + 1, lead_w - 2, 96)
        r, c = divmod(idx - 3, 5)
        x = 16 + c * (sec_w + 8)
        y = sec_y + r * (sec_h + 6)
        return (x + 1, y + 1, sec_w - 2, 56)

    # 3. burst regression: arc colours must not appear outside their
    # own scene rect (Kyiv idx 2 lead, Riyadh idx 6 small row 1).
    def count_color_outside(color, rect):
        x0, y0, w0, h0 = rect
        n = 0
        for yy in range(H):
            for xx in range(W):
                if (x0 <= xx < x0 + w0 and y0 <= yy < y0 + h0):
                    continue
                if px[xx, yy] == color:
                    n += 1
        return n

    # (full-page scan is 1M pixels; sample every pixel is fine, ~1s)
    riyadh_out = count_color_outside((255, 190, 90), scene_rect(6))
    kyiv_out = count_color_outside((255, 200, 80), scene_rect(2))
    check("burst-regression", riyadh_out == 0 and kyiv_out == 0,
          f"riyadh-arc-out={riyadh_out} kyiv-arc-out={kyiv_out}")

    # 4. gap rows between sections must stay clean paper.
    def row_deviation(y):
        worst = 0
        for xx in range(16, 1008):
            r, g, b = px[xx, y]
            worst = max(worst, abs(r - PAPER[0]), abs(g - PAPER[1]),
                        abs(b - PAPER[2]))
        return worst

    gaps = [177, 178, 203, 204, 221, 222, 423, 424, 546, 547, 669, 670]
    worst_gap = max(row_deviation(y) for y in gaps)
    check("gap-rows", worst_gap <= 27, f"max deviation {worst_gap} "
          f"(threshold 27)")

    # 5. fact badges: dark pill pixels (badge bg 26,26,26 +- grain)
    # in the top-right 160x16 zone of every scene layer.
    def badge_pixels(rect):
        x0, y0, w0, h0 = rect
        n = 0
        for yy in range(y0, min(y0 + 16, y0 + h0)):
            for xx in range(max(x0, x0 + w0 - 160), x0 + w0):
                r, g, b = px[xx, yy]
                if 17 <= r <= 35 and 17 <= g <= 35 and 17 <= b <= 35:
                    n += 1
        return n

    badge_counts = [badge_pixels(scene_rect(i)) for i in range(13)]
    check("fact-badges", all(n >= 100 for n in badge_counts),
          f"min {min(badge_counts)} px, counts {badge_counts}")

    # 6. numbers band: 6 cells, each must carry yellow digit pixels
    # and light label pixels.
    band_y = 120
    bw = (992 - 5 * 8) // 6
    num_ok = True
    cells = []
    for i in range(6):
        x0 = 16 + i * (bw + 8)
        digits = labels = 0
        for yy in range(band_y + 2, band_y + 30):
            for xx in range(x0 + 4, x0 + bw - 4):
                r, g, b = px[xx, yy]
                if r > 230 and 190 < g < 240 and b < 130:
                    digits += 1
        for yy in range(band_y + 38, band_y + 54):
            for xx in range(x0 + 4, x0 + bw - 4):
                r, g, b = px[xx, yy]
                if r > 180 and g > 180 and b > 180:
                    labels += 1
        cells.append((digits, labels))
        if digits < 50 or labels < 20:
            num_ok = False
    check("numbers-band", num_ok, f"per-cell (digits, labels): {cells}")

    # 7. crops for the visual read.
    img.save(os.path.join(OUTDIR, "full.png"))
    img.resize((300, 300), Image.LANCZOS).save(
        os.path.join(OUTDIR, "down-300.png"))
    img.crop((0, 0, W, 130)).save(os.path.join(OUTDIR, "masthead.png"))
    img.crop((0, 120, W, 180)).save(os.path.join(OUTDIR, "numbers.png"))
    img.crop((0, 242, W, 426)).save(os.path.join(OUTDIR, "leads.png"))
    img.crop((0, 426, W, 672)).save(os.path.join(OUTDIR, "small.png"))
    img.crop((0, 672, W, 850)).save(os.path.join(OUTDIR, "also.png"))
    img.crop((0, 850, W, 1024)).save(os.path.join(OUTDIR, "bottom.png"))
    print(f"crops written to {OUTDIR}")

    if FAILURES:
        print(f"VERIFY FAILED: {FAILURES}")
        return 1
    print("VERIFY: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
