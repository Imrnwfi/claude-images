import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT, FONT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
RED = (216, 29, 46)
YEL = (255, 201, 31)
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

def card(im, name, crop, height=680, top=285):
    sc = Image.open(f"{SRC}/bahan/{name}").convert("RGB").crop(crop)
    w = round(sc.width * height / sc.height)
    sc = sc.resize((w, height), Image.LANCZOS)
    x = (W - w) // 2
    im.paste(sc, (x, top))
    return x, top, w / (crop[2] - crop[0]), crop

def caption(im, text, y):
    d = ImageDraw.Draw(im)
    text_runs(d, W / 2, y, [(text, RED)], 41, WHITE, 0.09)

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

# 1 - cover
im = bg(); d = ImageDraw.Draw(im)
size = 77  # 40% smaller than 128
f = ImageFont.truetype(FONT, size)
y = 575  # keep the block centred where it was
lh = text_runs(d, W / 2, y, [("CARA SEMAK", WHITE)], size, BLACK, 0.10)
text_runs(d, W / 2, y + size * 1.05, [("SARA", RED)], size, BLACK, 0.10)
im.save(f"{OUT}/1_cover.png")

# 2 - buka portal
im = bg()
x, top, s, crop = card(im, "1796314713066.jpg", (0, 175, 1080, 1735))
caption(im, "BUKA PORTAL SARA", top + 680 + 22)
# fingertip at right end of 'Semak Kelayakan' button, clear of the label (orig ~ (930,1620))
hand(im, (x + (930 - crop[0]) * s, top + (1620 - crop[1]) * s))
im.save(f"{OUT}/2_buka_portal.png")

# 3 - isi mykad
im = bg()
x, top, s, crop = card(im, "1796314713041.jpg", (0, 225, 1080, 1595))
caption(im, "ISI NO MYKAD", top + 680 + 22)
im.save(f"{OUT}/3_isi_mykad.png")

# 4 - lihat baki
im = bg()
x, top, s, crop = card(im, "1796314713024.jpg", (0, 235, 1080, 1520))
caption(im, "LIHAT BAKI", top + 680 + 22)
im.save(f"{OUT}/4_lihat_baki.png")

# contact sheet
tiles = [Image.open(f"{OUT}/{n}") for n in sorted(os.listdir(OUT)) if n[0].isdigit()]
sheet = Image.new("RGB", (W // 2 * 4 + 50, H // 2 + 20), (30, 30, 30))
for i, t in enumerate(tiles):
    sheet.paste(t.resize((W // 2, H // 2)), (10 + i * (W // 2 + 10), 10))
sheet.save(f"{OUT}/mockup_semua.png")
