#!/usr/bin/env python3
"""Match downloaded product pictures to products.

Builds one spreadsheet row per product picture: title, product link, picture
link and the matching file in your downloads folder.

Product list (either works):
  * Shopify admin export: Products -> Export -> All products -> CSV
  * The store's public product feed, saved from a browser:
      https://holisticallyhip.ca/products.json?limit=250&page=1   (then page=2, 3, 4, 5)

Usage:
  python3 tools/match_images.py --products products_export.csv --images ~/Downloads/product-pictures
  python3 tools/match_images.py --products page1.json page2.json page3.json page4.json page5.json --images ~/Downloads/product-pictures

Writes product-images.csv (and two short lists of anything left over) next to
the products file, or to --out.
"""
import argparse
import csv
import difflib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".heic"}
SIZE_SUFFIX = re.compile(
    r"(_(\d+x\d*|\d*x\d+|pico|icon|thumb|small|compact|medium|large|grande|original|master))+(@\d+x)?$"
)
COPY_SUFFIX = re.compile(r"(\s*\(\d+\)|-copy|\s+copy)$")


def key_for(name):
    """Normalise a file name or URL so a download matches its source URL."""
    name = unquote(Path(urlparse(name).path).name).lower()
    stem = name.rsplit(".", 1)[0] if "." in name else name
    stem = COPY_SUFFIX.sub("", stem)
    stem = SIZE_SUFFIX.sub("", stem)
    return stem


def loose(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def load_products(paths, store_url):
    """Return a list of {handle, title, url, images: [(position, src)]}."""
    products = {}
    order = []
    for path in paths:
        path = Path(path)
        if path.suffix.lower() == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
            for p in data.get("products", []):
                handle = p["handle"]
                if handle not in products:
                    order.append(handle)
                    products[handle] = {"handle": handle, "title": p.get("title", ""), "images": []}
                for i, img in enumerate(p.get("images", []), 1):
                    products[handle]["images"].append((img.get("position", i), img["src"]))
        else:
            with path.open(newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    handle = (row.get("Handle") or "").strip()
                    if not handle:
                        continue
                    if handle not in products:
                        order.append(handle)
                        products[handle] = {"handle": handle, "title": "", "images": []}
                    p = products[handle]
                    if row.get("Title"):
                        p["title"] = row["Title"].strip()
                    for col, pos_col in (("Image Src", "Image Position"), ("Variant Image", None)):
                        src = (row.get(col) or "").strip()
                        if src and src not in [s for _, s in p["images"]]:
                            pos = row.get(pos_col) if pos_col else ""
                            p["images"].append((int(pos) if pos and pos.isdigit() else 99, src))
    result = []
    for handle in order:
        p = products[handle]
        p["images"].sort(key=lambda x: x[0])
        p["url"] = f"{store_url.rstrip('/')}/products/{handle}"
        result.append(p)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--products", nargs="+", required=True, help="Shopify product CSV export or products.json pages")
    ap.add_argument("--images", required=True, help="Folder with the downloaded pictures (searched recursively)")
    ap.add_argument("--store", default="https://holisticallyhip.ca", help="Store address for product links")
    ap.add_argument("--out", help="Folder for the results (default: next to the products file)")
    ap.add_argument("--cutoff", type=float, default=0.82, help="How close a fuzzy name match must be (0-1)")
    args = ap.parse_args()

    products = load_products(args.products, args.store)
    if not products:
        sys.exit("No products found in the products file.")

    folder = Path(args.images).expanduser()
    files = [f for f in folder.rglob("*") if f.is_file() and f.suffix.lower() in IMAGE_EXTS]
    by_key = {}
    for f in files:
        by_key.setdefault(key_for(f.name), []).append(f)

    used = set()
    rows = []

    # Pass 1: exact matches between a picture link and a downloaded file name.
    pending = []
    for p in products:
        if not p["images"]:
            pending.append((p, None, 1))
            continue
        for n, (_, src) in enumerate(p["images"], 1):
            hits = [f for f in by_key.get(key_for(src), []) if f not in used]
            if hits:
                used.add(hits[0])
                rows.append((p, n, src, hits[0], "exact"))
            else:
                pending.append((p, src, n))

    # Pass 2: fuzzy match what's left by product handle or title.
    leftovers = [f for f in files if f not in used]
    names = {f: loose(key_for(f.name)) for f in leftovers}
    for p, src, n in pending:
        candidates = [f for f in leftovers if f not in used]
        best, best_score = None, 0.0
        targets = {loose(p["handle"]), loose(p["title"])}
        if src:
            targets.add(loose(key_for(src)))
        for f in candidates:
            for t in targets:
                if not t:
                    continue
                score = difflib.SequenceMatcher(None, names[f], t).ratio()
                if score > best_score:
                    best, best_score = f, score
        if best and best_score >= args.cutoff:
            used.add(best)
            rows.append((p, n, src or "", best, f"fuzzy {best_score:.2f}"))
        else:
            rows.append((p, n, src or "", None, "no picture found" if src else "no picture on product"))

    out = Path(args.out).expanduser() if args.out else Path(args.products[0]).resolve().parent
    out.mkdir(parents=True, exist_ok=True)
    position = {p["handle"]: i for i, p in enumerate(products)}
    rows.sort(key=lambda r: (position[r[0]["handle"]], r[1] or 0))

    main_csv = out / "product-images.csv"
    with main_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Title", "Product link", "Picture #", "Picture link", "Downloaded file", "Match"])
        for p, n, src, file, how in rows:
            w.writerow([p["title"], p["url"], n or "", src, str(file.relative_to(folder)) if file else "", how])

    extra_files = sorted(f for f in files if f not in used)
    with (out / "unmatched-pictures.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Downloaded file"])
        for file in extra_files:
            w.writerow([str(file.relative_to(folder))])

    missing = [r for r in rows if r[3] is None]
    with (out / "products-missing-pictures.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Title", "Product link", "Reason"])
        for p, _, _, _, how in missing:
            w.writerow([p["title"], p["url"], how])

    exact = sum(1 for r in rows if r[4] == "exact")
    fuzzy = sum(1 for r in rows if r[4].startswith("fuzzy"))
    print(f"{len(products)} products, {len(files)} downloaded pictures")
    print(f"  {exact} matched exactly by file name")
    print(f"  {fuzzy} matched by similar name (check the 'Match' column)")
    print(f"  {len(missing)} product pictures with no file  -> products-missing-pictures.csv")
    print(f"  {len(extra_files)} files not matched to a product -> unmatched-pictures.csv")
    print(f"Wrote {main_csv}")


if __name__ == "__main__":
    main()
