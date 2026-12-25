#!/usr/bin/env python3
"""Regenerate sitemap.xml <lastmod> from each file's actual last git change date."""
import re, subprocess, pathlib, sys

SITE = "https://autobrainservice.app"
root = pathlib.Path(__file__).resolve().parent.parent
sitemap = root / "sitemap.xml"
text = sitemap.read_text()

def git_lastmod(rel):
    if rel in ("", "/"):
        rel = "index.html"
    p = rel.lstrip("/")
    out = subprocess.run(
        ["git", "log", "-1", "--format=%ad", "--date=short", "--", p],
        cwd=root, capture_output=True, text=True,
    ).stdout.strip()
    return out or "2026-11-27"

def repl(m):
    url = m.group(0)
    loc_m = re.search(r"<loc>([^<]+)</loc>", url)
    if not loc_m:
        return url
    loc = loc_m.group(1)
    rel = loc[len(SITE):] if loc.startswith(SITE) else ""
    date = git_lastmod(rel)
    url = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{date}</lastmod>", url)
    return url

new = re.sub(r"<url>.*?</url>", repl, text, flags=re.S)
sitemap.write_text(new)
print("done")
