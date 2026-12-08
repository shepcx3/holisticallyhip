#!/usr/bin/env python3
"""Build the prototype's product data from the store's product list.

Reads data/products.csv (columns: Title, Product Link, Image Link) and writes
assets/data/products.js, which the prototype pages load.

The list has no brand, category or price columns, so:
  * the brand is read from the start of each title, using BRANDS below;
  * categories are a best guess from the brand and words in the title. The live
    Shopify theme uses the store's real collections instead;
  * prices are left out.

Optional extra columns are used when present: Brand (or Vendor), Price,
Compare At Price, and Collections (handles separated by ";" or "|").

Usage: python3 tools/build_products.py
"""
import csv
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "products.csv"
OUT = ROOT / "assets" / "data" / "products.js"

SKIP_HANDLES = {"test-product"}

# Canonical brand -> title prefixes that mean that brand (lowercase).
BRANDS = {
    "Natural Factors": ["natural factors"],
    "Divine Essence": ["divine essence"],
    "Living Alchemy": ["living alchemy"],
    "Lake & Main": ["lake & main"],
    "Organic Traditions": ["organic traditions"],
    "Bacon Basketware": ["bacon basketware"],
    "Wildwood Creek": ["wildwood creek"],
    "Urban Spa": ["urban spa"],
    "Skin Essence Organics": ["skin essence organics", "skin essence"],
    "The Unscented Company": ["the unscented company"],
    "Hereward Farms": ["hereward farms"],
    "Green Beaver": ["green beaver"],
    "Jen Sutherland Studio": ["jen sutherland studio", "jen sutherland"],
    "Prairie Naturals": ["prairie naturals", "prairie"],
    "Good Protein": ["good protein"],
    "Herb & Earth": ["herb & earth"],
    "Wooden Toys by Chris": ["wooden toys by chris"],
    "Good Juju": ["good juju"],
    "Natural Calm": ["natural calm"],
    "The Cure": ["the cure skincare", "the cure"],
    "Rise Kombucha": ["rise kombucha"],
    "Smart Sweets": ["smart sweets", "smartsweets", "smart sweet"],
    "Everist": ["everist", "everest"],
    "Farm Girl": ["farm girl"],
    "Beck's Broth": ["beck's broth"],
    "Spa Relaxus": ["spa relaxus"],
    "ESW Beauty": ["esw beauty"],
    "Birch Babe": ["birch babe"],
    "BioSil": ["biosil"],
    "Lavish Earth": ["lavish earth"],
    "Routine": ["routine"],
    "Genesis Tallow": ["genesis tallow", "genesis"],
    "AquaOmega": ["aquaomega", "aqua omega"],
    "Blume": ["blume"],
    "Heritage Store": ["heritage store"],
    "Alben Lane": ["alben lane candle co.", "alben lane"],
    "Bend Beauty": ["bend beauty"],
    "Anointment": ["anointment natural skin care", "anointment"],
    "Joni": ["joni"],
    "Wildcraft": ["wildcraft"],
    "Holistically Hip": ["holistically hip"],
    "Picot": ["picot"],
    "Province Apothecary": ["province apothecary"],
    "Ember Wellness": ["ember wellness"],
    "CanPrev": ["canprev"],
    "Land Art": ["land art"],
    "Birdgirl Art": ["birdgirl art"],
    "Aeryon Wellness": ["aeryon wellness"],
    "Beekeeper's Naturals": ["beekeeper's naturals"],
    "Thrive Provisions": ["thrive provisions"],
    "Sweets from the Earth": ["sweets from the earth", "sweets from earth"],
    "Boo Bamboo": ["boo bamboo"],
    "Rainbo": ["rainbo", "rainbow"],
    "Carina Organics": ["carina organics"],
    "Superior Bakes": ["superior bakes"],
    "Catalina Crunch": ["catalina crunch"],
    "Mode": ["mode -"],
    "Covered Bridge": ["covered bridge"],
    "St. Francis Herb Farm": ["st. francis herb farm"],
    "PAUME": ["paume"],
    "Shiva's Delight": ["shiva’s delight", "shiva's delight"],
    "Talia": ["talia"],
    "House of Jude": ["house of jude"],
    "WomenSense": ["womensense"],
    "Vitruvi": ["vitruvi"],
    "Somedays": ["somedays"],
    "Quantum": ["quantum health", "quantum"],
    "Ultimate": ["ultimate"],
    "Honibee": ["honibee"],
    "Soul": ["soul"],
    "Ripe": ["ripe"],
    "Satya": ["satya"],
    "Kalaya": ["kalaya"],
    "Unreal": ["unreal"],
    "Olipop": ["olipop"],
    "Poppi": ["poppi"],
    "Wedderspoon": ["wedderspoon"],
    "Nixit": ["nixit"],
    "Herbaland": ["herbaland"],
    "Subi": ["subi"],
    "Acure": ["acure"],
    "Attitude": ["attitude"],
    "Tanit": ["tanit"],
    "Natrel": ["natrel"],
    "Kloud": ["kloud"],
    "KATŌ": ["katō"],
    "EcoTools": ["ecotools"],
    "Suku": ["suku"],
    "New Nordic": ["new nordic"],
    "BioSteel": ["biosteel"],
    "Mosse": ["mosse"],
    "Green Sun": ["green sun"],
    "Bisou": ["bisou"],
    "Trubar": ["trubar"],
    "Lean Fit": ["lean fit"],
    "Culture Pop": ["culture pop"],
    "Kheops": ["kheops"],
    "Cha's Organics": ["cha's organics", "cha's organic"],
    "Nomz": ["nomz"],
    "Made Good": ["made good"],
    "Jovial": ["jovial"],
    "King Island": ["king island"],
    "Hardbite": ["hardbite"],
    "DeeBee's": ["deebee's"],
    "Daryl's Bars": ["daryl's bars"],
    "Omega Nutrition": ["omega nutrition"],
    "Preferred Nutrition": ["preferred nutrition"],
    "3 Brains": ["3 brains"],
    "Earthwise": ["earthwise"],
    "AtlanTick": ["atlantick", "atlantic tick"],
    "Gingerbug": ["gingerbug"],
    "Nala": ["nala"],
    "Fleurs": ["fleurs"],
    "Peek": ["peek"],
    "Comfy'z": ["comfy'z", "comfyz"],
    "Exerfit": ["exerfit"],
    "Foggy River Farm": ["foggy river farm"],
    "Kuveé Spa": ["kuveé spa"],
    "Earth Creations": ["earth creations"],
    "Ener-C": ["ener-c"],
    "Ener-B": ["ener-b"],
    "Ener-IV": ["ener-iv"],
    "Eska": ["eska"],
    "Alpha": ["alpha dme"],
    "Kingston Tallow": ["kingston tallow"],
    "Mic's Pallette": ["mic’s pallette", "mic's pallette"],
}
# Products sold under a Routine scent name without the brand in the title.
ROUTINE_SCENTS = ("sexy sadie", "dirty hipster")

