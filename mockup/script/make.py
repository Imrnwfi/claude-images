import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT, FONT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
RED = (216, 29, 46)
BLACK, WHITE = (0, 0, 0), (255, 255, 255)

def bg():
    im = Image.open(f"{SRC}/bahan/1796314713003.png").convert("RGB")
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS)
    x0 = 750
    im = im.crop((x0, 0, x0 + W, H))
    # soften blur 13/100
    return im.filter(ImageFilter.GaussianBlur(13))

def text_runs(d, cx, y, runs, size, stroke_rgb, stroke_ratio):
    f = ImageFont.truetype(FONT, size)
    sw = max(2, round(size * stroke_ratio))
    full = "".join(t for t, _ in runs)
    l, t0, r, b = d.textbbox((0, 0), full, font=f)
    x = cx - (r - l) / 2 - l
    for t, col in runs:
        d.text((x, y), t, font=f, fill=col, stroke_width=sw, stroke_fill=stroke_rgb)
        x += d.textlength(t, font=f)
    return b - t0 + sw * 2

def card(im, name, crop, height=680, top=285, radius=22, edit=None):
    """Paste a screenshot as a rounded card with a soft drop shadow."""
    sc = Image.open(f"{SRC}/bahan/{name}").convert("RGB")
    if edit:
        edit(sc)
    sc = sc.crop(crop)
    w = round(sc.width * height / sc.height)
    sc = sc.resize((w, height), Image.LANCZOS)
    x = (W - w) // 2
    mask = Image.new("L", sc.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, height - 1), radius, fill=255)
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x, top + 14, x + w, top + height + 14), radius, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.paste(Image.new("RGB", im.size, (0, 0, 0)), (0, 0), sh)
    im.paste(sc, (x, top), mask)
    return x, top, w / (crop[2] - crop[0]), crop

def to_card(c, ox, oy):
    """Map a point in the source screenshot to slide coordinates."""
    x, top, s, crop = c
    return x + (ox - crop[0]) * s, top + (oy - crop[1]) * s

def highlight(im, c, box, pad=8, width=6):
    d = ImageDraw.Draw(im)
    x0, y0 = to_card(c, box[0], box[1]); x1, y1 = to_card(c, box[2], box[3])
    d.rounded_rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), 12, outline=RED, width=width)

CAP = 41
def caption(im, num, text, y):
    """Numbered step badge followed by the caption, centred as one group."""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, CAP)
    sw = round(CAP * 0.09)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    dia, gap = 58, 14
    total = dia + gap + (r - l)
    x0 = (W - total) / 2
    cy = y + (t + b) / 2
    d.ellipse((x0, cy - dia / 2, x0 + dia, cy + dia / 2), fill=RED, outline=WHITE, width=5)
    fn = ImageFont.truetype(FONT, 36)
    nl, nt, nr, nb = d.textbbox((0, 0), str(num), font=fn)
    d.text((x0 + dia / 2 - (nl + nr) / 2, cy - (nt + nb) / 2 + 2), str(num), font=fn, fill=WHITE)
    d.text((x0 + dia + gap - l, y), text, font=f, fill=RED, stroke_width=sw, stroke_fill=WHITE)

def hand(im, tip_xy, size=58, angle=18):
    """Paste the click icon so its index fingertip sits on tip_xy, tilted by angle (CCW)."""
    h = Image.open(f"{SRC}/bahan/CLICK ICON.png").convert("RGBA")
    tx, ty, R = 470, 222, 760          # fingertip in source icon; pad radius
    canvas = Image.new("RGBA", (2 * R, 2 * R))
    canvas.paste(h, (R - tx, R - ty), h)  # fingertip now at canvas centre
    canvas = canvas.rotate(angle, resample=Image.BICUBIC)
    canvas = canvas.crop(canvas.getbbox())
    # recompute centre position after crop
    bb = Image.new("RGBA", (2 * R, 2 * R)); bb.paste(h, (R - tx, R - ty), h)
    l, t, _, _ = bb.rotate(angle, resample=Image.BICUBIC).getbbox()
    sc = size / 600                     # 600 px = icon hand width in source
    c = canvas.resize((round(canvas.width * sc), round(canvas.height * sc)), Image.LANCZOS)
    im.paste(c, (round(tip_xy[0] - (R - l) * sc), round(tip_xy[1] - (R - t) * sc)), c)

UI_FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def fill_mykad(sc):
    """Type a masked sample MyKad number into the empty input field."""
    d = ImageDraw.Draw(sc)
    f = ImageFont.truetype(UI_FONT, 44)
    d.text((62, 1041), "9001XXXXXXXX", font=f, fill=(40, 40, 40), anchor="lm")

