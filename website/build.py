"""Build the website into website/_site/.

    python website/build.py            build it
    python website/build.py --serve    build it, then show it at http://127.0.0.1:8000

Every published card becomes a plain HTML page of its own, readable without any script.
site.js only adds to that: search, the filters on the compare pages, the carcass on the
front page, previews of links, and steps that can be ticked off.

What is published is decided in prepare.py. New cards, and new countries, appear in the
contents, the comparisons and the "Used in" lists by themselves.
"""
import collections
import html
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify
from PIL import Image, ImageOps

import prepare as P

SITE = "https://tituspetersson7.github.io/Cook-bible/"
NAME = "The Cooking Bible"
TAGLINE = "How to cook, and why the world cooks the way it does."
HERE, ROOT = P.HERE, P.ROOT
OUT = HERE / "_site"
esc = html.escape

# The craft, chapter by chapter: address, title, a line about it, the folders it holds.
# Countries are not listed here: they come from the folders of Volume II.
CRAFT = [
    ("methods", "Methods", "Heat, salt, time and the knife", ["craft/methods"]),
    ("flavour", "Flavour", "Taste, pairing, texture, seasoning", ["craft/flavour"]),
    ("meat", "Meat", "Every part of every animal", ["craft/meat"]),
    ("fish", "Fish and shellfish", "From cod to sea urchin", ["craft/fish-shellfish"]),
    ("ingredients", "Ingredients", "Vegetables, dairy, spices, fats", ["craft/ingredients"]),
    ("components", "Components", "Stocks, sauces, dumplings, pasta", ["craft/components"]),
    ("reference", "Reference", "Temperatures, ratings, how to read", ["craft/appendices", "craft/front"]),
]
WHY = ("why-cuisines-differ", "Why cuisines differ", "Land, fuel, trade, faith and class",
       ["world/front", "world/why-cuisines-differ", "world/appendix-service"])
SUBS = {  # folder names that read badly as they are
    "beef-veal": "Beef and veal", "roots-tubers": "Roots and tubers", "stems-shoots": "Stems and shoots",
    "grains-pulses": "Grains and pulses", "fats-oils": "Fats and oils", "fruit-berries": "Fruit and berries",
    "condiments-ferments": "Condiments and ferments", "nuts-seeds": "Nuts and seeds",
    "condiments-preserves": "Condiments and preserves", "starches-dumplings": "Starches and dumplings",
    "doughs-coatings": "Doughs and coatings", "puree-bodied": "Purée-bodied", "smoked-dried": "Smoked and dried",
    "blood-liver": "Blood and liver", "cured-preserved": "Cured and preserved", "whale-shark": "Whale and shark",
    "white-fish": "White sea fish", "roe": "Roe and urchin", "other-domestic": "Other domestic animals",
    "salmonids": "Salmon and trout", "appendices": "Tables", "front": "About the book",
    "appendix-service": "Service",
}
LANG = {"us": "American", "at": "Austrian", "cz": "Czech", "se": "Swedish", "jm": "Jamaican", "tw": "Taiwanese",
        "sv": "Swedish", "fr": "French", "it": "Italian", "de": "German", "es": "Spanish", "en": "English",
        "hu": "Hungarian", "ja": "Japanese", "zh": "Chinese", "no": "Norwegian", "ko": "Korean", "hi": "Hindi",
        "pt": "Portuguese", "fi": "Finnish", "ar": "Arabic", "pl": "Polish", "tr": "Turkish", "el": "Greek",
        "th": "Thai", "ms": "Malay", "ru": "Russian", "nl": "Dutch", "vi": "Vietnamese", "is": "Icelandic",
        "ro": "Romanian", "da": "Danish", "sw": "Swahili", "af": "Afrikaans", "qu": "Quechua", "ur": "Urdu",
        "tl": "Tagalog", "id": "Indonesian", "sk": "Slovak", "cs": "Czech", "mn": "Mongolian", "yo": "Yoruba",
        "he": "Hebrew", "so": "Somali", "ml": "Malayalam", "kl": "Greenlandic", "iu": "Inuktitut",
        "scn": "Sicilian", "nap": "Neapolitan", "haw": "Hawaiian", "fa": "Persian", "oc": "Occitan",
        "yi": "Yiddish", "fo": "Faroese", "vec": "Venetian", "bn": "Bengali", "kk": "Kazakh",
        "en-us": "American", "en-gb": "British", "en-za": "South African", "en-bz": "Belizean",
        "en-gh": "Ghanaian", "en-jm": "Jamaican", "fr-ci": "Ivorian"}
NOT_ISO = {"us", "at", "cz", "se", "jm", "tw"}      # country codes used as if they were languages

