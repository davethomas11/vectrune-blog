import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as XML


def build(instant):
    source = Path("site.rune")
    base = source.read_text().split("@Site")[0]
    source.write_text(base + f"""@Site
title = Writing
description = Test
page_size = 1
url = https://example.org/blog
home_url = /
posts_dir = posts
output = _site/blog
style = journal
as_of = {instant}
""")
    result = subprocess.run([os.getenv("VECTRUNE", "vectrune"), "build.vect"],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr)


class Publishing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for file in ("site.rune", "build.vect"):
            shutil.copy(file, tmp.name)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        Path("posts").mkdir()
        theme = Path("site.rune")
        theme.write_text("#!RUNE\n@Style/journal" + theme.read_text().split("@Style/journal")[1])
        self.site = Path("_site/blog")
        self.site.parent.mkdir()
        self.host = self.site.parent / "index.html"
        self.host.write_text("host site")

    def test_empty_mount(self):
        build("2025-02-01")
        self.assertEqual(self.host.read_text(), "host site")
        self.assertEqual(json.loads((self.site / "posts.json").read_text()), [])
        html = (self.site / "index.html").read_text()
        self.assertIn("href='/blog/feed.xml'", html)
        self.assertIn("href='/'", html)
        self.assertIn("max-width: 42rem", html)

    def post(self, name, date, draft="false", slug=None):
        Path(f"posts/{name}.md").write_text(f"""---
title: '{name} & more'
slug: {slug or name}
date: {date}
draft: {draft}
category: notes
tags: [news]
description: 'A "quote"'
---
**hello** <script>bad()</script>
""")

    def test_quoted_false_is_not_publish_consent(self):
        self.post("hidden", "2025-01-01", '"false"')
        with self.assertRaisesRegex(ValueError, "draft must"):
            build("2025-02-01")
        self.assertFalse(self.site.exists())

    def test_release_and_removal(self):
        self.post("first", "2025-02-01")
        self.post("secret", "2024-01-01", "true")
        self.post("later", "2025-02-02T01:00:00+01:00")
        build("2025-02-01T23:59:59Z")
        for file in self.site.rglob("*"):
            if file.is_file():
                self.assertNotRegex(file.read_text(), "secret|later")
        build("2025-02-02")
        for section in ("", "category/notes", "tag/news"):
            archive = self.site / section
            self.assertIn("later &amp; more", (archive / "index.html").read_text())
            self.assertIn("first &amp; more", (archive / "page/2/index.html").read_text())
        page = (self.site / "posts/later/index.html").read_text()
        self.assertIn("https://example.org/blog/posts/later/", page)
        self.assertIn("<strong>hello</strong>", page)
        self.assertNotIn("<script>", page)
        self.assertIn("A &quot;quote&quot;", page)
        cards = json.loads((self.site / "posts.json").read_text())
        self.assertEqual([c["url"] for c in cards], ["/blog/posts/later/", "/blog/posts/first/"])
        self.assertEqual(self.host.read_text(), "host site")
        feed = XML.parse(self.site / "feed.xml")
        self.assertEqual(feed.findtext("channel/item/title"), "later & more")
        self.post("later", "2025-02-02", "true")
        build("2025-02-03")
        self.assertFalse((self.site / "posts/later").exists())
        self.assertFalse((self.site / "page/2").exists())
        self.assertNotIn("later", (self.site / "feed.xml").read_text())

    def test_invalid_build_preserves_previous_site(self):
        self.post("original", "2020-01-01")
        build("2025-01-01")
        for invalid in ["original", "../escape"]:
            self.post("invalid", "2020-01-01", slug=invalid)
            with self.assertRaises(ValueError):
                build("2025-01-01")
            self.assertTrue((self.site / "posts/original/index.html").exists())

    def test_video_and_earlier_writing(self):
        Path("posts/demo.md").write_text("""---
title: Video post
slug: video-post
date: 2025-02-01
draft: false
category: notes
tags: [video]
description: Has a video
video: /blog/media/demo.mp4
video_caption: Walkthrough clip
---
Body text.
""")
        Path("posts/yt.md").write_text("""---
title: YouTube post
slug: yt-post
date: 2025-02-02
draft: false
category: notes
description: Embedded YouTube
video: https://youtu.be/dQw4w9WgXcQ
---
Body text.
""")
        source = Path("site.rune")
        base = source.read_text().split("@Site")[0]
        source.write_text(base + """@Site
title = Writing
description = Test
page_size = 6
url = https://example.org/blog
home_url = /
posts_dir = posts
output = _site/blog
style = journal
as_of = 2025-03-01
earlier_writing = [{"title": "Old Post", "url": "https://medium.com/@test/old-post", "date": "2017-06-24", "source": "Medium"}]
""")
        result = subprocess.run([os.getenv("VECTRUNE", "vectrune"), "build.vect"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        demo_html = (self.site / "posts/video-post/index.html").read_text()
        self.assertIn("<video controls playsinline preload='metadata' src='/blog/media/demo.mp4'></video>", demo_html)
        self.assertIn("<figcaption>Walkthrough clip</figcaption>", demo_html)
        yt_html = (self.site / "posts/yt-post/index.html").read_text()
        self.assertIn("https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ", yt_html)
        index_html = (self.site / "index.html").read_text()
        self.assertIn("Earlier writing", index_html)
        self.assertIn("https://medium.com/@test/old-post", index_html)
        self.assertIn("2017-06-24 · Medium", index_html)

    def test_seo_metadata_and_sitemap(self):
        self.post("seo", "2025-02-01")
        source = Path("site.rune")
        base = source.read_text().split("@Site")[0]
        source.write_text(base + """@Site
title = Writing
description = Test
page_size = 6
url = https://example.org/blog
home_url = /
posts_dir = posts
output = _site/blog
style = journal
as_of = 2025-03-01
author = Dave Thomas
og_image = https://example.org/og.png
""")
        result = subprocess.run([os.getenv("VECTRUNE", "vectrune"), "build.vect"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        post_html = (self.site / "posts/seo/index.html").read_text()
        self.assertIn("<meta property='og:type' content='article'>", post_html)
        self.assertIn("<meta property='og:image' content='https://example.org/og.png'>", post_html)
        self.assertIn("<meta name='twitter:card' content='summary_large_image'>", post_html)
        self.assertIn("<meta property='article:published_time' content='2025-02-01'>", post_html)
        self.assertIn("application/ld+json", post_html)
        self.assertIn('"@type":"BlogPosting"', post_html)
        self.assertIn('"name":"Dave Thomas"', post_html)
        sitemap = XML.parse(self.site / "sitemap.xml")
        locs = [el.text for el in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertIn("https://example.org/blog/", locs)
        self.assertIn("https://example.org/blog/posts/seo/", locs)
