"""What of the Cook Bible is published, and how its cards are read.

website/build.py (the site) and website/stage.py (git) both import from here, so
the site and the repository always follow the same rule:

- Volume I, and the Volume II essays: a card is published when its status is "done".
- Volume II traditions: a country goes live when its own chapter card (00-chapter.md)
  is done; from then on every dish in the folder that is itself done goes with it.

Nothing in the book changes shape for the website: number prefixes are stripped from
the addresses (01-methods -> methods), and a folder's 00- introduction becomes that
folder's own page.
"""
import re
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
      printed book, runs such a list into the paragraph; so would Python-Markdown)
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
