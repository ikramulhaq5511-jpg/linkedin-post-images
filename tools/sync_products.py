#!/usr/bin/env python3
"""One-time / on-demand NOORIX product image sync (runs in GitHub Actions).

Reads https://noorixae.com/sitemap.xml, opens every /product/ page, downloads the
product's own images (og:image + JSON-LD Product images, original bytes) into
assets/noorix-products/, downloads the site's logo assets into
assets/noorix-products/_brand/, and writes catalog.json, catalog.csv and SYNC-REPORT.md.
"""
import csv, hashlib, html, io, json, os, re, sys, time
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image

SITE = "https://noorixae.com"
REPO_RAW = "https://raw.githubusercontent.com/ikramulhaq5511-jpg/linkedin-post-images/main/"
OUT = "assets/noorix-products"
BRAND = os.path.join(OUT, "_brand")
UA = {"User-Agent": "NOORIX-image-sync/1.0 (+https://noorixae.com; owner-authorised)"}
MAX_IMAGES = 4

S = requests.Session(); S.headers.update(UA)


def get(url, **kw):
    for attempt in range(3):
        try:
            r = S.get(url, timeout=40, **kw)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}"
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{url}: {last}")


def meta(page, prop):
    m = re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']+)' % re.escape(prop), page, re.I) \
        or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']%s["\']' % re.escape(prop), page, re.I)
    return html.unescape(m.group(1)).strip() if m else None


def ld_objects(page):
    out = []
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block)
        except Exception:
            continue
        stack = [data]
        while stack:
            o = stack.pop()
            if isinstance(o, list):
                stack.extend(o)
            elif isinstance(o, dict):
                out.append(o)
                if "@graph" in o:
                    stack.append(o["@graph"])
    return out


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        res = []
        for x in v:
            res.extend(as_list(x))
        return res
    if isinstance(v, dict):
        return as_list(v.get("url") or v.get("contentUrl"))
    return [str(v)]


def image_info(data):
    im = Image.open(io.BytesIO(data))
    return im.format, im.size


def ext_for(fmt, url):
    m = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp", "GIF": "gif", "AVIF": "avif"}
    if fmt in m:
        return m[fmt]
    e = os.path.splitext(urlparse(url).path)[1].lstrip(".").lower()
    return e or "img"


