KEVIN BENITO BLOG

HOW IT WORKS
- Posts are markdown (.md) files in the "posts" folder.
- Pages (About, Contact) are .md files in the "pages" folder.
- build.py turns them into web pages. On GitHub this happens automatically
  every time you commit (see .github/workflows/pages.yml).

ADD A POST (from any computer, on github.com)
1. Open the "posts" folder in the repository.
2. Click Add file > Create new file. Name it like my-post.md
3. Start the file with these lines, then write below them:
   ---
   title: My post title
   date: 2026-12-05
   summary: One-line teaser
   ---
4. Click Commit changes. The site updates in a minute or two.

EDIT A PAGE
Open pages/about.md on GitHub, click the pencil icon, edit, and commit.

PREVIEW ON YOUR OWN PC (optional)
Double-click build.bat. It builds the site into "docs" and opens it.
Needs Python installed (python.org).

CHANGE THE LOOK
Blog name: SITE_NAME in build.py. Colors and fonts: static/style.css.