# Which card each region of a carcass drawing opens. Regions are the layer-… groups of the SVG.
CARCASSES = {
    "beef": ("Beef", "beef-cuts.svg", "craft/meat/beef-veal/cuts/", {
        "chuck": "chuck", "brisket": "brisket", "shin-fore": "beef-shin", "shin-hind": "beef-shin",
        "ribeye": "ribeye", "sirloin": "sirloin", "flank": "flank-steak", "short-ribs": "beef-short-ribs",
        "rump": "rump", "fillet": "beef-fillet", "topside": "topside", "silverside": "silverside",
        "thick-flank": "thick-flank", "cheek": "ox-cheek", "tail": "oxtail"}, "chuck"),
    "pork": ("Pork", "pork-cuts.svg", "craft/meat/pork/cuts/", {
        "cheek": "pork-cheek", "neck": "pork-neck", "shoulder": "pork-shoulder", "loin": "pork-chop",
        "tenderloin": "pork-tenderloin", "belly": "pork-belly", "ribs": "pork-ribs", "leg": "pork-leg",
        "fore-hock": "pork-knuckle", "hind-hock": "pork-knuckle", "fore-trotter": "../offal/pork-trotters",
        "hind-trotter": "../offal/pork-trotters"}, "belly"),
    "lamb": ("Lamb", "lamb-cuts.svg", "craft/meat/lamb/cuts/", {
        "neck": "lamb-neck", "shoulder": "lamb-shoulder", "rack": "lamb-rack", "fillet": "lamb-fillet",
        "leg": "lamb-leg", "breast": "lamb-breast", "fore-shank": "lamb-shank", "hind-shank": "lamb-shank"},
        "shoulder"),
    "goat": ("Goat", "goat-cuts.svg", "craft/meat/goat/cuts/", {
        "neck": "goat-neck", "shoulder": "goat-shoulder", "saddle": "goat-saddle", "leg": "goat-leg",
        "ribs": "goat-ribs-breast", "fore-shank": "goat-shank", "hind-shank": "goat-shank"}, "leg"),
    "chicken": ("Chicken", "chicken-cuts.svg", "craft/meat/poultry/chicken/", {
        "breast": "chicken-breast", "tenderloin": "chicken-tenderloin", "thigh": "chicken-thigh",
        "drumstick": "chicken-drumstick", "wing": "chicken-wings", "feet": "../offal/chicken-feet"}, "thigh"),
}

SETS = [  # the compare pages: address, title, which cards
    ("meat", "Meat and offal", lambda c: c["group"] == "meat"),
    ("fish", "Fish", lambda c: c["group"] == "fish" and c["family"] == "finfish"),
    ("shellfish", "Shellfish", lambda c: c["family"] == "shellfish"),
    ("cured-fish", "Cured fish", lambda c: c["family"] == "cured"),
    ("sauces", "Sauces", lambda c: c["group"] == "components"),
]
BANDS = {"low": ("Low, 1–2", 1, 2), "mid": ("Middle, 3", 3, 3), "high": ("High, 4–5", 4, 5)}
ASKS = [  # the ready-made questions on the front page
    ("meat", {"flavour": "high", "forgiveness": "high"}, "Deep flavour, hard to ruin"),
    ("meat", {"tenderness": "high", "forgiveness": "low"}, "Tender, but watch the clock"),
    ("fish", {"firmness": "high", "forgiveness": "high"}, "Firm fish that waits for you"),
    ("sauces", {"acidity": "high"}, "Sauces that cut through fat"),
]
FACTS = [("where_to_buy", "At the counter"), ("yield_note", "What you get"), ("muscle", "The muscle"),
         ("region", "Where it is from"), ("origin", "Origin"), ("fat_percent", "Fat, per cent"), ("raw", "Raw"),
         ("holding", "Holding"), ("contains", "Contains")]
HOLDING = {"make-ahead": "make ahead", "to-order": "make to order", "holds-warm": "holds warm"}


def cap(s):
    return s[:1].upper() + s[1:]


def smart(s):
    """Curly quotes and dashes for text that comes straight from the front matter or a dek."""
    s = s.replace("*", "")                              # italics inside an all-italic line are only toggles
    out = markdown.markdown(s, extensions=["smarty"])
    return html.unescape(re.sub(r"<[^>]+>", "", out)).strip()


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


# ---------------------------------------------------------------- reading the cards

warnings = []
source = P.read_cards()
live = sorted(P.published(source))
titles_all = {str(m.get("id")): str(m.get("title")) for m, _ in source.values()}


def read_names(src, names):
    out = {}
    for k, v in (names.items() if isinstance(names, dict) else ()):
        k = "no" if k is False else str(k)              # YAML reads a bare `no:` as false
        if v is None:
            warnings.append(f'{src.name}: names has a stray "{k}"; put quotes round a value with a comma in it')
        elif v:
            out[k] = ", ".join(map(str, v)) if isinstance(v, list) else str(v)
    return out


cards, by_id, by_url = [], {}, {}
for src in live:
    meta, text = source[src]
    dst = P.out_path(src)
    url = posixpath.join(*dst.parent.parts, "" if dst.name == "index.md" else dst.stem, "")
    if url in by_url:
        sys.exit(f"ERROR: {src} and {by_url[url]['src']} both want the address {url}")
    ratings = meta.get("ratings")
    c = {
        "src": src, "url": url, "meta": meta, "text": text, "title": smart(str(meta["title"])), "type": meta["type"],
        "intro": dst.name == "index.md", "names": read_names(src, meta.get("names")),
        "ratings": {k: int(v) for k, v in ratings.items()} if isinstance(ratings, dict) else {},
        "family": str(meta.get("family") or ""), "down": set(), "photo": None, "dek": "", "subs": [],
    }
    cards.append(c)
    by_url[url] = c
    by_id[str(meta["id"])] = c

