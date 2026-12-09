#!/usr/bin/env python3
"""Daily NOORIX LinkedIn candidates (runs in GitHub Actions, ~07:30 Asia/Dubai).

Picks up to 3 products from assets/noorix-products/catalog.json that were not used in the
last 14 days, re-checks each one on the LIVE product page (stock, every variant price,
spec table, payment wording, current product image), renders a card with the real
product photo, and writes images/noorix/daily/<YYYY-MM-DD>.json for the Claude task.
"""
import hashlib, html, io, json, os, re, sys, time
from datetime import datetime, timedelta, timezone

import requests
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import render_card  # noqa: E402

REPO_RAW = "https://raw.githubusercontent.com/ikramulhaq5511-jpg/linkedin-post-images/main/"
CAT = "assets/noorix-products/catalog.json"
DAILY = "images/noorix/daily"
UA = {"User-Agent": "NOORIX-daily-card/1.0 (+https://noorixae.com; owner-authorised)"}
DUBAI = timezone(timedelta(hours=4))
N_CANDIDATES = 3
MIN_IMAGE_SIDE = 400

# 7-day rotation of angles: (kicker, filter)
def is_phone(c): return "smartphone" in (c.get("category") or "").lower() or "/smartphones/" in c.get("category_url", "")
def is_watch(c): return "watch" in (c.get("category") or "").lower()
def is_acc(c): return any(k in (c.get("category") or "").lower() for k in ("accessor", "earbud", "charger", "audio"))
def brand_in(c, *b): return (c.get("brand") or "").lower() in [x.lower() for x in b]

ROTATION = [
    ("Samsung at NOORIX", lambda c: brand_in(c, "Samsung") and not is_watch(c) and not is_acc(c)),
    ("iPhone at NOORIX", lambda c: brand_in(c, "Apple") and not is_watch(c) and not is_acc(c)),
    ("Smartwatch pick", is_watch),
    ("OnePlus at NOORIX", lambda c: brand_in(c, "OnePlus") and not is_watch(c) and not is_acc(c)),
    ("Accessory pick", is_acc),
    ("Now at NOORIX", lambda c: brand_in(c, "Xiaomi", "Redmi", "HUAWEI", "Huawei", "OPPO", "vivo", "Vivo") and not is_watch(c) and not is_acc(c)),
    ("Flagship pick", lambda c: brand_in(c, "Google", "Samsung", "Apple", "OnePlus", "HUAWEI", "Huawei") and not is_watch(c) and not is_acc(c)),
]

S = requests.Session(); S.headers.update(UA)


def get(url):
    last = None
    for a in range(3):
        try:
            r = S.get(url, timeout=40)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = repr(e)
        time.sleep(3 * (a + 1))
    raise RuntimeError(f"{url}: {last}")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def parse_page(page):
    m = re.search(r'<script[^>]+id=["\']pdp-data["\'][^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise ValueError("pdp-data missing")
    pdp = json.loads(m.group(1))
    lds = []
    for b in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S):
        try:
            d = json.loads(b)
            lds.extend(d if isinstance(d, list) else [d])
        except Exception:
            pass
    prod = next((o for o in lds if isinstance(o, dict) and o.get("@type") == "Product"), {})
    offers = prod.get("offers") or {}
    if isinstance(offers, list):
        offers = offers[0] if offers else {}
    specs = []
    t = re.search(r'<table[^>]*class=["\'][^"\']*spec-table[^"\']*["\'][^>]*>(.*?)</table>', page, re.S)
    if t:
        for th, td in re.findall(r"<tr[^>]*>\s*<th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>", t.group(1), re.S):
            specs.append((clean(th), clean(td)))
    og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]*content=["\']([^"\']+)', page)
    text = clean(re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S))
    pay = {
        "cod": "Cash on Delivery" in text,
        "card": "Pay by card" in text or "card or Cash on Delivery" in text,
        "tabby": "Tabby instalments are available on eligible orders" in text,
        "tamara_not_offered": "Tamara is not offered" in text,
        "free_delivery": "Free delivery across the UAE" in text,
        "returns_7_day": "7‑day returns" in text or "7-day returns" in text,
    }
    m2 = re.search(r"(Pay by card[^.]*\.(?:[^.]*Tabby[^.]*\.)?(?:[^.]*Tamara[^.]*\.)?)", text)
    pay["payment_text"] = m2.group(1).strip() if m2 else ""
    return pdp, prod, offers, specs, (og.group(1) if og else None), pay


