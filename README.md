# Vectrune blog

Write in the offline Rune-Web editor or any text editor. Keep one Markdown
file per post in `posts/`. The website consists of HTML and RSS files.
No database, server process or browser JavaScript is required for readers.

## Write offline

With Vectrune 0.4.0, run this once from the repository root.

```sh
vectrune editor/editor.rune -o html > desk.html
```

Open **desk.html** directly in your browser. New post starts a draft.
Change the template date and slug. Save locally keeps **one** draft in
browser storage, which can be cleared or unavailable for local files.
Download .md and move the file to `posts/` to make it part of the blog.
Opening a file never overwrites it. Replace the old copy when updating a post.
The reading preview handles headings and quotes. Use the build for exact
CommonMark formatting. Keep the editor and draft sources private.

## Build and preview

Use Python 3.11+ with Vectrune on PATH (or set VECTRUNE to its absolute path).
Install the parsers once. Subsequent builds run offline.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Visit http://127.0.0.1:8000/ with the sample configuration. Set the title,
description, URL and positive page_size in [site.json](site.json). The URL
determines canonical and RSS links and the hosting path. For a subdirectory
URL, serve the output under the same prefix. Rebuild after changes.

**Deploy only the contents of _site/** and remove stale files on the host.
The builder replaces that entire directory. Keep hand-written files elsewhere.
The scaffold's GitHub Pages workflow publishes the usage guide only.
A public source repository exposes drafts even when the website excludes them.

## Post format

See [welcome.md](posts/welcome.md). Put YAML between two lines containing
`---`, followed by CommonMark. Quote text containing YAML punctuation.
Use text for title and description, lowercase hyphenated identifiers for
slug and category, and an optional YAML list of such identifiers for tags.
The slug determines the permanent path `/posts/<slug>/`. Raw HTML is escaped.

Set `draft: true` to exclude a post. Publishing requires `draft: false`
and a date at or before build time. Dates like `2026-01-01` mean midnight UTC.
For scheduling use an offset, e.g. `2027-04-05T09:00:00-07:00`.
Run the build and redeploy at or after that time. No timer runs on the site.

The Python host reads files, parses YAML and CommonMark, selects posts,
groups archives and writes RSS 2.0. [render.vect](render.vect) renders pages
with [site.css](site.css). The homepage, category and tag archives show newest
posts first. The feed at `/feed.xml` includes all published summaries.

## Reuse and test

From a sibling app run `vectrune deps install ../vectrune-blog` and import
`"pkg:vectrune-blog/vectrune-blog.rune"` before your sections. See
[the usage guide](docs/usage.rune) for BlogCard, BlogByline and BlogPreview.
The old sample REST endpoint has been removed.

```sh
vectrune test tests/smoke.test.rune
.venv/bin/python -m unittest discover -s tests
vectrune docs/usage.rune -o html > usage.html
# After generating desk.html, with Playwright and Chrome installed
python3 tests/browser.py
```