SUPPLEMENT_BRANDS = {
    "Natural Factors", "CanPrev", "Living Alchemy", "WomenSense", "AquaOmega", "BioSil",
    "Prairie Naturals", "St. Francis Herb Farm", "Ultimate", "Preferred Nutrition", "3 Brains",
    "Land Art", "Bend Beauty", "Aeryon Wellness", "Honibee", "Herbaland", "New Nordic", "Suku",
    "Natural Calm", "Rainbo", "Subi", "Organic Traditions", "Omega Nutrition", "Ener-C", "Ener-B", "Ener-IV",
    "Lean Fit", "Good Protein", "Mosse",
}
SNACK_BRANDS = {
    "Smart Sweets", "Farm Girl", "Beck's Broth", "Blume", "Rise Kombucha", "Good Protein",
    "Thrive Provisions", "Sweets from the Earth", "Superior Bakes", "Catalina Crunch", "Mode",
    "Soul", "Covered Bridge", "Hardbite", "King Island", "Jovial", "Daryl's Bars", "DeeBee's",
    "Cha's Organics", "Nomz", "Made Good", "Trubar", "Culture Pop", "Olipop", "Poppi",
    "Gingerbug", "Unreal", "Kloud", "Natrel", "Green Sun", "Ripe", "Bisou", "Fleurs", "Talia",
    "Foggy River Farm", "Eska", "Wedderspoon",
}
HOME_BRANDS = {
    "Bacon Basketware", "Jen Sutherland Studio", "Herb & Earth", "Wooden Toys by Chris",
    "Vitruvi", "Birdgirl Art", "House of Jude", "Kheops", "Earth Creations", "Mic's Pallette",
    "Peek", "Comfy'z", "Exerfit", "KATŌ", "BioSteel",
}
WELLNESS_BRANDS = {
    "Lake & Main", "Routine", "Wildcraft", "Skin Essence Organics", "PAUME", "Everist",
    "Green Beaver", "Urban Spa", "Spa Relaxus", "ESW Beauty", "Birch Babe", "Lavish Earth",
    "Genesis Tallow", "Heritage Store", "The Cure", "Anointment", "Hereward Farms",
    "Province Apothecary", "Ember Wellness", "Somedays", "Satya", "Good Juju",
    "Carina Organics", "Boo Bamboo", "Picot", "Divine Essence", "Wildwood Creek",
    "The Unscented Company", "Acure", "Attitude", "Tanit", "Kuveé Spa", "Shiva's Delight",
    "Nala", "Alben Lane", "EcoTools", "Kingston Tallow", "Nixit", "Joni", "Earthwise",
}