# chapters: the craft, the essays, then a group per published country
groups = [dict(key=k, title=t, line=d, folders=f, vol=1) for k, t, d, f in CRAFT]
groups.append(dict(key=WHY[0], title=WHY[1], line=WHY[2], folders=WHY[3], vol=2))
for country in sorted({P.country_of(c["src"]) for c in cards} - {None}):
    chapter = next(c for c in cards if c["src"].parent == country and c["intro"])
    groups.append(dict(key=P.strip(country.name), title=chapter["title"], line="", vol=2, chapter=chapter,
                       folders=[chapter["url"].rstrip("/")]))
for c in cards:
    hit = [(g, f) for g in groups for f in g["folders"] if (c["url"]).startswith(f + "/")]
    if not hit:
        sys.exit(f"ERROR: {c['src']} is in a folder that no chapter in build.py covers")
    g, folder = hit[0]
    c["group"], c["g"] = g["key"], g
    parent = c["url"].rstrip("/") if c["intro"] else posixpath.dirname(c["url"].rstrip("/"))
    subs = [s for s in parent[len(folder):].strip("/").split("/") if s and s != "dishes"]
    if len(g["folders"]) > 1 and folder.split("/")[-1] != g["key"]:
        subs = [folder.split("/")[-1]]
    if subs[:1] == ["game"]:
        subs = subs[:1] + [s for s in subs if s == "game-birds"]
    c["subs"] = [SUBS.get(s, P.pretty(s)) for s in subs]
order = {g["key"]: i for i, g in enumerate(groups)}
cards.sort(key=lambda c: order[c["group"]])
for g in groups:
    g["cards"] = [c for c in cards if c["group"] == g["key"]]
    g["url"] = f"contents/{g['key']}/"
    if g.get("chapter"):
        g["line"] = None                                # filled from the chapter's dek below
countries = [g for g in groups if g.get("chapter")]

# ---------------------------------------------------------------- pictures

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "assets").mkdir(parents=True)
(OUT / "img").mkdir()
images, drawing_paths = {}, {}


def picture(src, target):
    """Copy a card's picture. Photographs are resized and lose their metadata (place, camera, time)."""
    path = (src.parent / target).resolve()
    if not path.is_file():
        warnings.append(f"{src.name}: there is no picture {target}")
        return None
    if path not in images:
        if path.name.rsplit(".", 1)[0] in {n.rsplit(".", 1)[0] for n, *_ in images.values()}:
            sys.exit(f"ERROR: two pictures are called {path.name}")
        if path.suffix.lower() == ".svg":
            svg = re.sub(r"<metadata>.*?</metadata>", "", path.read_text(encoding="utf-8"), flags=re.S)
            vb = re.search(r'viewBox="([^"]+)"', svg)
            w, h = (float(x) for x in vb.group(1).split()[2:]) if vb else (1000, 700)
            name = path.name
            if name in {v[1] for v in CARCASSES.values()}:
                drawing_paths[name] = path              # drawn into the page itself, not linked
            else:
                (OUT / "img" / name).write_text(svg, encoding="utf-8", newline="\n")
        else:
            im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
            clean = Image.new("RGB", im.size)
            clean.paste(im)
            name = path.stem + ".jpg"
            for suffix, side, q in (("", 1200, 80), ("-s", 520, 78)):
                small = clean.copy()
                small.thumbnail((side, side), Image.LANCZOS)
                small.save(OUT / "img" / (path.stem + suffix + ".jpg"), quality=q, progressive=True)
                if not suffix:
                    w, h = small.size
        images[path] = (name, round(w), round(h))
    return images[path]


# ---------------------------------------------------------------- the text of a card
# Links are first written as ref:ADDRESS and turned into relative ones when a page is saved.

missing = collections.Counter()


def one_ref(c, ref, section):
    t = by_id.get(ref)
    if t is None:
        if ref not in titles_all:
            warnings.append(f"{c['src'].name}: no card has the id {ref}")
        missing[ref] += 1
        return f'<i class="soon">{esc(titles_all.get(ref, Path(ref).name.replace("-", " ")))}</i>'
    if t is not c:
        t["down"].add(c["url"])
    sec = f"#{slugify(section, '-')}" if section else ""
    label = esc(t["title"]) + (f", {esc(section)}" if section else "")
    return f'<a href="ref:{t["url"]}{sec}">{label}</a>'


def refs(c, text):
    def link(m):
        found, out, i = list(P.XREF_TOKEN.finditer(m.group(1))), [], 0
        while i < len(found):
            t = found[i]
            if t.group(1):
                section = None
                if i + 1 < len(found) and found[i + 1].group(2) \
                        and m.group(1)[t.end():found[i + 1].start()].strip() == ",":
                    section = found[i + 1].group(2)
                    i += 1
                out.append(one_ref(c, t.group(1), section))
            i += 1
        return '<span class="ref">' + ", ".join(out) + "</span>"
    return P.XREF.sub(link, text)


