#!/usr/bin/env python3
"""List the dominant brand colours in app/portal screenshots, to pick style.accent.

Usage: python3 -I app_colors.py ss1.jpg [ss2.jpg ...]
Ignores near-white, near-grey and near-black pixels (page backgrounds and body
text), then groups the remaining saturated pixels into coarse colour bins.
"""
import sys, colorsys
from collections import Counter
from PIL import Image

bins = Counter()
for path in sys.argv[1:]:
    im = Image.open(path).convert("RGB")
    im.thumbnail((400, 800))
    raw = im.tobytes()
    for r, g, b in zip(raw[0::3], raw[1::3], raw[2::3]):
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s < 0.45 or l < 0.15 or l > 0.85:
            continue
        bins[(r // 24 * 24 + 12, g // 24 * 24 + 12, b // 24 * 24 + 12)] += 1

total = sum(bins.values()) or 1
print("rgb              hex      share")
for (r, g, b), n in bins.most_common(8):
    print(f"[{r:3d},{g:3d},{b:3d}]  #{r:02x}{g:02x}{b:02x}  {100 * n / total:5.1f}%")
