"""Assemble the published part of the Cook Bible into a MkDocs source tree.

What goes public is decided here, from the status in each card's front matter:

- Volume I, and the Volume II essays: a card is published when its status is "done".
- Volume II traditions: a country is published as a whole, and only when every
  card in its folder is "done". Until then none of its cards appear, not even the
  finished ones.

website/stage.py applies the same rule to decide what git gets to see.

The book itself never changes shape for the website:

- number prefixes are stripped from paths (01-methods -> methods); the order
  they set is kept in the generated nav
- a folder's 00- introduction becomes that folder's index page
- cross-references (-> `id`) and (-> `id`, *Section*) become real links; a
  reference to a card that is not published turns into plain text
- only images that published cards use are copied

Run from anywhere:  python website/prepare.py
"""
import re
import shutil
import sys
from pathlib import Path

import yaml

PUBLISH_STATUS = {"done"}          # add "canon" to publish signed-off cards too
VOLUMES = {                        # source folder -> (url folder, nav title)
    "vol1-the-craft": ("craft", "Volume I · The Craft"),
    "vol2-the-traditions": ("world", "Volume II · The Traditions"),
}
TRADITIONS = ("vol2-the-traditions", "02-traditions")   # country = two folders below this
IMAGE_EXT = {".svg", ".jpg", ".jpeg", ".png", ".webp", ".gif"}

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "_docs"
PREFIX = re.compile(r"^\d+-")
FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
# (→ `id`)  (→ `id`, *Section*)  (→ `a`, `b`)  (→ `a`; `b`, *Section*)  (→ `a`, → `b`)
XREF = re.compile(r"\(→ ((?:`[^`\n]+`|\*[^*\n]+\*|→|[,;]|[ \t])+)\)")
XREF_TOKEN = re.compile(r"`([^`\n]+)`|\*([^*\n]+)\*")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])([ \t]+)(\S.*)$")
MDLINK = re.compile(r"(\]\()([^)\s#]+)")


def strip(name: str) -> str:
    return PREFIX.sub("", name)


def pretty(name: str) -> str:
    return strip(name).replace("-", " ").capitalize()


def front(text: str) -> dict:
    m = FRONT.match(text)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        # A card with a stray colon in some field must still be filtered and titled
        # correctly, so fall back to the few plain fields the site needs.
        return {k: v.strip().strip("\"'")
                for k, v in re.findall(r"^(id|title|status|type):[ \t]*(.+)$", m.group(1), re.M)}


def read_cards() -> dict:
    """Every markdown card in both volumes: {path: (front matter, text)}."""
    cards = {}
    for vol in VOLUMES:
        for src in sorted((ROOT / vol).rglob("*.md")):
            text = src.read_text(encoding="utf-8")
            cards[src] = (front(text), text)
    return cards


def country_of(src: Path):
    """The country folder a card sits in, or None if it is not in a tradition chapter."""
    rel = src.relative_to(ROOT).parts
    if rel[:2] == TRADITIONS and len(rel) > 4:
        return ROOT.joinpath(*rel[:4])
    return None


def country_progress(cards: dict) -> dict:
    """{country folder: (cards in it, the chapter card if it is not done yet)}.

    A country goes live when its own chapter card (00-chapter.md) is done; from then
    on every card in the folder that is itself done is published with it.
    """
    progress = {}
    for src, (meta, _) in cards.items():
        country = country_of(src)
        if country is None:
            continue
        total, waiting = progress.setdefault(country, ([], []))
        total.append(src)
        if src.parent == country and src.name.startswith("00-") \
                and meta.get("status") not in PUBLISH_STATUS:
            waiting.append(src)
    return progress


def published(cards: dict) -> set:
    """The cards that go on the site, and into git."""
    held = {c for c, (_, waiting) in country_progress(cards).items() if waiting}
    return {
        src for src, (meta, _) in cards.items()
        if meta.get("status") in PUBLISH_STATUS and country_of(src) not in held
    }