carcass_of = {v[1]: k for k, v in CARCASSES.items()}
for c in cards:
    body = P.normalize(c["text"][P.FRONT.match(c["text"]).end():])
    body = re.sub(r"^\s*# .+\n", "", body, count=1)
    m = re.match(r"\s*\*(?!\*)(.+?)\*[ \t]*\n", body)   # the italic line under the title
    if m:
        c["dek"], body = smart(m.group(1)), body[m.end():]
    if c["ratings"]:                                    # the opening table of dots is drawn from the front matter
        body = re.sub(r"\A\s*\| \| \|\n\|[-| ]+\|\n(?:\|[^\n]*[●○][^\n]*\|\n)+", "\n", body)

    def figure(m):
        alt, got = m.group(1), picture(c["src"], m.group(2))
        if not got:
            return ""
        name, w, h = got
        if name in carcass_of:
            return f"\n<!--carcass:{carcass_of[name]}-->\n"
        photo = name.endswith(".jpg")
        if photo and not c["photo"]:
            c["photo"] = name[:-4]
        return (f'\n<figure class="{"photo" if photo else "drawing"}"><img src="ref:img/{name}" alt="{esc(alt)}" '
                f'width="{w}" height="{h}" loading="lazy"><figcaption>{esc(alt)}</figcaption></figure>\n')

    body = refs(c, re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", figure, body))
    h = markdown.markdown(body, extensions=["tables", "attr_list", "md_in_html", "footnotes", "smarty", "admonition",
                                            "toc"], extension_configs={"toc": {"slugify": slugify}})
    h = re.sub(r"<p>\s*(<figure.*?</figure>|<!--carcass:\w+-->)\s*</p>", r"\1", h, flags=re.S)
    h = re.sub(r"<thead>\s*<tr>\s*(?:<th[^>]*></th>\s*)+</tr>\s*</thead>", "", h)
    if c["type"] == "assembly":                         # a dish card's bold labels are its headings
        h = re.sub(r"<p><strong>([^<]{3,60}?):?</strong>:?</p>",
                   lambda m: f'<h2 id="{slugify(html.unescape(m.group(1)), "-")}">{m.group(1)}</h2>', h)
    h = h.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    h = re.sub(r"[●○]{5}", lambda d: f'<span class="dots" role="img" aria-label="{d.group(0).count("●")} of 5">'
                                     f"{d.group(0)}</span>", h)
    c["html"] = h
    comps = [by_id[str(i)] for i in (c["meta"].get("components") or []) if str(i) in by_id]
    c["components"] = [t for t in comps if t is not c]
    for t in c["components"]:
        t["down"].add(c["url"])
for g in countries:
    g["line"] = g["chapter"]["dek"]


# An id left inside a longer remark: (→ the timings in `id`)
def loose(m):
    t = by_id.get(m.group(1))
    return f'<a href="ref:{t["url"]}">{esc(t["title"])}</a>' if t else m.group(0)


for c in cards:
    c["html"] = re.sub(r"<code>([\w/-]+/[\w/-]+)</code>", loose, c["html"])


def find_section(t, sec):
    """The real place in card t that a reference calls `sec`.

    Cards name a section by its short name: *Table A* for "Table A: the general rule", or by a
    bold phrase that opens a paragraph. In order: the exact heading, a heading that begins with
    the name, a bold phrase that begins with it, a heading that contains it.
    """
    ids = re.findall(r'<h[1-6] id="([^"]+)"', t["html"])
    if sec in ids or f'id="{sec}"' in t["html"]:
        return sec
    for i in ids:
        if i.startswith(sec + "-"):
            return i
    for b in re.finditer(r"<strong>(.+?)</strong>", t["html"]):
        if (slugify(plain(b.group(1)), "-") + "-").startswith(sec + "-"):
            t["html"] = f'{t["html"][:b.start()]}<strong id="{sec}">{t["html"][b.start() + 8:]}'
            return sec
    return next((i for i in ids if f"-{sec}-" in f"-{i}-"), None)


sections = {}
for c in cards:                                         # first settle every target, then rewrite the links
    for url, sec in re.findall(r'href="ref:([^"#]*)#([^"]+)"', c["html"]):
        if (url, sec) not in sections:
            sections[url, sec] = find_section(by_url[url], sec)
            if not sections[url, sec]:
                warnings.append(f"{c['src'].name}: {by_url[url]['src'].name} has no section called {sec}")
for c in cards:
    c["html"] = re.sub(r'href="ref:([^"#]*)#([^"]+)"', lambda m: f'href="ref:{m.group(1)}'
                       + (f'#{sections[m.group(1), m.group(2)]}"' if sections[m.group(1), m.group(2)] else '"'),
                       c["html"])
    c["toc"] = [(i, plain(t), int(n)) for n, i, t in
                re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', c["html"], flags=re.S)]


# ---------------------------------------------------------------- the carcass drawings

def carcass(key):
    label, name, folder, cuts, first = CARCASSES[key]
    path = drawing_paths.get(name)
    if not path:
        return None
    svg = path.read_text(encoding="utf-8")
    shapes = len(re.findall(r"<(?:path|text)\b", re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)))
    svg = re.sub(r"<metadata>.*?</metadata>|<style>.*?</style>|<title>.*?</title>|<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r'<rect[^>]*class="bg"[^>]*/>', "", svg)
    svg = re.sub(r' (?:xmlns:inkscape|inkscape:\w+)="[^"]*"', "", svg)
    start = None
    for layer, card in cuts.items():
        t = by_url.get(posixpath.normpath(folder + card) + "/")
        m = re.search(rf'<g id="layer-{layer}"[^>]*>.*?</g>(?=\s*(?:<g id="layer-|<a class="c"|</svg>))', svg, flags=re.S)
        if not t or not m:
            warnings.append(f"{name}: the region {layer} has no published card to open")
            continue
        inner = re.sub(r"^<g[^>]*>|</g>$", "", m.group(0))
        svg = svg.replace(m.group(0), f'<a class="c" href="ref:{t["url"]}" data-u="{t["url"]}" '
                                      f'aria-label="{esc(t["title"])}">{inner}</a>')
        if layer == first:
            start = t
    svg = re.sub(r'\bid="([\w-]+)"', rf'id="{key}-\1"', svg)
    svg = re.sub(r"url\(#([\w-]+)\)", rf"url(#{key}-\1)", svg)
    svg = re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>', rf'<svg viewBox="\1" role="group" aria-label="{label} cuts">',
                 svg[svg.index("<svg"):])
    if len(re.findall(r"<(?:path|text)\b", svg)) != shapes:
        sys.exit(f"ERROR: part of {name} was lost while making its regions pressable")
    return {"key": key, "label": label, "first": start, "svg": re.sub(r"\n\s*", "\n", svg).strip()}


beasts = {k: b for k in CARCASSES if (b := carcass(k)) and b["first"]}
for c in cards:
    c["html"] = re.sub(r"<!--carcass:(\w+)-->",
                       lambda m: f'<div class="carcass">{beasts[m.group(1)]["svg"]}</div>' if m.group(1) in beasts else "",
                       c["html"])

# ---------------------------------------------------------------- pieces of a page


def names_line(names, most=99):
    return ", ".join(f'<b>{LANG.get(k, k)}</b> <span{"" if k in NOT_ISO else f" lang={chr(34)}{k}{chr(34)}"}>'
                     f"{esc(v)}</span>" for k, v in list(names.items())[:most])


def rate(r):
    return '<div class="rate">' + "".join(
        f'<span>{cap(k)}</span><i class="r{v}" aria-hidden="true"></i><span>{v}</span>' for k, v in r.items()) + "</div>"


def a(c, inner=None, cls=""):
    return f'<a{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} href="ref:{c["url"]}">{inner or esc(c["title"])}</a>'


SEARCH = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
          'aria-hidden="true"><circle cx="8.5" cy="8.5" r="6"/><path d="M13 13l5 5"/></svg>')


