# Mount under the Vectrune teaching site

This example leaves the existing homepage and locale routes in place.
From the Vectrune source checkout, build the host and then the add-on.
Use a fresh working directory for the two add-on files if the host already
has a site.rune. Paths resolve beside the script.

```sh
python3 teaching_website/build_site.py --binary target/debug/vectrune --output _site
cp ../vectrune-blog/build.vect build-blog.vect
cp ../vectrune-blog/site.rune site.rune
```

Replace only the @Site section in the copied site.rune. Keep the @Style
section or substitute the host's own Rune-Web style and set its name below.

```rune
@Site
title = Vectrune journal
description = Notes from the Vectrune project.
url = https://vectrune.com/blog/
home_url = /
home_label = Vectrune
output = _site/blog
posts_dir = ../vectrune-blog/posts
page_size = 6
style = journal
```

Run `target/debug/vectrune build-blog.vect` before deploying the combined
_site. Repeat after each host build. For a host under /project/, use
https://example.org/project/blog/ and home_url = /project/ with the
same output directory. The host serves _site under /project/.

Add a regular link to /blog/ in the host navigation. Keep the blog outside
the host's dynamic page router. A Rune-Web host using the package can import
`"pkg:vectrune-blog/vectrune-blog.rune"` and render the following component.

```rune
BlogLink url="/blog/" label="Blog"
```

Use the host's localized label and prefix as appropriate. This example
mounts one shared blog. Host navigation, locale bundles, search indexes
and sitemaps remain under the host's control. Blog pages provide canonical
URLs, an RSS link and a home link. Host builds can consume /blog/posts.json
for teasers. BlogList expects the decoded array as its posts prop.