def main():
    os.makedirs(BRAND, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sm = get(SITE + "/sitemap.xml").text
    urls = [u.strip() for u in re.findall(r"<loc>(.*?)</loc>", sm)]
    products = sorted({u for u in urls if "/product/" in u})
    print(f"{len(products)} product URLs")

    catalog, failures = [], []
    for i, url in enumerate(products, 1):
        slug = urlparse(url).path.strip("/").split("/")[-1]
        try:
            page = get(url).text
            lds = ld_objects(page)
            prod = next((o for o in lds if str(o.get("@type", "")).lower() == "product"), {})
            name = (prod.get("name") or meta(page, "og:title") or slug).strip()
            name = re.split(r"\s+(?:Price in UAE|\|)", name)[0].strip()
            brand = prod.get("brand")
            brand = (brand.get("name") if isinstance(brand, dict) else brand) or ""
            crumbs = next((o for o in lds if str(o.get("@type", "")).lower() == "breadcrumblist"), {})
            names = [it.get("name") or (it.get("item") or {}).get("name", "") for it in crumbs.get("itemListElement", []) if isinstance(it, dict)]
            category = names[1] if len(names) > 2 else ""
            offers = prod.get("offers") or {}
            if isinstance(offers, list):
                offers = offers[0] if offers else {}
            availability = str(offers.get("availability", "")).rsplit("/", 1)[-1]

            cands = []
            for u in [meta(page, "og:image")] + as_list(prod.get("image")):
                if u:
                    u = urljoin(url, u)
                    if u not in cands:
                        cands.append(u)
            imgs = []
            for u in cands[: MAX_IMAGES + 2]:
                try:
                    data = get(u).content
                    fmt, (w, h) = image_info(data)
                except Exception as e:
                    print(f"  image fail {u}: {e}")
                    continue
                digest = hashlib.sha256(data).hexdigest()
                if any(x["sha256"] == digest for x in imgs):
                    continue
                imgs.append({"src": u, "data": data, "fmt": fmt, "w": w, "h": h, "sha256": digest})
                if len(imgs) >= MAX_IMAGES:
                    break
            if not imgs:
                raise RuntimeError("no downloadable product image")
            # primary = og:image (first candidate) unless a much larger image of the same product exists
            primary = imgs[0]
            big = max(imgs, key=lambda x: x["w"] * x["h"])
            if big is not primary and big["w"] * big["h"] >= 2.25 * primary["w"] * primary["h"]:
                imgs.remove(big); imgs.insert(0, big); primary = big
            saved = []
            for n, im in enumerate(imgs):
                fn = f"{slug}.{ext_for(im['fmt'], im['src'])}" if n == 0 else f"{slug}-{n + 1}.{ext_for(im['fmt'], im['src'])}"
                path = os.path.join(OUT, fn)
                with open(path, "wb") as f:
                    f.write(im["data"])
                saved.append({"path": path, "raw_url": REPO_RAW + path, "source_url": im["src"],
                              "width": im["w"], "height": im["h"], "bytes": len(im["data"]), "sha256": im["sha256"]})
            catalog.append({
                "slug": slug, "name": name, "brand": brand, "category": category, "url": url,
                "availability_at_sync": availability,
                "image": saved[0]["path"], "image_raw_url": saved[0]["raw_url"],
                "image_width": saved[0]["width"], "image_height": saved[0]["height"],
                "image_source_url": saved[0]["source_url"],
                "extra_images": [s["raw_url"] for s in saved[1:]],
                "images": saved, "synced_at": now,
            })
            print(f"[{i}/{len(products)}] {slug}: {len(saved)} image(s), primary {saved[0]['width']}x{saved[0]['height']}")
        except Exception as e:
            failures.append({"slug": slug, "url": url, "error": str(e)})
            print(f"[{i}/{len(products)}] {slug}: FAILED {e}")
        time.sleep(0.25)

    # Brand / logo assets referenced on the homepage
    brand_assets = []
    try:
        home = get(SITE + "/").text
        refs = set(re.findall(r'["\'(]((?:https://noorixae\.com)?/brand/[^"\')\s]+)', home))
        for extra in ("/brand/noorix-logo-stacked.png", "/brand/noorix-logo-header.png", "/brand/noorix-logo-footer.png"):
            refs.add(extra)
        for r in sorted(refs):
            u = urljoin(SITE, r)
            try:
                data = get(u).content
                fmt, (w, h) = image_info(data)
            except Exception:
                continue
            fn = os.path.basename(urlparse(u).path)
            path = os.path.join(BRAND, fn)
            with open(path, "wb") as f:
                f.write(data)
            brand_assets.append({"path": path, "raw_url": REPO_RAW + path, "source_url": u, "width": w, "height": h})
    except Exception as e:
        failures.append({"slug": "_brand", "url": SITE, "error": str(e)})
    # Rendering logo: the largest wide logo found (original bytes kept above)
    stacked = [b for b in brand_assets if b["path"].endswith("noorix-logo-stacked.png")]
    logos = stacked or [b for b in brand_assets if "logo" in b["path"].lower()] or brand_assets
    if logos:
        best = max(logos, key=lambda b: b["width"] * b["height"])
        Image.open(best["path"]).convert("RGBA").save(os.path.join(BRAND, "logo-render.png"))

    catalog.sort(key=lambda c: (c["brand"].lower(), c["name"].lower()))
    with open(os.path.join(OUT, "catalog.json"), "w") as f:
        json.dump({"generated_at": now, "site": SITE, "count": len(catalog), "products": catalog,
                   "brand_assets": brand_assets, "failures": failures}, f, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, "catalog.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slug", "name", "brand", "category", "website_url", "github_image_url", "width", "height", "availability_at_sync"])
        for c in catalog:
            w.writerow([c["slug"], c["name"], c["brand"], c["category"], c["url"], c["image_raw_url"], c["image_width"], c["image_height"], c["availability_at_sync"]])
    small = [c for c in catalog if min(c["image_width"], c["image_height"]) < 500]
    with open(os.path.join(OUT, "SYNC-REPORT.md"), "w") as f:
        f.write(f"# NOORIX product image sync\n\nRun: {now}\n\n- Product URLs in sitemap: {len(products)}\n- Synced: {len(catalog)}\n- Failed: {len(failures)}\n- Primary image under 500px: {len(small)}\n- Brand assets: {len(brand_assets)}\n\n")
        if failures:
            f.write("## Failures\n\n" + "".join(f"- {x['slug']}: {x['error']}\n" for x in failures) + "\n")
        if small:
            f.write("## Small primary images (<500px)\n\n" + "".join(f"- {c['slug']}: {c['image_width']}x{c['image_height']}\n" for c in small) + "\n")
    print(f"done: {len(catalog)} synced, {len(failures)} failed")
    return 0 if catalog else 1


if __name__ == "__main__":
    sys.exit(main())
