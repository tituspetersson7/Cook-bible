# Website

The site is built from `vol1-the-craft/` and `vol2-the-traditions/` as they are; nothing in the book changes shape for it.

## What gets published

Decided by the `status` in each card's front matter, in one place (`published()` in `prepare.py`):

- **Volume I and the Volume II essays:** a card goes public when it is `done`.
- **Volume II countries:** a country goes public when its **chapter card (`00-chapter.md`) is `done`**. From then on every dish in that folder that is itself `done` is published with it; dishes still marked `stub`, `draft` or `canon` stay on your laptop. While the chapter is not done, the whole country stays back, whatever its dishes say.

A reference to something not published is shown as plain text. The build warns about any `(→ `id`)` that matches no card, any section name that matches nothing in its card, any missing picture, and any `names:` value that needs quotes, so its output doubles as a sign-off check.

## Publishing a chapter

```
python website/stage.py --dry     # what is ready, and for each country what is still holding it back
python website/stage.py           # git add exactly that, and take unfinished cards out of git
```

Then commit and push in VS Code (never "Stage All"). Stubs, drafts, countries whose chapter is not done, BACKLOG, MANIFEST and the PDFs stay on the laptop. The build in CI applies the same rule, so even a stray commit of a draft would not reach the site.

## How it looks

`site.css` takes paper `#FBF8F1`, ink `#201010`, brick `#903F30` and Gelasio from the printed book (`build/book.css`), and ochre and olive from the carcass drawings. Dark mode follows the reader's own setting. The fonts are in `fonts/` (SIL Open Font License, licence included), so the site loads nothing from any other host.

## How it works

`build.py` writes one plain HTML page per card, at the address its folder gives it (`01-methods/03-roast.md` is `craft/methods/roast/`). The pages read without any script. `site.js` adds the search, the front page carcass, the compare filters, link previews, and steps that can be ticked off.

Some of what a page shows is worked out, not written in the card:

- **Used in** lists every card that links to this one, so cards themselves go on linking upstream only.
- **Built from** is the `components:` list of a dish card.
- **Closest by rating** is the smallest difference in `ratings:` within the same family of ratings.
- **At the counter, What you get** and the other facts come from `where_to_buy:`, `yield_note:`, `muscle:`, `raw:`, `holding:` and `contains:`.
- **Section links** may use a heading's short name: *Table A* finds "Table A: the general rule".

A new country needs nothing here: it appears once its chapter card is `done`. Two things are lists in `build.py` that need a line when they change: a new top-level folder in Volume I (`CRAFT`), and a new region on a carcass drawing (`CARCASSES`).

Photographs are resized and lose their metadata on the site. The originals in the repository keep theirs, so remove the location from a photo before committing it.

## Files

- `prepare.py`: which cards are published, and how their Markdown is read.
- `build.py`: builds the site into `_site/`.
- `stage.py`: stages the same selection for git.
- `site.css`, `site.js`, `icon.svg`, `fonts/`: the look and the extras.
- `.github/workflows/deploy-site.yml` (in the root) runs the build on every push to `main` and publishes it with GitHub Pages.

## Preview on the laptop

```
pip install -r website/requirements.txt
python website/build.py --serve
```

Open http://127.0.0.1:8000. Run it again after editing cards. (On Windows, `py` works in place of `python` if `python` is not found.)