def variant_label(v):
    parts = []
    for k in ("ram", "storage", "size", "connectivity", "version", "condition"):
        if v.get(k):
            parts.append(str(v[k]))
    return " / ".join(parts) or "Standard"


def pick_prices(variants):
    seen, rows = set(), []
    for v in variants:
        if not isinstance(v.get("price"), (int, float)) or v["price"] <= 0:
            continue
        lab = variant_label(v)
        if lab in seen:
            continue
        seen.add(lab); rows.append((lab, int(round(v["price"]))))
    rows.sort(key=lambda r: r[1])
    if len(rows) > 3:
        rows = [rows[0], rows[len(rows) // 2], rows[-1]]
    return rows


def make_subtitle(desc):
    """First real sentence of the description (decimals like 6.7-inch never end a sentence)."""
    desc = re.sub(r"\s+", " ", desc or "").strip()
    if not desc:
        return ""
    first = re.split(r"(?<=[.!?])\s+(?=[A-Z])", desc)[0].strip()
    if first.endswith("."):
        first = first[:-1].rstrip()
    if not (15 <= len(first) <= 95) or not render_card.text_ok(first):
        return ""
    return first


SKIP_SPECS = {"brand", "model", "colours", "colors", "colour", "configurations", "variants", "warranty", "in the box"}


def card_specs(specs):
    out = []
    for k, v in specs:
        if k.lower() in SKIP_SPECS or not v:
            continue
        line = f"{k}: {v}" if len(v) < 24 else v
        if not render_card.text_ok(line):
            continue
        out.append(line)
        if len(out) == 5:
            break
    return out


def main():
    now = datetime.now(DUBAI)
    day = os.environ.get("NOORIX_DATE") or now.strftime("%Y-%m-%d")
    os.makedirs(DAILY, exist_ok=True)
    manifest_path = os.path.join(DAILY, f"{day}.json")
    if os.path.exists(manifest_path):
        if os.environ.get("NOORIX_FORCE") == "1":
            n = 1
            while os.path.exists(os.path.join(DAILY, f"{day}-attempt{n}.json")):
                n += 1
            os.rename(manifest_path, os.path.join(DAILY, f"{day}-attempt{n}.json"))
            print(f"force: previous manifest kept as {day}-attempt{n}.json")
        else:
            print(f"{manifest_path} exists; nothing to do"); return 0
    cat = json.load(open(CAT))["products"]
    # history: slugs + brands used in the last 14 days (from earlier manifests)
    recent, used_dates = set(), []
    d0 = datetime.strptime(day, "%Y-%m-%d")
    for fn in sorted(os.listdir(DAILY)):
        if not fn.endswith(".json"):
            continue
        try:
            dd = datetime.strptime(fn[:10], "%Y-%m-%d")
        except ValueError:
            continue
        if timedelta(0) < d0 - dd <= timedelta(days=14):
            m = json.load(open(os.path.join(DAILY, fn)))
            for c in m.get("candidates", []):
                if c.get("status") == "ready":
                    recent.add(c["slug"])
    extra_exclude = set()
    if os.path.exists("assets/noorix-products/exclude.txt"):
        extra_exclude = {l.strip() for l in open("assets/noorix-products/exclude.txt") if l.strip() and not l.startswith("#")}
    slot = d0.toordinal() % len(ROTATION)
    order = [ROTATION[(slot + i) % len(ROTATION)] for i in range(len(ROTATION))]

    def eligible(c):
        return (c["slug"] not in recent and c["slug"] not in extra_exclude and min(c["image_width"], c["image_height"]) >= MIN_IMAGE_SIDE
                and "used" not in c["slug"] and "refurb" not in c["slug"])

    pool = []
    for kicker, f in order:
        group = [c for c in cat if eligible(c) and f(c)]
        group.sort(key=lambda c: hashlib.sha256((day + c["slug"]).encode()).hexdigest())
        pool.extend((kicker, c) for c in group if all(c["slug"] != p[1]["slug"] for p in pool))
    pool.extend(("Now at NOORIX", c) for c in cat if eligible(c) and all(c["slug"] != p[1]["slug"] for p in pool))

    candidates, tried = [], 0
    for kicker, c in pool:
        if len([x for x in candidates if x["status"] == "ready"]) >= N_CANDIDATES or tried >= 30:
            break
        tried += 1
        rec = {"slug": c["slug"], "name": c["name"], "brand": c["brand"], "category": c["category"], "url": c["url"], "kicker": kicker}
        try:
            page = get(c["url"]).text
            pdp, prod, offers, specs, og, pay = parse_page(page)
            avail = str(offers.get("availability", "")).rsplit("/", 1)[-1]
            if avail != "InStock" or not pdp.get("orderable", True):
                raise ValueError(f"not in stock ({avail})")
            prices = pick_prices(pdp.get("variants") or [])
            if not prices:
                raise ValueError("no variant prices")
            if abs(min(p for _, p in prices) - float(offers.get("price", prices[0][1]))) > 0.5:
                raise ValueError("pdp-data price differs from JSON-LD price")
            lines = card_specs(specs)
            if len(lines) < 4:
                raise ValueError("fewer than 4 specs on page")
            # make sure the stored photo is still the site's current product image
            img_path = c["image"]
            if og and og != c.get("image_source_url"):
                data = get(og).content
                Image.open(io.BytesIO(data)).verify()
                ext = os.path.splitext(og.split("?")[0])[1] or ".jpg"
                img_path = f"assets/noorix-products/{c['slug']}{ext}"
                open(img_path, "wb").write(data)
                rec["image_refreshed_from"] = og
            w, h = Image.open(img_path).size
            if min(w, h) < MIN_IMAGE_SIDE:
                raise ValueError(f"product image too small {w}x{h}")
            foot = [f"Prices incl. VAT, as listed on noorixae.com on {d0.strftime('%-d %b %Y')}."]
            extras = []
            if pay["free_delivery"]: extras.append("Free UAE delivery")
            if pay["cod"]: extras.append("Card or Cash on Delivery")
            if pay["tabby"]: extras.append("Tabby on eligible orders, subject to approval")
            if extras: foot.append(" · ".join(extras) + ".")
            title = pdp.get("title") or c["name"]
            subtitle = make_subtitle(prod.get("description"))
            out = f"images/noorix/{day}-{c['slug']}.png"
            n = 2
            while os.path.exists(out):
                out = f"images/noorix/{day}-{c['slug']}-{n}.png"; n += 1
            req = {"output": out, "product_image": img_path, "kicker": kicker, "brand": c["brand"], "title": title,
                   "subtitle": subtitle, "specs": lines, "prices": [[l, f"AED {p:,}"] for l, p in prices],
                   "footnote": " ".join(foot), "url": "noorixae.com"}
            render_card.render(req, out)
            data = open(out, "rb").read()
            rec.update({"status": "ready", "title": title, "image": out, "image_raw_url": REPO_RAW + out,
                        "image_sha256": hashlib.sha256(data).hexdigest(), "image_bytes": len(data),
                        "product_photo": img_path, "product_photo_raw_url": REPO_RAW + img_path,
                        "prices": [{"variant": l, "aed": p} for l, p in prices],
                        "all_variants": pdp.get("variants"), "colours": pdp.get("colours"),
                        "specs": [{"label": k, "value": v} for k, v in specs], "card_specs": lines,
                        "subtitle": subtitle, "payment": pay, "availability": avail,
                        "validation": "passed: text complete, no overflow/overlap, photo size ok",
                        "checked_at": datetime.now(DUBAI).isoformat(timespec="seconds")})
            print(f"ready: {c['slug']} -> {out}")
        except Exception as e:
            rec.update({"status": "skipped", "reason": str(e)})
            print(f"skip {c['slug']}: {e}")
        candidates.append(rec)
        time.sleep(0.5)

    manifest = {"date": day, "generated_at": datetime.now(DUBAI).isoformat(timespec="seconds"),
                "rotation_slot": slot, "candidates": candidates,
                "ready": [x["slug"] for x in candidates if x["status"] == "ready"]}
    json.dump(manifest, open(manifest_path, "w"), indent=1, ensure_ascii=False)
    print(f"wrote {manifest_path}: {len(manifest['ready'])} ready")
    return 0 if manifest["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
