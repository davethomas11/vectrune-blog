import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as XML

from build import build, timestamp


class Publishing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for file in ("site.css", "render.vect"):
            shutil.copy(file, tmp.name)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        Path("posts").mkdir()
        Path("site.json").write_text(json.dumps(dict(
            title="Writing", description="Test", page_size=1, url="https://example.org/blog")))
        self.site = Path("_site")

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

    def test_release_and_removal(self):
        self.post("first", "2025-02-01")
        self.post("secret", "2024-01-01", "true")
        self.post("later", "2025-02-02T01:00:00+01:00")
        build(timestamp("2025-02-01T23:59:59Z"))
        for file in self.site.rglob("*"):
            if file.is_file():
                self.assertNotRegex(file.read_text(), "secret|later")
        build(timestamp("2025-02-02"))
        for section in ("", "category/notes", "tag/news"):
            archive = self.site / section
            self.assertIn("later &amp; more", (archive / "index.html").read_text())
            self.assertIn("first &amp; more", (archive / "page/2/index.html").read_text())
        page = (self.site / "posts/later/index.html").read_text()
        self.assertIn("https://example.org/blog/posts/later/", page)
        self.assertIn("<strong>hello</strong>", page)
        self.assertNotIn("<script>", page)
        self.assertIn("A &quot;quote&quot;", page)
        feed = XML.parse(self.site / "feed.xml")
        self.assertEqual(feed.findtext("channel/item/title"), "later & more")
        self.post("later", "2025-02-02", "true")
        build(timestamp("2025-02-03"))
        self.assertFalse((self.site / "posts/later").exists())
        self.assertFalse((self.site / "page/2").exists())
        self.assertNotIn("later", (self.site / "feed.xml").read_text())

    def test_invalid_build_preserves_previous_site(self):
        self.post("original", "2020-01-01")
        build(timestamp("2025-01-01"))
        for invalid in ["original", "../escape"]:
            self.post("invalid", "2020-01-01", slug=invalid)
            with self.assertRaises(ValueError):
                build(timestamp("2025-01-01"))
            self.assertTrue((self.site / "posts/original/index.html").exists())
