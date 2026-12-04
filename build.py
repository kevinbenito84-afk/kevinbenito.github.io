"""Build the site from markdown.
  posts/*.md       -> docs/posts/*.html      (blog posts, need a date)
  pages/*.md       -> docs/*.html            (About, Contact)
  swissvilla/*.md  -> docs/swiss-villa/*.html (Swiss Villa section with its own menu)
Run:  python build.py
"""
import re, shutil
from datetime import datetime
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT, STATIC = ROOT / "docs", ROOT / "static"

SITE_NAME = "Kevin Benito"
TAGLINE = "Faith and life at Swiss Villa"
VERSE_TEXT = ("For God so loved the world, that he gave his only begotten Son, "
              "that whosoever believeth in him should not perish, but have everlasting life.")
VERSE_REF = "John 3:16 (KJV)"
EMAIL = "kevin@swissvillallc.com"
COMPANY_URL = "https://www.swissvillallc.com"

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{root}style.css">
</head><body>
<header><a class="brand" href="{root}index.html"><span class="leaf">&#10086;</span> {site}</a><nav>{nav}</nav></header>
<main>{subnav}{body}</main>
<footer>
<div class="foot-brand">{site}</div>
<div>General Manager, Swiss Villa LLC &middot; Washington Boro, Pennsylvania</div>
<div><a href="mailto:{email}">{email}</a> &middot; <a href="{company}">swissvillallc.com</a></div>
<div class="small">&copy; {year} {site}</div>
</footer>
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
    meta.setdefault("label", meta["title"])
    meta["slug"], meta["body"] = path.stem, text
    return meta

def load(folder):
    d = ROOT / folder
    items = [parse(f) for f in d.glob("*.md")] if d.exists() else []
    return sorted(items, key=lambda p: (int(p.get("order", 99)), p["title"]))

def main():
    posts = load("posts")
    for p in posts:
        p["date"] = datetime.strptime(p.get("date", "1970-01-01"), "%Y-%m-%d")
    posts.sort(key=lambda p: p["date"], reverse=True)
    pages = load("pages")
    swiss = load("swissvilla")

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "posts").mkdir(parents=True)
    (OUT / "swiss-villa").mkdir()
    for f in STATIC.iterdir():
        shutil.copy(f, OUT / f.name)

    def nav(root, active):
        items = [("blog", "Blog", "index.html")]
        if swiss:
            items.append(("swiss", "Swiss Villa", "swiss-villa/index.html"))
        items += [(p["slug"], p["label"], f'{p["slug"]}.html') for p in pages]
        return "".join(
            f'<a href="{root}{href}"{" class=active" if key == active else ""}>{label}</a>'
            for key, label, href in items)

    def subnav(current):
        links = "".join(
            f'<a href="{"index" if p["slug"] == "index" else p["slug"]}.html"'
            f'{" class=active" if p["slug"] == current else ""}>{p["label"]}</a>' for p in swiss)
        return f'<div class="subnav"><span class="subtitle">Swiss Villa</span>{links}</div>'

    def write(path, title, body, root="", active="", sub=""):
        path.write_text(TEMPLATE.format(
            title=title, site=SITE_NAME, nav=nav(root, active), subnav=sub, body=body,
            root=root, year=datetime.now().year, email=EMAIL, company=COMPANY_URL), encoding="utf-8")

    for p in posts:
        body = (f'<article class="post"><h1>{p["title"]}</h1><p class="meta">{p["date"]:%B %d, %Y}</p>'
                f'{MD(p["body"])}</article><p><a href="../index.html">&larr; All posts</a></p>')
        write(OUT / "posts" / f'{p["slug"]}.html', f'{p["title"]} | {SITE_NAME}', body, "../", "blog")

    for p in swiss:
        write(OUT / "swiss-villa" / f'{p["slug"]}.html', f'{p["title"]} | {SITE_NAME}',
              f'<div class="sv">{MD(p["body"])}</div>', "../", "swiss", subnav(p["slug"]))

    for p in pages:
        write(OUT / f'{p["slug"]}.html', f'{p["title"]} | {SITE_NAME}',
              f'<div class="page">{MD(p["body"])}</div>', "", p["slug"])

    items = "".join(
        f'<li><a class="title" href="posts/{p["slug"]}.html">{p["title"]}</a>'
        f'<span class="meta">{p["date"]:%B %d, %Y}</span><p>{p.get("summary", "")}</p></li>' for p in posts)
    home = (
        f'<section class="hero"><h1>{SITE_NAME}</h1><p class="tag">{TAGLINE}</p>'
        f'<blockquote class="verse">&ldquo;{VERSE_TEXT}&rdquo;<cite>{VERSE_REF}</cite></blockquote>'
        f'<p class="hero-links"><a class="btn" href="about.html">About me</a>'
        f'<a class="btn ghost" href="swiss-villa/index.html">Swiss Villa &rarr;</a></p></section>'
        f'<a class="feature" href="swiss-villa/index.html"><span class="feature-ico">&#127806;</span>'
        f'<span><strong>From small family farms to your table</strong><br>'
        f'Explore Swiss Villa: grass-fed dairy, farm eggs, natural meats, baked goods and more.</span>'
        f'<span class="arrow">&rarr;</span></a>'
        f'<h2 class="section">Latest posts</h2><ul class="posts">{items}</ul>')
    write(OUT / "index.html", SITE_NAME, home, "", "blog")
    print(f"Built {len(posts)} posts, {len(pages)} pages and {len(swiss)} Swiss Villa pages into {OUT}")

if __name__ == "__main__":
    main()