def save(url, title, main, desc=TAGLINE, photo=None, absolute=False):
    """Write one page, turning ref:… into links that work from where the page sits."""
    full = NAME if not url else f"{title} | {NAME}"
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:url" content="{SITE}{url}">
{f'<meta property="og:image" content="{SITE}img/{photo}.jpg">' if photo else ""}
<link rel="canonical" href="{SITE}{url}">
<link rel="icon" href="ref:assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="ref:assets/fonts/gelasio-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="ref:assets/site.css">
<script src="ref:assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="name" href="ref:">{NAME}</a><nav aria-label="Main"><a href="ref:contents/">Contents</a><a class="mid" href="ref:compare/meat/">Compare</a><a class="mid" href="ref:contents/#traditions">Traditions</a></nav><button id="open-search" hidden>{SEARCH}<span>Search</span></button></header>
<main id="main">
{main}
</main>
<footer class="band"><div class="in"><p>Free, and for everyone.</p><p><a href="ref:contents/">Contents</a> · <a href="ref:compare/meat/">Compare</a> · <a href="ref:world/front/preface/">Preface</a> · <a href="ref:craft/front/how-to-read/">How to read this book</a> · <a href="ref:craft/appendices/temperature-tables/">Temperature tables</a></p></div></footer>
</body>
</html>
"""
    def rel(m):
        target, _, frag = m.group(1).partition("#")
        frag = "#" + frag if frag else ""
        if absolute:
            return f'="{SITE}{target}{frag}"'
        if target == url and frag:
            return f'="{frag}"'
        r = posixpath.relpath(target or ".", url or ".")
        return f'="{r + "/" if not target or target.endswith("/") else r}{frag}"'

    path = OUT / url / "index.html" if not url.endswith(".html") else OUT / url
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(re.sub(r'="ref:([^"]*)"', rel, page), encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- cards


def nearest(c):
    if not c["ratings"]:
        return []
    out = []
    for x in cards:
        if x is c or x["group"] != c["group"] or list(x["ratings"]) != list(c["ratings"]):
            continue
        diff = [(k, x["ratings"][k] - v) for k, v in c["ratings"].items() if x["ratings"][k] != v]
        say = ", ".join(f"{'more' if d > 0 else 'less'} {k}" + (f" ({x['ratings'][k]}, not {c['ratings'][k]})"
                        if abs(d) > 1 else "") for k, d in diff) or "the same on every rating"
        out.append((sum(d * d for _, d in diff), x["family"] != c["family"], x["title"], x, cap(say)))
    return [(x, say) for *_, x, say in sorted(out, key=lambda t: t[:3])[:4]]


def used_in(c):
    users = [u for u in cards if u["url"] in c["down"] and not u["intro"]]
    if not users:
        return "", 0
    parts = []
    for g in countries + [g for g in groups if g not in countries]:
        links = [a(u) for u in users if u["g"] is g]
        if links:
            parts.append(f'<h3>{esc(g["title"])}</h3><div class="many">{"".join(links[:18])}</div>' + (
                f'<details><summary>Show the other {len(links) - 18}</summary><div class="many">{"".join(links[18:])}'
                "</div></details>" if len(links) > 18 else ""))
    return (f'<div id="cards-that-use-it"><h2>Used in</h2><p>Every card that sends you here.</p>{"".join(parts)}</div>', len(users))


for c in cards:
    g, meta = c["g"], c["meta"]
    i = g["cards"].index(c)
    before, after = g["cards"][i - 1] if i else None, g["cards"][i + 1] if i + 1 < len(g["cards"]) else None
    used, n_used = used_in(c)
    near = nearest(c)
    lead = c["photo"] if c["type"] == "assembly" else None
    text = c["html"]
    if lead:                                            # the first photograph moves up beside the title
        text = re.sub(rf'<figure class="photo"><img src="ref:img/{re.escape(lead)}\.jpg".*?</figure>', "", text, count=1,
                      flags=re.S)
    facts = ""
    for key, label in FACTS:
        v = meta.get(key)
        if v and str(v).lower() != "none":
            v = ", ".join(map(str, v)) if isinstance(v, list) else HOLDING.get(str(v), str(v))
            facts += f"<div><dt>{label}</dt><dd>{esc(cap(smart(v)))}</dd></div>"
    toc = "".join(f'<a class="l{l}" href="#{i}">{esc(t)}</a>' for i, t, l in c["toc"])
    side = (f"<strong>On this card</strong>{toc}" if toc else "") + (
        f'<a href="#cards-that-use-it">Used in {n_used} {"cards" if n_used > 1 else "card"}</a>' if used else "")
    built = "".join(a(t) for t in c["components"])
    right = f'<img src="ref:img/{lead}.jpg" alt="{esc(c["title"])}, plated" width="1200" height="1200">' if lead \
        else rate(c["ratings"]) if c["ratings"] else ""
    near_html = ('<div class="near"><h2>Closest by rating</h2><p>The most similar numbers in the book. Compare the '
                 "cards before you swap one for the other.</p>" + "".join(
                     a(x, f'<strong>{esc(x["title"])}</strong><span>{esc(say)}</span>') for x, say in near)
                 + "</div>") if near else ""
    save(c["url"], c["title"], f"""<article>
