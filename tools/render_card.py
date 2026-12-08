#!/usr/bin/env python3
"""Render a NOORIX LinkedIn product card (1200x1500 PNG) with the real product photo.

Usage: python3 tools/render_card.py requests/<name>.json
Request JSON fields:
  output        images/noorix/<YYYY-MM-DD-slug>.png   (required, must not exist yet)
  product_image assets/noorix-products/<file>          (required, from catalog.json)
  kicker, brand, title, subtitle, specs[4-5], prices[[variant, "AED X,XXX"],...1-3], footnote, url
  logo          optional, default assets/noorix-products/_brand/logo-render.png
On any problem the script exits non-zero and writes renders/errors/<name>.txt.
"""
import glob, json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 1500
NAVY = (8, 22, 56); NAVY2 = (16, 48, 118); BLUE = (30, 110, 230); GOLD = (222, 168, 48)
WHITE = (255, 255, 255); INK = (18, 24, 38); GREY = (92, 102, 122); BG = (243, 246, 251); GREEN = (20, 150, 80)


def _font_path(weight):
    for pat in (f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf", f"/usr/share/fonts/**/Inter-{weight}.*",
                f"/usr/share/fonts/**/Inter*{weight}*.ttf"):
        hits = glob.glob(pat, recursive=True)
        if hits:
            return hits[0]
    fb = {"Regular": "DejaVuSans.ttf", "Medium": "DejaVuSans.ttf"}.get(weight, "DejaVuSans-Bold.ttf")
    hits = glob.glob(f"/usr/share/fonts/**/{fb}", recursive=True)
    if not hits:
        raise RuntimeError("no usable font found")
    return hits[0]


_cache = {}
def font(weight, size):
    key = (weight, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(_font_path(weight), size)
    return _cache[key]


def wrap(d, text, f, maxw):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, weight, size, maxw, max_lines, min_size):
    while True:
        f = font(weight, size)
        lines = wrap(d, text, f, maxw)
        if (len(lines) <= max_lines and all(d.textlength(l, font=f) <= maxw for l in lines)) or size <= min_size:
            if len(lines) > max_lines or any(d.textlength(l, font=f) > maxw for l in lines):
                raise ValueError(f"text does not fit: {text!r}")
            return f, lines
        size -= 2


def load_product(path):
    im = Image.open(path)
    im.load()
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert("RGB")
    # trim near-white margins
    diff = ImageChops.difference(im, Image.new("RGB", im.size, WHITE)).convert("L").point(lambda p: 255 if p > 18 else 0)
    box = diff.getbbox()
    if box:
        im = im.crop(box)
    if max(im.size) > 1400:
        im.thumbnail((1400, 1400), Image.LANCZOS)
    # clean faint off-white boxes
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            m, M = min(r, g, b), max(r, g, b)
            if m >= 232 and M - m < 12:
                px[x, y] = WHITE
    return im


def load_logo(path):
    logo = Image.open(path).convert("RGBA")
    data = [(r, g, b, 0) if min(r, g, b) > 238 and a > 0 else (r, g, b, a) for (r, g, b, a) in (logo.get_flattened_data() if hasattr(logo, "get_flattened_data") else logo.getdata())]
    logo.putdata(data)
    box = logo.getbbox()
    return logo.crop(box) if box else logo