HOME_WORDS = (
    "candle", "diffuser", "diffusing", "incense", "basket", " rug", "carpet", " pot", "vase",
    "pillow 22", "cushion", "towel", "tote", "market bag", "cotton bag", "shoulder bag", "makeup bag",
    "toys", "card bundle", "hand made cards", "studio note", "laundry", "dishwasher", "floor cleaner",
    "cleaning tablets", "toilet", "dryer balls", "palo santo", "gemstone", "worry stone", "selenite",
    "lamp base", "matches", "room spray", "linen spray", "pillow spray", "reed", "bracelet",
    "bathrobe", "socks", "sandals", "yoga mat", "essential oil blend", "essential oil kit",
    "tea infuser", "whisk", "shaker cup", "scent refill", "everywhere mist", "botanical mist",
    "plastic lined", "belly basket", "gift card",
)
SNACK_WORDS = (
    "granola", "chips", "cookie", "popcorn", "gummy worms", "candy", "freezies", "kombucha",
    "soda", "broth", "hot chocolate", "chocolate bar", "dark chocolate 80", "mini bars", "fudge bar",
    "date square", "coconut rolls", "energy bar", "energy balls", "energy bites", "protein bar",
    "beef bar", "latte", "matcha tea", "cacao powder", "loose leaf tea", "tea bags", "tarot tea",
    "moodshine tea", "asorted tea", "spring water", "manuka honey", "milkshake", "protein shake",
    "all-in-one shake", "all-in one shake", "pancake", "loaf mix", "cereal", "snack mix",
    "chocolate covered", "coconut milk powder", "hydration powder", "cultured coconut",
    "lollipops", "fish gummies", "tropical sours", "wild berries", "ginger beer", "virgin coconut oil",
)
# Health is need-based: sleep, stress, digestion, immunity, hormones, first aid,
# oral care and period care. Matched at the start of a word.
HEALTH_WORDS = (
    "sleep", "stress", "calm", "immune", "defense", "probiotic", "digest", "enzyme", "heartburn",
    "gastro", "gluten", "lactase", "ibs", "fibre", "cleanse", "liver", "cold sore", "cough", "throat",
    "lysine", "meno", "estro", "thyro", "vitex", "prenatal", "pms", "uti ", "cranberry", "prostate",
    "testosterone", "male energy", "pain relief", "joint", "eczema", "tick ", "insect", "mosquito",
    "toothbrush", "melatonin", "gaba", "5-htp", "tryptophan", "memory", "mind", "wisdom", "adrenal",
    "blood sugar", "iron", "women", "woman", "therazinc", "oregano", "black walnut", "electrolyte",
    "hydration", "muscle rescue", "saffron", "ashwagandha", "rhodiola", "holy basil", "milk thistle",
    "magnesium", "valerian", "charcoal", "papaya", "bromelain", "dgl", "garlic", "anti-anxiety",
)
# The only health needs that body-care and home brands are matched on.
CARE_WORDS = (
    "toothpaste", "mouthwash", "mouth wash", "sunscreen", "pads", "tampons", "liners", "lubricant",
    "foaming wash", "eczema", "tick ", "insect", "mosquito", "castor oil", "witch hazel", "cough",
    "headache", "insomnia", "anti-stress", "antibacterial", "post partum", "nipple", "perineum",
    "belly butter", "belly jelly", "raspberry relief", "after flow", "solace soak", "magnesium spray",
    "sleep essential", "breathe",
)
SUPPLEMENT_WORDS = (
    "vitamin", "magnesium", "collagen", "omega", "capsule", "softgel", "tincture", "creatine",
    "melatonin", "zinc", "multivitamin", "protein powder", "full spectrum", "medi-c",
)


