# Vectrune blog

Write in the offline Rune-Web editor or any text editor. Keep one Markdown
file per post in `posts/`. The website consists of HTML and RSS files.
No database, server process or browser JavaScript is required for readers.

## Write offline

With Vectrune 0.4.1 or later, run this once from the repository root.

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

The editor, generator, settings and theme are all Vectrune source.
The native CLI handles Markdown, YAML, dates and filesystem access.
Build with a CLI containing the 0.4.1 document APIs.

```sh
vectrune build.vect
```

Until 0.4.1 ships, use `../rune/target/debug/vectrune build.vect`
from the add-on checkout after building the updated compiler.
Serve the generated directory with any static HTTP server. For example,
`python3 -m http.server 8000 --bind 127.0.0.1 --directory _site`
is an optional preview command.

Set title, description, absolute URL, posts_dir, output, style and a
positive integer page_size in [site.rune](site.rune). Edit @Style/journal
to change the design. Preview the sample layout with
`vectrune site.rune -o html > theme.html`. Run the builder again for the
actual article pages, category and tag archives, RSS and JSON index.

The output folder belongs to the generator. Each successful build replaces
its contents, including stale files. Leave the .vectrune-output marker
in the local build folder. If migrating from the early Python builder,
move its _site aside once. Never publish source or drafts. Use a private
source repository for unpublished writing.

## Mount in another static site

Run the host build first. Copy build.vect and site.rune beside the host's
output directory. Rename the script if necessary. Configure @Site in
site.rune using [the teaching site example](docs/teaching-site.md).
Set output to a dedicated subdirectory such as `_site/blog`, and URL
to the corresponding public URL including any hosting prefix. The blog
owns only its subtree. Link to its index using BlogLink or a normal anchor.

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

The generated feed at `feed.xml` includes all published summaries.
The `posts.json` array contains title, description, date and a root-relative
URL for each published post in newest-first order. Pass that array to
BlogList from a host app, or use the URL and title for a navigation menu.
An optional @Site as_of timestamp overrides the clock for testing. Remove
it for live builds.

## Reuse and test

From a sibling app run `vectrune deps install ../vectrune-blog` and import
`"pkg:vectrune-blog/vectrune-blog.rune"` before your sections. See
[the usage guide](docs/usage.rune) for BlogLink, BlogList, BlogCard, BlogByline and BlogPreview.
The old sample REST endpoint has been removed.

```sh
vectrune test tests/smoke.test.rune
python3 -m unittest discover -s tests
vectrune docs/usage.rune -o html > usage.html
# After generating desk.html and usage.html, with Playwright and Chrome installed
python3 tests/browser.py
```
