#!/usr/bin/env python3
"""Render a portrait tutorial carousel (cover, numbered steps, closing slide) from a JSON spec.

Usage: python3 -I render.py spec.json
All image paths in the spec are relative to the spec file unless absolute.
Screenshot coordinates (crop, highlight, click, type_text) are in the
screenshot's ORIGINAL pixel space, so you can read them off the source image.
See ../SKILL.md for the spec format and the house style.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

spec_path = sys.argv[1]
spec = json.load(open(spec_path))
BASE = os.path.dirname(os.path.abspath(spec_path))
P = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)

st = spec.get("style", {})
W, H = st.get("size", [1080, 1350])
BLUR = st.get("blur", 13)
FONT = P(st["font"]) if "font" in st else os.path.join(ASSETS, "LuckiestGuy.ttf")
if "accent" not in st:
    sys.exit("style.accent is required: sample the app's own brand colour (scripts/app_colors.py) - there is no default")
ACCENT = tuple(st["accent"])
TITLE = st.get("title_size", 92)
CAP = st.get("caption_size", 41)
CARD_H, CARD_TOP = st.get("card_height", 680), st.get("card_top", 285)
HAND = st.get("click_size", 58)
HAND_ANGLE = st.get("click_angle", 18)
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
COLORS = {"white": WHITE, "black": BLACK, "accent": ACCENT}
col = lambda c: COLORS[c] if isinstance(c, str) else tuple(c)
OUT = P(spec.get("out", "output"))
os.makedirs(OUT, exist_ok=True)


def bg():
    b = spec["background"]
    im = Image.open(P(b["image"])).convert("RGB")
    s = max(H / im.height, W / im.width)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    fx = b.get("focus_x", 0.5)  # 0 = left edge, 1 = right edge of the source
    x0 = round((im.width - W) * fx)
    y0 = round((im.height - H) * b.get("focus_y", 0.5))
    return im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(BLUR))


def text_runs(d, cx, y, runs, size, stroke, ratio=0.10):
    """Centred line made of differently coloured runs: [[text, colour], ...]."""
    f = ImageFont.truetype(FONT, size)
    sw = max(2, round(size * ratio))
    l, _, r, _ = d.textbbox((0, 0), "".join(t for t, _ in runs), font=f)
    x = cx - (r - l) / 2 - l
    for t, c in runs:
        d.text((x, y), t, font=f, fill=col(c), stroke_width=sw, stroke_fill=stroke)
        x += d.textlength(t, font=f)


def logo_badge(cfg, width=430):
    import numpy as np
    a = np.asarray(Image.open(P(cfg["image"])).convert("RGB").crop(cfg["crop"])).astype(float)
    if "bg" in cfg:  # turn the screenshot's page colour into white
        alpha = np.clip((np.linalg.norm(a - np.array(cfg["bg"], float), axis=2) - 12) / 50, 0, 1)[..., None]
        a = 255 * (1 - alpha) + a * alpha
    logo = Image.fromarray(a.astype("uint8"))
    width = cfg.get("width", width)
    logo = logo.resize((width, round(logo.height * width / logo.width)), Image.LANCZOS)
    pad = 22
    b = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad))
    ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), 26, fill=(255, 255, 255, 255))
    b.paste(logo, (pad, pad))
    return b


def card(im, step, radius=22):
    sc = Image.open(P(step["image"])).convert("RGB")
    for t in step.get("type_text", []):  # e.g. masked sample input
        f = ImageFont.truetype(P(t["font"]) if "font" in t else SANS, t.get("size", 44))
        ImageDraw.Draw(sc).text(tuple(t["xy"]), t["text"], font=f, fill=tuple(t.get("color", [40, 40, 40])), anchor="lm")
    crop = step.get("crop", [0, 0, sc.width, sc.height])
    sc = sc.crop(crop)
    w = round(sc.width * CARD_H / sc.height)
    sc = sc.resize((w, CARD_H), Image.LANCZOS)
    x, top = (W - w) // 2, CARD_TOP
    mask = Image.new("L", sc.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, CARD_H - 1), radius, fill=255)
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x, top + 14, x + w, top + CARD_H + 14), radius, fill=150)
    im.paste(Image.new("RGB", im.size, BLACK), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    im.paste(sc, (x, top), mask)
    s = w / (crop[2] - crop[0])
    return lambda ox, oy: (x + (ox - crop[0]) * s, top + (oy - crop[1]) * s)


def highlight(im, m, box, pad=8):
    x0, y0 = m(box[0], box[1]); x1, y1 = m(box[2], box[3])
    ImageDraw.Draw(im).rounded_rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), 12, outline=ACCENT, width=6)


def hand(im, tip):
    """Click icon with its fingertip on `tip`, tilted. Keep `tip` beside the label, never on it."""
    h = Image.open(os.path.join(ASSETS, "click_icon.png")).convert("RGBA")
    tx, ty, R = 470, 222, 760  # fingertip in the source icon; pad radius
    c = Image.new("RGBA", (2 * R, 2 * R)); c.paste(h, (R - tx, R - ty), h)
    c = c.rotate(HAND_ANGLE, resample=Image.BICUBIC)
    l, t, r, b = c.getbbox(); c = c.crop((l, t, r, b))
    k = HAND / 600
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    im.paste(c, (round(tip[0] - (R - l) * k), round(tip[1] - (R - t) * k)), c)


def caption(im, num, text, y):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, CAP)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    dia, gap = round(CAP * 1.4), 14
    x0 = (W - (dia + gap + r - l)) / 2 if num else (W - (r - l)) / 2 - (dia + gap)
    cy = y + (t + b) / 2
    if num:
        d.ellipse((x0, cy - dia / 2, x0 + dia, cy + dia / 2), fill=ACCENT, outline=WHITE, width=5)
        fn = ImageFont.truetype(FONT, round(CAP * 0.88))
        nl, nt, nr, nb = d.textbbox((0, 0), str(num), font=fn)
        d.text((x0 + dia / 2 - (nl + nr) / 2, cy - (nt + nb) / 2 + 2), str(num), font=fn, fill=WHITE)
    d.text((x0 + dia + gap - l, y), text, font=f, fill=ACCENT, stroke_width=round(CAP * 0.09), stroke_fill=WHITE)


def swipe(im):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 34)
    x1, y = W - 60, H - 92
    ax0 = x1 - 52
    pts = [(ax0, y - 7), (x1 - 20, y - 7), (x1 - 20, y - 19), (x1, y), (x1 - 20, y + 19), (x1 - 20, y + 7), (ax0, y + 7)]
    d.polygon(pts, fill=WHITE, outline=BLACK, width=4)
    d.text((ax0 - 14, y), "SWIPE", font=f, fill=WHITE, stroke_width=4, stroke_fill=BLACK, anchor="rm")


def watermark(im):
    if spec.get("watermark"):
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        ImageDraw.Draw(im).text((W / 2, H - 45), spec["watermark"], font=f, fill=WHITE, stroke_width=3, stroke_fill=BLACK, anchor="mm")


def title_slide(cfg):
    im = bg(); d = ImageDraw.Draw(im)
    lines, sub = cfg["lines"], cfg.get("subtitle")
    block = TITLE * (1.05 * (len(lines) - 1) + 1) + (TITLE * 1.2 if sub else 0)
    y = cfg.get("y", (H - block) / 2 - 20)
    if cfg.get("logo"):
        b = logo_badge(cfg["logo"])
        im.paste(b, ((W - b.width) // 2, round(y - b.height - 40)), b)
    for i, runs in enumerate(lines):
        text_runs(d, W / 2, y + i * TITLE * 1.05, runs, TITLE, BLACK)
    if sub:
        text_runs(d, W / 2, y + (len(lines) - 1) * TITLE * 1.05 + TITLE * 1.2, [[sub, "white"]], round(TITLE * 0.43), BLACK)
    return im


slides = []
if "cover" in spec:
    slides.append(("cover", title_slide(spec["cover"])))
for i, step in enumerate(spec.get("steps", []), 1):
    im = bg()
    m = card(im, step)
    for box in step.get("highlight", []):
        highlight(im, m, box)
    caption(im, i if spec.get("numbered", True) else None, step["caption"], CARD_TOP + CARD_H + 26)
    if "click" in step:
        hand(im, m(*step["click"]))
    slides.append((step.get("name", f"langkah_{i}"), im))
if "closing" in spec:
    slides.append(("penutup", title_slide(spec["closing"])))

files = []
for n, (name, im) in enumerate(slides, 1):
    if spec.get("swipe", True) and n < len(slides):
        swipe(im)
    watermark(im)
    fn = os.path.join(OUT, f"{n}_{name}.png")
    im.save(fn); files.append(fn)

# contact sheet for quick review (not a deliverable)
t = [Image.open(f).resize((W // 2, H // 2)) for f in files]
sheet = Image.new("RGB", ((W // 2 + 10) * len(t) + 10, H // 2 + 20), (30, 30, 30))
for i, im in enumerate(t):
    sheet.paste(im, (10 + i * (W // 2 + 10), 10))
sheet.save(os.path.join(OUT, "_semua.png"))
print("\n".join(files + [os.path.join(OUT, "_semua.png")]))