def render(req, out_path):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    # header
    top = 330
    for y in range(top):
        t = y / top
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((760, -260, 1460, 420), fill=85)
    img.paste(Image.new("RGB", (W, H), BLUE), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)
    d.rectangle((0, top, W, top + 8), fill=GOLD)
    x = 60
    kick = (req.get("kicker") or "Now at NOORIX").upper()
    brand = (req.get("brand") or "").upper()
    d.text((x, 46), kick, font=font("Bold", 28), fill=GOLD)
    if brand:
        d.text((x + d.textlength(kick, font=font("Bold", 28)) + 22, 46), "·  " + brand, font=font("SemiBold", 28), fill=(190, 205, 235))
    try:
        tf, tl = fit_lines(d, req["title"], "ExtraBold", 84, W - 2 * x, 1, 60)
    except ValueError:
        tf, tl = fit_lines(d, req["title"], "ExtraBold", 72, W - 2 * x, 2, 46)
    y = 92
    for ln in tl:
        d.text((x, y), ln, font=tf, fill=WHITE); y += int(tf.size * 1.12)
    room = top - 24 - y
    if req.get("subtitle") and room >= 40:
        try:
            sf, sl = fit_lines(d, req["subtitle"], "Medium", 34, W - 2 * x, 2 if room >= 100 else 1, 24)
        except ValueError:
            sl = []
        for ln in sl:
            d.text((x, y + 8), ln, font=sf, fill=(205, 215, 235)); y += int(sf.size * 1.3)
    if y > top - 10:
        raise ValueError("header text overflows")

    # product photo panel
    p0 = (40, 370, 640, 970)
    d.rounded_rectangle(p0, 32, fill=WHITE, outline=(222, 228, 238), width=2)
    prod = load_product(req["product_image"])
    box_w, box_h = p0[2] - p0[0] - 70, p0[3] - p0[1] - 70
    s = min(box_w / prod.width, box_h / prod.height)
    s = min(s, 4.0)  # never upscale beyond 4x
    pw, ph = max(1, int(prod.width * s)), max(1, int(prod.height * s))
    prod = prod.resize((pw, ph), Image.LANCZOS)
    img.paste(prod, (p0[0] + (p0[2] - p0[0] - pw) // 2, p0[1] + (p0[3] - p0[1] - ph) // 2))
    d = ImageDraw.Draw(img)

    # features panel
    f0 = (665, 370, 1160, 970)
    d.rounded_rectangle(f0, 32, fill=WHITE, outline=(222, 228, 238), width=2)
    d.text((f0[0] + 32, f0[1] + 30), "KEY FEATURES", font=font("Bold", 26), fill=BLUE)
    specs = [s for s in req["specs"] if s][:5]
    if len(specs) < 3:
        raise ValueError("need at least 3 specs")
    avail = f0[3] - f0[1] - 100
    for size in range(32, 21, -2):
        bf = font("Medium", size); lh = int(size * 1.25)
        blocks = [wrap(d, sp, bf, f0[2] - f0[0] - 96) for sp in specs]
        need = sum(len(b) * lh for b in blocks) + 26 * (len(blocks) - 1)
        if need <= avail and all(len(b) <= 3 for b in blocks):
            break
    else:
        raise ValueError("specs do not fit")
    yy = f0[1] + 90 + (avail - need) // 3
    for b in blocks:
        d.ellipse((f0[0] + 32, yy + lh // 2 - 9, f0[0] + 50, yy + lh // 2 + 9), fill=GOLD)
        for ln in b:
            d.text((f0[0] + 68, yy), ln, font=bf, fill=INK); yy += lh
        yy += 26

    # prices
    prices = req["prices"][:3]
    if not prices:
        raise ValueError("no prices")
    py = 1000; gap = 22; n = len(prices); bw = (W - 80 - gap * (n - 1)) // n
    for i, (var, price) in enumerate(prices):
        bx = 40 + i * (bw + gap)
        d.rounded_rectangle((bx, py, bx + bw, py + 150), 26, fill=NAVY)
        vf, vl = fit_lines(d, var, "SemiBold", 30, bw - 56, 1, 18)
        d.text((bx + 28, py + 24), vl[0], font=vf, fill=(190, 205, 235))
        pf, pl = fit_lines(d, price, "ExtraBold", 58 if n < 3 else 48, bw - 56, 1, 26)
        d.text((bx + 28, py + 64), pl[0], font=pf, fill=WHITE)
    fy = H - 200
    if req.get("footnote"):
        nf, nl = fit_lines(d, req["footnote"], "Medium", 25, W - 2 * x, 2, 18)
        ny = py + 172
        for ln in nl:
            d.text((x, ny), ln, font=nf, fill=GREY); ny += int(nf.size * 1.4)
        if ny > fy - 6:
            raise ValueError("footnote overflows footer")

    # footer
    d.rectangle((0, fy, W, H), fill=WHITE); d.line([(0, fy), (W, fy)], fill=(222, 228, 238), width=2)
    logo = load_logo(req.get("logo") or "assets/noorix-products/_brand/logo-render.png")
    lh_ = 140 if logo.width / logo.height < 2 else 96
    lw = int(logo.width * lh_ / logo.height)
    if lw > 520:
        lw = 520; lh_ = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh_), Image.LANCZOS)
    img.paste(logo, (x - 10, fy + (H - fy - lh_) // 2), logo)
    d.text((W - x, fy + 56), req.get("url", "noorixae.com"), font=font("Bold", 38), fill=NAVY, anchor="ra")
    d.text((W - x, fy + 110), "WhatsApp +971 55 321 5977", font=font("SemiBold", 30), fill=GREEN, anchor="ra")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG", optimize=True)


def main(paths):
    rc = 0
    for p in paths:
        name = os.path.splitext(os.path.basename(p))[0]
        try:
            req = json.load(open(p))
            out = req["output"]
            if not out.startswith("images/noorix/") or not out.endswith(".png"):
                raise ValueError("output must be images/noorix/<name>.png")
            if os.path.exists(out):
                print(f"skip {p}: {out} already exists"); continue
            if not os.path.exists(req["product_image"]):
                raise FileNotFoundError(f"product image missing: {req['product_image']}")
            render(req, out)
            print(f"rendered {out}")
        except Exception as e:
            rc = 1
            os.makedirs("renders/errors", exist_ok=True)
            with open(f"renders/errors/{name}.txt", "w") as f:
                f.write(f"{type(e).__name__}: {e}\n")
            print(f"FAILED {p}: {e}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
