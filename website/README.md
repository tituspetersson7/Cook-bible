# Website

The site is built from `vol1-the-craft/` and `vol2-the-traditions/` as they are; nothing in the book changes shape for it.

## What gets published

Decided by the `status` in each card's front matter, in one place (`published()` in `prepare.py`):

- **Volume I and the Volume II essays:** a card goes public when it is `done`.
- **Volume II countries:** a country goes public when its **chapter card (`00-chapter.md`) is `done`**. From then on every dish in that folder that is itself `done` is published with it; dishes still marked `stub`, `draft` or `canon` stay on your laptop. While the chapter is not done, the whole country stays back, whatever its dishes say.

`done` cards only link to other `done` cards, so the published part has no dead links. A reference to something not published is shown as plain text. The build warns about any `(→ \`id\`)` that matches no card at all, which doubles as a sign-off check.

## Publishing a chapter

```
python website/stage.py --dry     # what is ready, and for each country what is still holding it back
python website/stage.py           # git add exactly that
```

Then commit and push in VS Code (never "Stage All"). Stubs, drafts, countries whose chapter is not done, BACKLOG, MANIFEST and the PDFs stay on the laptop. The build in CI applies the same rule, so even a stray commit of a draft would not reach the site.

## How it looks

`book.css` takes the palette and type from the printed book (`build/book.css`): paper `#FBF8F1`, ink `#201010`, accent `#903F30`, Gelasio. The fonts are in `fonts/` (SIL Open Font License, licence included), so the site loads nothing from Google or any other host. There is one colour scheme, as in print.

## Markdown differences

The print build uses pandoc; the site uses MkDocs (Python-Markdown). `prepare.py` smooths over the differences without touching the cards: a list straight after a paragraph gets its blank line, nested lists are re-indented, references with several ids (`(→ \`a\`, \`b\`)`) become several links, and `smarty` gives the curly quotes and dashes that pandoc's `+smart` gives in print.

## Files

- `prepare.py` selects the cards, copies them into `_docs/` with number prefixes stripped, makes each `00-` introduction its folder's index page, resolves cross-references, and writes the navigation to `_gen.yml` in the book's own order.
- `stage.py` stages the same selection for git.
- `mkdocs.yml`: theme features and extensions. `book.css` and `fonts/`: the look.
- `.github/workflows/deploy-site.yml` runs the build on every push to `main` and publishes it with GitHub Pages.

## Preview on the laptop

```
pip install -r website/requirements.txt
python website/prepare.py
mkdocs serve -f website/_gen.yml
```

Open http://127.0.0.1:8000. Run `prepare.py` again after editing cards. (On Windows, `py` works in place of `python` if `python` is not found.)
