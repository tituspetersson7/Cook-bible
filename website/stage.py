"""Stage exactly what is ready to publish for git, and nothing else.

    python website/stage.py         stage it (git add), then commit in VS Code as usual
    python website/stage.py --dry   only show what would be staged

The rule is the one in prepare.py: done cards, and a country only once its chapter card
is done. The images those cards use and the website files go along.
Everything else (stubs, drafts, countries whose chapter is not done, BACKLOG, MANIFEST, the PDFs)
stays on the laptop.
"""
import subprocess
import sys

from prepare import HERE, PUBLISH_STATUS, ROOT, country_progress, published, read_cards, referenced_images

BOOK = ["vol1-the-craft", "vol2-the-traditions", "BACKLOG.md", "MANIFEST.md"]
ALWAYS = [
    ".gitignore",
    ".github/workflows/deploy-site.yml",
    "website/prepare.py",
    "website/stage.py",
    "website/build.py",
    "website/site.css",
    "website/site.js",
    "website/icon.svg",
    "website/requirements.txt",
    "website/README.md",
]


def main() -> int:
    cards = read_cards()
    live = published(cards)
    files = set(live)
    for src in live:
        files |= referenced_images(src, cards[src][1])
    files |= {ROOT / p for p in ALWAYS if (ROOT / p).exists()}
    files |= {p for p in (HERE / "fonts").glob("*") if p.is_file()}
    rel = sorted(p.relative_to(ROOT).as_posix() for p in files)

    print(f"{len(live)} of {len(cards)} cards are ready; {len(rel)} files in total.\n")
    print("Countries:")
    for country, (total, waiting) in sorted(country_progress(cards).items()):
        name = country.name.split("-", 1)[1]
        ready = sum(1 for p in total if cards[p][0].get("status") in PUBLISH_STATUS)
        if waiting:
            print(f"  {name:26} held back: chapter card not done ({ready} of {len(total)} cards are done)")
        else:
            print(f"  {name:26} published ({ready} of {len(total)} cards done)")
    if "--dry" in sys.argv:
        return 0

    probe = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=ROOT,
                           capture_output=True, text=True)
    if probe.returncode:
        print("\nThis folder is not a git repository yet. In VS Code: Source Control, "
              "Initialize Repository, then run this again.")
        return 1
    stdin = ("\0".join(rel) + "\0").encode("utf-8")
    subprocess.run(["git", "add", "--pathspec-from-file=-", "--pathspec-file-nul"],
                   cwd=ROOT, input=stdin, check=True)
    # anything in the book that git tracks but is not ready goes back to being on the laptop only
    tracked = subprocess.run(["git", "ls-files", "-z", *BOOK], cwd=ROOT, capture_output=True, check=True).stdout
    private = sorted(set(filter(None, tracked.decode("utf-8").split("\0"))) - set(rel))
    if private:
        subprocess.run(["git", "rm", "-q", "--cached", "--pathspec-from-file=-", "--pathspec-file-nul"], cwd=ROOT,
                       input=("\0".join(private) + "\0").encode("utf-8"), check=True)
        print(f"\n{len(private)} unfinished files taken out of git (they stay in this folder).")
    # files the website no longer has, and Python's own cache, leave the repository too
    subprocess.run(["git", "add", "-u", "--", "website"], cwd=ROOT, check=True)
    subprocess.run(["git", "rm", "-r", "-q", "--cached", "--ignore-unmatch", "website/__pycache__"],
                   cwd=ROOT, check=True)
    print("\nStaged. Review in Source Control, commit, push. Do not use 'Stage All'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