def sara_logo(width=430):
    """SARA logo from the portal screenshot, beige background turned white, on a rounded white badge."""
    import numpy as np
    a = np.asarray(Image.open(f"{SRC}/bahan/1796314713024.jpg").convert("RGB").crop((280, 248, 790, 385))).astype(float)
    beige = np.array([238, 233, 214], float)
    alpha = np.clip((np.linalg.norm(a - beige, axis=2) - 12) / 50, 0, 1)[..., None]
    a = 255 * (1 - alpha) + a * alpha
    logo = Image.fromarray(a.astype("uint8"))
    logo = logo.resize((width, round(logo.height * width / logo.width)), Image.LANCZOS)
    pad = 22
    badge = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(badge).rounded_rectangle((0, 0, badge.width - 1, badge.height - 1), 26, fill=(255, 255, 255, 255))
    badge.paste(logo, (pad, pad))
    return badge

def swipe(im):
    """'SWIPE' + arrow, bottom-right."""
    d = ImageDraw.Draw(im)
    size, sw = 34, 4
    f = ImageFont.truetype(FONT, size)
    x1, y = W - 60, 1258
    # arrow: shaft + head, white with black outline
    ax0, ax1, ay = x1 - 52, x1, y
    pts = [(ax0, ay - 7), (ax1 - 20, ay - 7), (ax1 - 20, ay - 19), (ax1, ay),
           (ax1 - 20, ay + 19), (ax1 - 20, ay + 7), (ax0, ay + 7)]
    d.polygon(pts, fill=WHITE, outline=BLACK, width=sw)
    tw = d.textlength("SWIPE", font=f)
    d.text((ax0 - 14 - tw, ay), "SWIPE", font=f, fill=WHITE, stroke_width=sw, stroke_fill=BLACK, anchor="lm")

def handle(im):
    """@tutorich watermark, bottom centre (sans font: Luckiest Guy has no lowercase)."""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    d.text((W / 2, 1305), "@tutorich", font=f, fill=WHITE, stroke_width=3, stroke_fill=BLACK, anchor="mm")

def save(im, fname, more=True):
    # watermark removed at user request
    if more:
        swipe(im)
    im.save(f"{OUT}/{fname}")

TITLE = 92  # 77 + 20%

def title_slide(fname, line1, line2, sub, y=545, logo=False, more=True):
    im = bg(); d = ImageDraw.Draw(im)
    if logo:
        b = sara_logo()
        im.paste(b, ((W - b.width) // 2, y - b.height - 40), b)
    text_runs(d, W / 2, y, line1, TITLE, BLACK, 0.10)
    text_runs(d, W / 2, y + TITLE * 1.05, line2, TITLE, BLACK, 0.10)
    text_runs(d, W / 2, y + TITLE * 2.25, [(sub, WHITE)], 40, BLACK, 0.10)
    save(im, fname, more)

# 1 - cover
title_slide("1_cover.png", [("CARA SEMAK", WHITE)], [("SARA", RED)], "3 LANGKAH MUDAH", y=600, logo=True)

# 2 - buka portal
im = bg()
c = card(im, "1796314713066.jpg", (0, 175, 1080, 1735))
caption(im, 1, "BUKA PORTAL SARA", 285 + 680 + 26)
hand(im, to_card(c, 930, 1620))      # right end of 'Semak Kelayakan', clear of the label
save(im, "2_buka_portal.png")

# 3 - isi mykad
im = bg()
c = card(im, "1796314713041.jpg", (0, 225, 1080, 1595), edit=fill_mykad)
highlight(im, c, (34, 992, 1045, 1091))   # MyKad input field
caption(im, 2, "ISI NO MYKAD", 285 + 680 + 26)
hand(im, to_card(c, 760, 1500))      # just right of 'Semakan Status' button
save(im, "3_isi_mykad.png")

# 4 - lihat baki
im = bg()
c = card(im, "1796314713024.jpg", (0, 235, 1080, 1520))
highlight(im, c, (45, 1297, 1032, 1487))  # 'Baki Terkumpul' row
caption(im, 3, "LIHAT BAKI", 285 + 680 + 26)
save(im, "4_lihat_baki.png")

# 5 - closing
title_slide("5_simpan_kongsi.png", [("SIMPAN &", WHITE)], [("KONGSI!", RED)], "UNTUK RUJUKAN NANTI", more=False)

# contact sheet
tiles = [Image.open(f"{OUT}/{n}") for n in sorted(os.listdir(OUT)) if n[0].isdigit()]
n = len(tiles)
sheet = Image.new("RGB", (W // 2 * n + 10 * (n + 1), H // 2 + 20), (30, 30, 30))
for i, t in enumerate(tiles):
    sheet.paste(t.resize((W // 2, H // 2)), (10 + i * (W // 2 + 10), 10))
sheet.save(f"{OUT}/mockup_semua.png")
