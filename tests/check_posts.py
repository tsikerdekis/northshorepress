"""Validates every Jekyll post's front matter, and checks the Bloomstead tile is really in the built page.

WHY THIS EXISTS: `alt: Bloomstead game icon: a small garden with a windmill` is INVALID YAML - an unquoted scalar
cannot contain ": ". GitHub Pages accepts the build, Jekyll silently drops the post, and the only symptom is a
missing portfolio tile. That cost an hour of looking at caches and build status.

  python tests/check_posts.py

Run before pushing a site change.
"""
from __future__ import annotations

import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "_posts")

# The tile the owner asked for: Bloomstead must appear in the portfolio and point at its own subdomain.
LIVE_URL = "https://northshorepress.co/"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        failures.append(msg)


def main() -> int:
    try:
        import yaml
    except ImportError:
        print("ERROR: pyyaml is required (pip install pyyaml)")
        return 2

    print("== every post's front matter is valid YAML (a colon inside an unquoted value drops the post silently)")
    posts = sorted(f for f in os.listdir(POSTS) if f.endswith((".markdown", ".md")))
    check(bool(posts), "there are posts to check (%d)" % len(posts))
    ids: dict[int, str] = {}
    for name in posts:
        with open(os.path.join(POSTS, name), encoding="utf8") as f:
            text = f.read()
        parts = text.split("---")
        if len(parts) < 3:
            check(False, "%s has no front matter block" % name)
            continue
        try:
            meta = yaml.safe_load(parts[1])
        except Exception as e:                                        # noqa: BLE001
            check(False, "%s front matter is invalid YAML: %s" % (name, str(e).replace("\n", " ")[:120]))
            continue
        check(isinstance(meta, dict), "%s front matter parses to a mapping" % name)
        if not isinstance(meta, dict):
            continue
        # duplicate modal ids make two tiles open the same dialog
        mid = meta.get("modal-id")
        if mid is not None:
            if mid in ids:
                check(False, "%s reuses modal-id %s (also %s)" % (name, mid, ids[mid]))
            ids[mid] = name
        for field in ("img", "external_url"):
            check(bool(meta.get(field)), "%s has %s" % (name, field))

    print("\n== the live home page shows the Bloomstead tile, linked to its subdomain")
    try:
        req = urllib.request.Request(LIVE_URL + "?v=" + str(os.getpid()),
                                     headers={"User-Agent": UA, "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf8", "replace")
        check("bloomstead.northshorepress.co" in html, "the home page links to bloomstead.northshorepress.co")
        check("/img/portfolio/bloomstead" in html or "bloomstead.png" in html, "the Bloomstead tile image is referenced")
    except Exception as e:                                            # noqa: BLE001
        check(False, "could not read %s: %s" % (LIVE_URL, e))

    print("\nRESULT: %s (%d failure%s)" % ("PASS" if not failures else "FAIL", len(failures),
                                          "" if len(failures) == 1 else "s"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
