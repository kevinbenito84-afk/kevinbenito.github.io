"""Build the blog: posts/*.md and pages/*.md -> docs/*.html
Run:  python build.py
Posts start with:
---
title: My first post
date: 2026-12-03
summary: One-line teaser (optional)
---
"""
import re, shutil
from datetime import datetime
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT, STATIC = ROOT / "docs", ROOT / "static"
SITE_NAME = "Kevin Benito"
TAGLINE = "Faith, Python projects, and life at Swiss Villa"

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{root}style.css">
</head><body>
<header><a class="brand" href="{root}index.html">{site}</a><nav>{nav}</nav></header>
<main>{body}</main>
<footer><div>&copy; {year} {site}</div><div><a href="mailto:kevin@swissvillallc.com">kevin@swissvillallc.com</a> &middot; <a href="https://www.swissvillallc.com">swissvillallc.com</a></div></footer>
</body></html>"""

MD = lambda t: markdown.markdown(t, extensions=["extra", "sane_lists", "smarty"])

def parse(path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    meta.setdefault("title", path.stem.replace("-", " ").title())
    meta["slug"], meta["body"] = path.stem, text
    return meta

def main():
    posts = [parse(f) for f in (ROOT / "posts").glob("*.md")]
    for p in posts:
        p["date"] = datetime.strptime(p.get("date", "1970-01-01"), "%Y-%m-%d")
    posts.sort(key=lambda p: p["date"], reverse=True)
    pages = sorted((parse(f) for f in (ROOT / "pages").glob("*.md")), key=lambda p: int(p.get("order", 99)))

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "posts").mkdir(parents=True)
    for f in STATIC.iterdir():
        shutil.copy(f, OUT / f.name)

    def nav(root):
        links = [f'<a href="{root}index.html">Blog</a>'] + [f'<a href="{root}{p["slug"]}.html">{p["title"]}</a>' for p in pages]
        return "".join(links)

    def write(path, title, body, root=""):
        path.write_text(TEMPLATE.format(title=title, site=SITE_NAME, nav=nav(root), body=body,
                                        root=root, year=datetime.now().year), encoding="utf-8")

    for p in posts:
        body = (f'<article><h1>{p["title"]}</h1><p class="meta">{p["date"]:%B %d, %Y}</p>{MD(p["body"])}</article>'
                '<p><a href="../index.html">&larr; All posts</a></p>')
        write(OUT / "posts" / f'{p["slug"]}.html', f'{p["title"]} | {SITE_NAME}', body, "../")

    items = "".join(
        f'<li><a class="title" href="posts/{p["slug"]}.html">{p["title"]}</a>'
        f'<span class="meta">{p["date"]:%B %d, %Y}</span><p>{p.get("summary","")}</p></li>' for p in posts)
    write(OUT / "index.html", SITE_NAME, f'<section class="hero"><h1>{SITE_NAME}</h1><p class="tag">{TAGLINE}</p><p class="hero-links"><a class="btn" href="about.html">About me</a><a class="btn ghost" href="https://www.swissvillallc.com">Swiss Villa LLC</a></p></section><h2 class="section">Latest posts</h2><ul class="posts">{items}</ul>')

    for p in pages:
        write(OUT / f'{p["slug"]}.html', f'{p["title"]} | {SITE_NAME}', MD(p["body"]))
    print(f"Built {len(posts)} posts and {len(pages)} pages into {OUT}")

if __name__ == "__main__":
    main()