def normalize(body: str) -> str:
    """Make a card written for pandoc read the same in Python-Markdown.

    - a list straight after a paragraph gets its blank line (pandoc, and so the
      printed book, runs such a list into the paragraph; MkDocs would too)
    - nested lists are re-indented to four spaces a level (pandoc accepts two or
      three, Python-Markdown flattens them)
    """
    out, stack, fence = [], [], None      # stack: [indent, content offset, shift]
    for raw in body.split("\n"):
        line = raw.expandtabs(4)
        marker = line.lstrip()[:3]
        if marker in ("```", "~~~"):
            fence = None if fence else marker
            out.append(raw)
            continue
        if fence or not line.strip():
            out.append(raw)
            continue
        m = LIST_ITEM.match(line)
        if m:
            n, mark, gap = len(m.group(1)), m.group(2), len(m.group(3))
            in_list = bool(stack)                    # a sibling item is not a new list
            deeper = bool(stack) and n >= stack[-1][1]   # starts inside the previous item
            while stack and n < stack[-1][1]:
                stack.pop()
            if not in_list and out and out[-1].strip() and not out[-1].lstrip().startswith(("#", ">", "|", "<")) \
                    and (mark in "-*+" or mark in ("1.", "1)")):
                out.append("")                       # a new list needs a blank line before it
            after_para = bool(out) and out[-1].strip() and not LIST_ITEM.match(out[-1]) \
                and out[-1].startswith("    ")        # text that belongs to the item above
            if (deeper or after_para) and out and out[-1].strip() and not LIST_ITEM.match(out[-1]) \
                    and (mark in "-*+" or mark in ("1.", "1)")):
                out.append("")                       # a list or item straight after a paragraph
            new = 4 * len(stack)
            stack.append([n, n + len(mark) + min(gap, 4), new - n])
            out.append(" " * new + mark + m.group(3) + m.group(4))
            continue
        lead = len(line) - len(line.lstrip())
        if stack and out and not out[-1].strip():
            while stack and lead < stack[-1][1]:     # a blank line then text: the list has ended
                stack.pop()
        if stack and lead >= stack[-1][1]:
            # text that belongs to an item (a second paragraph, say): Python-Markdown
            # wants it four spaces in per level, pandoc takes two
            line = " " * (4 * len(stack) + lead - stack[-1][1]) + line.lstrip()
        out.append(line if stack else raw)
    return "\n".join(out)


def referenced_images(src: Path, text: str) -> set:
    """Image files a card links to, as paths in the source tree."""
    found = set()
    for m in MDLINK.finditer(text):
        target = m.group(2)
        if re.match(r"^[a-z]+:|^/", target):
            continue
        path = (src.parent / target).resolve()
        if path.suffix.lower() in IMAGE_EXT and path.is_file():
            try:
                if path.relative_to(ROOT).parts[0] in VOLUMES:
                    found.add(path)
            except ValueError:
                pass
    return found


def out_path(src: Path) -> Path:
    vol = src.relative_to(ROOT).parts[0]
    rel = src.relative_to(ROOT / vol)
    parts = [strip(p) for p in rel.parts[:-1]]
    name = rel.name
    if name.endswith(".md"):
        name = "index.md" if name.startswith("00-") else strip(name)
    return Path(VOLUMES[vol][0], *parts, name)


def fix_path(m):
    """Relative links inside a card (images, mostly) follow the renamed folders."""
    target = m.group(2)
    if re.match(r"^[a-z]+:|^/", target):
        return m.group(0)
    parts = target.split("/")
    folders = [p if p in (".", "..") else strip(p) for p in parts[:-1]]
    last = parts[-1]
    if last.endswith(".md"):
        last = "index.md" if last.startswith("00-") else strip(last)
    return m.group(1) + "/".join(folders + [last])