def clean_title(raw):
    t = html.unescape(raw).replace("\xa0", " ")
    t = re.sub(r"\s*\|\s*Holistically Hip\s*$", "", t)
    return re.sub(r"\s+", " ", t).strip()


def find_brand(title):
    low = title.lower()
    best = None
    for brand, prefixes in BRANDS.items():
        for p in prefixes:
            if low.startswith(p) and (len(low) == len(p) or not low[len(p)].isalnum()):
                if best is None or len(p) > len(best[1]):
                    best = (brand, p)
    if best:
        name = title[len(best[1]):].lstrip(" -–—:|*,").strip()
        return best[0], (name or title)
    if low.startswith(ROUTINE_SCENTS):
        return "Routine", title
    return "", title


def has(text, words):
    """True if any word starts at a word boundary in text."""
    return any(re.search(r"(?<![a-z0-9])" + re.escape(w), text) for w in words)


def categorise(brand, title, name):
    full = " " + title.lower() + " "
    short = " " + name.lower() + " "
    body_care = brand in WELLNESS_BRANDS
    home_brand = brand in HOME_BRANDS
    food = brand in SNACK_BRANDS
    pills = brand in SUPPLEMENT_BRANDS

    home = home_brand or (not food and not pills and has(short, HOME_WORDS))
    snack = food or (not body_care and not home_brand and has(short, SNACK_WORDS))
    supp = pills or (not body_care and not home and not snack and has(full, SUPPLEMENT_WORDS))
    wellness = body_care and not home
    if home_brand:
        health = has(short, ("sleep essential", "breathe"))
    elif body_care or home:
        health = has(short, CARE_WORDS)
    else:
        health = has(full, HEALTH_WORDS) or has(short, CARE_WORDS)
    if "sunscreen" in short:
        wellness = True

    cats = [c for c, on in (("health", health), ("wellness", wellness), ("home", home),
                            ("snacks", snack), ("supplements", supp)) if on]
    return cats or ["wellness"]


def main():
    with SRC.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    cols = {c.lower(): c for c in rows[0].keys()}
    get = lambda r, *names: next((r[cols[n]].strip() for n in names if n in cols and r[cols[n]]), "")

    products = []
    for r in rows:
        link = get(r, "product link")
        handle = urlparse(link).path.rstrip("/").split("/")[-1]
        if not handle or handle in SKIP_HANDLES:
            continue
        title = clean_title(get(r, "title"))
        brand, name = find_brand(title)
        brand = get(r, "brand", "vendor") or brand
        image = get(r, "image link")
        image = "" if image.upper() == "NO IMAGE" else image
        cats = [c.strip().lower() for c in re.split(r"[;|]", get(r, "collections")) if c.strip()]
        p = {"handle": handle, "title": title, "name": name, "brand": brand, "url": link,
             "collections": cats or categorise(brand, title, name)}
        if image:
            p["image"] = image
            ext = Path(urlparse(image).path).suffix.lower()
            p["file"] = handle + ext
        price = get(r, "price")
        if price:
            p["price"] = price
            compare = get(r, "compare at price")
            if compare and compare != price:
                p["compare"] = compare
                if "sale" not in p["collections"]:
                    p["collections"].append("sale")
        products.append(p)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    body = ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in products)
    OUT.write_text(
        "/* Generated by tools/build_products.py from data/products.csv. Do not edit by hand. */\n"
        f"window.HH_PRODUCTS = [\n{body}\n];\n", encoding="utf-8")

    counts = {}
    for p in products:
        for c in p["collections"]:
            counts[c] = counts.get(c, 0) + 1
    print(f"{len(products)} products -> {OUT.relative_to(ROOT)}")
    print("  with a picture:", sum(1 for p in products if p.get("image")))
    print("  with a brand:", sum(1 for p in products if p["brand"]))
    print("  per category:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if "--list" in sys.argv:
        for p in products:
            print(f'{"/".join(p["collections"]):28} | {p["brand"]:22} | {p["name"]}')


if __name__ == "__main__":
    main()