<div class="band cardhead"><div class="in{' two' if right else ''}"><div>
<nav class="crumb" aria-label="Where this card sits"><a href="ref:{g['url']}">{esc(g['title'])}</a>{''.join(f'<span>{esc(s)}</span>' for s in c['subs'])}</nav>
<h1>{esc(c['title'])}</h1>
{f'<p class="dek">{esc(c["dek"])}</p>' if c['dek'] else ''}
{f'<p class="also">{names_line(c["names"])}</p>' if c['names'] else ''}
{f'<div class="built"><h2>Built from</h2><div>{built}</div></div>' if built else ''}
</div>{right}</div></div>
<div class="band cardbody"><div class="in">
{f'<dl class="facts">{facts}</dl>' if facts else ''}
<div class="cols">
{f'<aside class="side"><nav aria-label="On this card">{side}</nav></aside>' if side else ''}
<div class="text{' dish' if c['type'] == 'assembly' else ''}">
{text}
</div></div></div></div>
{f'<div class="band after"><div class="in{" two" if used and near_html else ""}">{used}{near_html}</div></div>' if used or near_html else ''}
</article>
<nav class="band turn" aria-label="Next and previous card"><span>{a(before, '← ' + esc(before['title'])) if before else ''}</span><span>{a(after, esc(after['title']) + ' →') if after else ''}</span></nav>""",
         c["dek"] or plain(c["html"])[:150], c["photo"])

# ---------------------------------------------------------------- contents


def volumes():
    out = ""
    for vol, anchor, title, line in (
            (1, "craft", "The craft", "Volume I. How to do each thing well."),
            (2, "traditions", "The traditions", "Volume II. Why cuisines differ, and how their dishes are put together.")):
        rows = "".join(f'<a class="row" href="ref:{g["url"]}"><strong>{esc(g["title"])}</strong><em>{len(g["cards"])}'
                       f'</em><span>{esc(g["line"])}</span></a>' for g in groups if g["vol"] == vol)
        out += f'<div id="{anchor}"><h2>{title}</h2><p>{line}</p>{rows}</div>'
    return f'<div class="in toc2">{out}</div>'


def item(c):
    if c is c["g"].get("chapter"):                      # its own line already stands at the top of the page
        parts = ", ".join(t for _, t, n in c["toc"] if n == 2)
        return a(c, f'<strong>The chapter on {esc(c["title"])}</strong><span>{esc(parts)}</span>', "start")
    img = f'<img src="ref:img/{c["photo"]}-s.jpg" alt="" loading="lazy" width="84" height="84">' if c["photo"] else ""
    return a(c, f'<strong>{esc(c["title"])}</strong><span>{esc(c["dek"])}</span>{img}', "start" if c["intro"] else "")


save("contents/", "Contents", f"""<div class="band pagehead"><div class="in"><h1>Contents</h1><p>{len(cards)} finished cards. New ones are added as they are signed off.</p></div></div>
<div class="band vols">{volumes()}</div>""", f"The {len(cards)} finished cards of {NAME}, chapter by chapter.")
for g in groups:
    subs = {}
    for c in g["cards"]:
        subs.setdefault(", ".join(c["subs"]), []).append(c)
    heads = [s for s in subs if s]
    jump = "".join(f'<a href="#{slugify(s, "-")}">{esc(s)}</a>' for s in heads)
    save(g["url"], g["title"], f"""<div class="band pagehead"><div class="in"><h1>{esc(g['title'])}</h1><p>{esc(g['line'])}</p>
{f'<nav class="jump scroll" aria-label="Sections">{jump}</nav>' if len(heads) > 1 else ''}</div></div>
<div class="band list"><div class="in">{''.join('<section>' + (f'<h2 id="{slugify(s, "-")}">{esc(s)}</h2>' if s else '') + '<div class="items">' + ''.join(item(c) for c in sorted(cs, key=lambda c: not c['intro'])) + '</div></section>' for s, cs in subs.items())}</div></div>""",
         f"{g['title']}: {g['line']}")

# ---------------------------------------------------------------- compare

chosen = {k: [c for c in cards if c["ratings"] and test(c)] for k, _, test in SETS}
for k, title, _ in SETS:
    rows = chosen[k]
    axes = list(collections.Counter(tuple(c["ratings"]) for c in rows).most_common(1)[0][0])
    main_axis = "forgiveness" if "forgiveness" in axes else axes[0]      # cured fish has no forgiveness
    rows = sorted((c for c in rows if list(c["ratings"]) == axes), key=lambda c: (-c["ratings"][main_axis], c["title"]))
    kinds = list(dict.fromkeys(c["subs"][0] for c in cards if c in rows)) if k in ("meat", "fish") else []
    options = "".join(f'<option value="{b}">{v[0]}</option>' for b, v in BANDS.items())
    filters = (f'<label>{"Animal" if k == "meat" else "Kind"}<select name="kind"><option value="">All</option>'
               + "".join(f"<option>{esc(x)}</option>" for x in kinds) + "</select></label>" if kinds else "") + "".join(
        f'<label>{cap(x)}<select name="{x}"><option value="">Any</option>{options}</select></label>' for x in axes)
    trs = ""
    for c in rows:
        kind = c["subs"][0] if kinds else ""
        small = ", ".join(x for x in (kind, "offal" if c["type"] == "offal" else c["family"] if k == "meat" else "") if x)
        trs += (f'<tr data-kind="{esc(kind)}"><th scope="row">{a(c)}{f"<small>{esc(small)}</small>" if small else ""}</th>'
                + "".join(f'<td class="v{c["ratings"][x]}">{c["ratings"][x]}</td>' for x in axes) + "</tr>")
    save(f"compare/{k}/", f"Compare {title.lower()}", f"""<div class="band pagehead"><div class="in"><h1>Compare</h1>