def main() -> int:
    from markdown.extensions.toc import slugify

    cards = read_cards()
    all_ids = {str(meta["id"]) for meta, _ in cards.values() if meta.get("id")}
    live = published(cards)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    site, by_id, seen, images = {}, {}, {}, set()
    for src in sorted(live):
        meta, text = cards[src]
        dst = out_path(src)
        if dst in seen:
            print(f"ERROR: {src} and {seen[dst]} both map to {dst}", file=sys.stderr)
            return 1
        seen[dst] = src
        site[src] = (dst, meta, text)
        if meta.get("id"):
            by_id[str(meta["id"])] = dst
        images |= referenced_images(src, text)

    for img in sorted(images):
        dst = OUT / out_path(img)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img, dst)

    titles = {dst: str(meta.get("title") or dst.stem) for dst, meta, _ in site.values()}
    withheld, dead = {}, {}
    for src, (dst, meta, text) in site.items():
        def render(ref, section):
            target = by_id.get(ref)
            if target is None:
                (withheld if ref in all_ids else dead).setdefault(ref, set()).add(
                    src.relative_to(ROOT).as_posix())
                label = Path(ref).name.replace("-", " ")
                return f"*{label}*" + (f", *{section}*" if section else "")
            rel = Path(*[".."] * (len(dst.parts) - 1), target).as_posix()
            if section:
                return f"[{titles[target]}, *{section}*]({rel}#{slugify(section, '-')})"
            return f"[{titles[target]}]({rel})"

        def link(m):
            inner = m.group(1)
            found = list(XREF_TOKEN.finditer(inner))
            pieces, pos, i = [], 0, 0
            while i < len(found):
                t = found[i]
                pieces.append(inner[pos:t.start()])
                if t.group(1):
                    section, end = None, t.end()
                    if (i + 1 < len(found) and found[i + 1].group(2)
                            and inner[t.end():found[i + 1].start()].strip() == ","):
                        section, end = found[i + 1].group(2), found[i + 1].end()
                        i += 1
                    pieces.append(render(t.group(1), section))
                    pos = end
                else:
                    pieces.append(t.group(0))
                    pos = t.end()
                i += 1
            pieces.append(inner[pos:])
            return "(→ " + "".join(pieces) + ")"

        head = FRONT.match(text)
        cut = head.end() if head else 0
        body = normalize(text[cut:])
        out = OUT / dst
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text[:cut] + XREF.sub(link, MDLINK.sub(fix_path, body)), encoding="utf-8")


    (OUT / "index.md").write_text(HOME, encoding="utf-8")
    (OUT / "assets").mkdir(exist_ok=True)
    shutil.copy2(HERE / "book.css", OUT / "assets" / "book.css")
    if (HERE / "fonts").is_dir():
        shutil.copytree(HERE / "fonts", OUT / "assets" / "fonts")

    nav = [{"Home": "index.md"}] + [
        {title: build_nav(ROOT / vol, site)} for vol, (_, title) in VOLUMES.items()
    ]
    gen = {"INHERIT": "mkdocs.yml", "docs_dir": "_docs", "nav": nav}
    (HERE / "_gen.yml").write_text(yaml.safe_dump(gen, allow_unicode=True, sort_keys=False), encoding="utf-8")

    print(f"{len(site)} of {len(cards)} cards published, {len(images)} images, "
          f"{sum(len(v) for v in withheld.values())} references to unpublished cards left as plain text")
    for ref, where in sorted(dead.items()):
        print(f"  WARNING: no card has the id {ref}  <- {', '.join(sorted(where)[:3])}")
    return 0


def build_nav(folder: Path, site: dict) -> list:
    items = []
    # alphabetical, except that a preface always leads its folder
    for child in sorted(folder.iterdir(), key=lambda p: (p.stem != "preface", p.name)):
        if child.is_dir():
            sub = build_nav(child, site)
            if not sub:
                continue
            intro = next((c for c in sorted(child.glob("00-*.md")) if c in site), None)
            title = str(site[intro][1].get("title")) if intro else pretty(child.name)
            items.append({title: sub})
        elif child in site:
            dst, meta, _ = site[child]
            if dst.name == "index.md":
                items.insert(0, dst.as_posix())          # section index page comes first
            else:
                items.append({str(meta.get("title") or pretty(child.stem)): dst.as_posix()})
    return items


HOME = """---
title: The Cooking Bible
hide: [navigation, toc]
---

<div class="title-page" markdown>

# The Cooking Bible

*How to cook, and why the world cooks the way it does.*

[Volume I · The Craft](craft/front/preface.md){ .part-title }

Methods, flavour, every part of the animal, fish, ingredients and the components built from them.
{ .tp-sub }

[Volume II · The Traditions](world/front/preface.md){ .part-title }

Why cuisines differ, and how to assemble their dishes authentically.
{ .tp-sub }

Free, and for everyone.
{ .tp-foot }

</div>
"""

if __name__ == "__main__":
    sys.exit(main())