<nav class="tabs" aria-label="What to compare">{''.join(f'<a href="ref:compare/{j}/"{" aria-current={0}page{0}".format(chr(34)) if j == k else ""}>{t}</a>' for j, t, _ in SETS)}</nav>
<form class="filters" id="filters" hidden>{filters}</form></div></div>
<div class="band"><div class="in"><div class="count"><p id="n" aria-live="polite">All {len(rows)}</p><button class="more" id="clear" hidden>Clear filters</button></div>
<table class="grid" id="grid" data-sort="{main_axis}"><thead><tr><th scope="col" data-a="name">Card</th>{''.join(f'<th scope="col" data-a="{x}"{" aria-sort={0}descending{0}".format(chr(34)) if x == main_axis else ""}>{cap(x)}</th>' for x in axes)}</tr></thead><tbody>{trs}</tbody></table>
<p id="none" hidden>Nothing in the book has that combination. Loosen one of the filters.</p>
<p class="note">1 is little and 5 is much, never bad and good. {a(by_url['craft/front/rating-system/'], 'How the ratings are set')}.</p></div></div>""",
         f"{title} side by side, rated from 1 to 5 for {', '.join(axes[:-1])} and {axes[-1]}.")

# ---------------------------------------------------------------- the front page


def pick(c):
    return (f'<h2>{esc(c["title"])}</h2><p class="also">{names_line(c["names"], 4)}</p>{rate(c["ratings"])}'
            f'<p>{esc(c["dek"])}</p>{a(c, "How to cook it", "btn")}')


asks = ""
for k, want, title in ASKS:
    hits = [c for c in chosen[k] if all(BANDS[b][1] <= c["ratings"].get(x, 0) <= BANDS[b][2] for x, b in want.items())]
    if hits:
        asks += (f'<a href="ref:compare/{k}/?{esc("&".join(f"{x}={b}" for x, b in want.items()))}"><b>{len(hits)}</b>'
                 f'<strong>{title}</strong><span>{esc(", ".join(c["title"] for c in hits[:4]))}'
                 f'{" and more" if len(hits) > 4 else ""}</span></a>')
plates = [c for c in cards if c["photo"] and c["type"] == "assembly"]
where = [g["title"] for g in countries if any(c["g"] is g for c in plates)]
where = (", ".join(where[:-1]) + " and " + where[-1]) if 1 < len(where) < 4 else where[0] if len(where) == 1 else \
    f"{len(where)} traditions"
beef = beasts["beef"]
tabs = "".join(f'<a href="ref:{b["first"]["url"]}" data-a="{k}"{" aria-current={0}true{0}".format(chr(34)) if k == "beef" else ""}>'
               f'{b["label"]}</a>' for k, b in beasts.items())
save("", NAME, f"""<div class="band hero"><div class="in">
<div class="head"><div><h1>{NAME}</h1><p>{TAGLINE}</p></div><nav class="tabs" id="animals" aria-label="Animal">{tabs}</nav></div>
<div class="stage"><div class="beast" id="beast">{beef['svg'].replace('class="c" href="ref:' + beef['first']['url'], 'class="c on" href="ref:' + beef['first']['url'])}</div>
<div class="pick" id="pick" aria-live="polite">{pick(beef['first'])}</div></div>
</div></div>
<div class="band ask"><div class="in"><div><h2>Choose by how it behaves</h2><p>Meat, fish and sauces are rated from 1 to 5 on their own axes. A rating says how much of a quality there is, never how good it is.</p><a class="btn" href="ref:compare/meat/">Compare everything</a></div><div class="asks">{asks}</div></div></div>
<div class="band plates"><div class="in"><div class="bar"><h2>From the kitchens of {esc(where)}</h2><div class="arrows" hidden><button id="prev" aria-label="Previous dishes">←</button><button id="next" aria-label="Next dishes">→</button></div></div>
<div class="strip" id="strip" tabindex="0" role="group" aria-label="Photographed dishes">{''.join(a(c, f'<img src="ref:img/{c["photo"]}-s.jpg" alt="{esc(c["title"])}, plated" loading="lazy" width="520" height="520"><strong>{esc(c["title"])}</strong><span>{esc(cap(smart(str(c["meta"].get("region") or ""))))}</span>') for c in plates)}</div></div></div>
<div class="band vols">{volumes()}</div>""",
     f"{TAGLINE} A free cookbook on technique, ingredients and the world's cooking traditions.",
     plates[0]["photo"] if plates else None)

save("compare/", "Compare", '<div class="band"><div class="in"><h1>Compare</h1><p>'
     + ", ".join(f'<a href="ref:compare/{k}/">{t}</a>' for k, t, _ in SETS) + "</p></div></div>")
save("404.html", "Not found", '<div class="band pagehead"><div class="in"><h1>That page is not in the book</h1><p>It may '
     'have moved, or not be finished yet. Try the <a href="ref:contents/">contents</a> or the search.</p></div></div>'
     '<div class="band"></div>', absolute=True)

# ---------------------------------------------------------------- what the script reads, and the rest


def dump(name, rows):
    (OUT / "assets" / name).write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n",
                                       encoding="utf-8", newline="\n")


dump("index.json", [{k: v for k, v in {
    "u": c["url"], "t": c["title"], "d": c["dek"], "in": ", ".join([c["g"]["title"], *c["subs"]]),
    "n": {LANG.get(k, k): v for k, v in c["names"].items()}, "r": c["ratings"], "w": len(c["down"]),
    "intro": int(c["intro"])}.items() if v} for c in cards])
dump("text.json", [{"u": c["url"], "x": plain(re.sub(r"<svg.*?</svg>", " ", c["html"], flags=re.S))} for c in cards])
dump("carcasses.json", [{"key": k, "first": b["first"]["url"], "svg": b["svg"]} for k, b in beasts.items()])
for name in ("site.css", "site.js", "icon.svg"):
    shutil.copy2(HERE / name, OUT / "assets" / name)
shutil.copytree(HERE / "fonts", OUT / "assets" / "fonts")
(OUT / ".nojekyll").write_text("")
urls = ["", "contents/", *(g["url"] for g in groups), *(f"compare/{k}/" for k, *_ in SETS), *(c["url"] for c in cards)]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n",
                                 encoding="utf-8", newline="\n")

print(f"{len(cards)} of {len(source)} cards published, {len(urls)} pages, {len(images)} pictures")
print(f"{sum(missing.values())} references to cards that are not published yet are shown as plain text")
print("Countries: " + ", ".join(f"{g['title']} ({len(g['cards'])})" for g in countries))
for w in dict.fromkeys(warnings):
    print("  WARNING: " + w)

if "--serve" in sys.argv:
    import functools
    import http.server
    print("\nhttp://127.0.0.1:8000   (Ctrl+C to stop)")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    try:
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
    except KeyboardInterrupt:
        pass
