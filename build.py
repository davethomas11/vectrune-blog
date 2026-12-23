"""Filesystem and parser host for render.vect. Run from the package root."""
import json
import os
import re
import subprocess
import tempfile
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as XML

import yaml
from markdown_it import MarkdownIt

markdown = MarkdownIt("commonmark", {"html": False})
UTC = timezone.utc


def slug(value):
    if not isinstance(value, str) or not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", value):
        raise ValueError(f"expected a lowercase slug, got {value!r}")
    return value


def timestamp(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        return datetime.combine(value, datetime.min.time(), UTC)
    if isinstance(value, str):
        if len(value) == 10:
            return timestamp(date.fromisoformat(value))
        value = datetime.fromisoformat(value)
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise ValueError("use a date or timestamp with timezone")
    return value.astimezone(UTC)


def read_post(path, now):
    raw = path.read_text(encoding="utf-8")
    header, separator, body = raw[4:].partition("\n---\n")
    if not raw.startswith("---\n") or not separator:
        raise ValueError("missing front matter delimiters")
    data = yaml.safe_load(header)
    if not isinstance(data, dict) or type(data.get("draft")) is not bool:
        raise ValueError("set draft to true or false")
    if data["draft"]:
        return None
    when = timestamp(data["date"])
    if when > now:
        return None
    for key in ("title", "description"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"missing {key}")
    tags = data.get("tags", [])
    if not isinstance(tags, list):
        raise ValueError("tags must be a list")
    return dict(slug=slug(data["slug"]), title=data["title"], description=data["description"],
                category=slug(data["category"]), tags=list(dict.fromkeys(map(slug, tags))),
                when=when, body=markdown.render(body))


def generate(folder, config, posts):
    url = config["url"].rstrip("/") + "/"
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("url must be an absolute site URL")
    root = escape(parsed.path)
    size = config["page_size"]
    if type(size) is not int or size < 1:
        raise ValueError("page_size must be a positive integer")
    pages = []
    groups = {"": []}
    rss = XML.Element("rss", version="2.0")
    channel = XML.SubElement(rss, "channel")
    for key in ("title", "description"):
        XML.SubElement(channel, key).text = config[key]
    XML.SubElement(channel, "link").text = url

    def page(path, title, description, **fields):
        output = folder / path / "index.html"
        output.parent.mkdir(parents=True, exist_ok=True)
        pages.append(dict(title=escape(title), description=escape(description),
                          canonical=escape(url + path), output=str(output), **fields))

    for post in posts:
        path = "posts/" + post["slug"] + "/"
        links = []
        categories = ["category/" + post["category"] + "/"]
        categories.extend("tag/" + tag + "/" for tag in post["tags"])
        for group in categories:
            kind, name, _ = group.split("/")
            label = "#" + name if kind == "tag" else name
            links.append(f"<a href='{root}{group}'>{label}</a>")
        card = dict(title=escape(post["title"]), description=escape(post["description"]),
                    url=root + path, date=post["when"].date().isoformat(), links=" · ".join(links))
        page(path, post["title"], post["description"], single=True, post=dict(card, body=post["body"]))
        for group in [""] + categories:
            groups.setdefault(group, []).append(card)
        item = XML.SubElement(channel, "item")
        for key in ("title", "description"):
            XML.SubElement(item, key).text = post[key]
        for key in ("link", "guid"):
            XML.SubElement(item, key).text = url + path
        XML.SubElement(item, "pubDate").text = format_datetime(post["when"], usegmt=True)

    def listing(group, number):
        return group if number == 1 else f"{group}page/{number}/"

    for group, cards in groups.items():
        title = group.rstrip("/").replace("/", " · ").capitalize() or "Latest posts"
        for start in range(0, max(1, len(cards)), size):
            number = start // size + 1
            nav = ""
            if start:
                nav += f"<a href='{root}{listing(group, number-1)}'>Newer</a>"
            if start + size < len(cards):
                nav += f"<a href='{root}{listing(group, number+1)}'>Older</a>"
            heading = title if number == 1 else f"{title} · Page {number}"
            page(listing(group, number), heading, config["description"], single=False,
                 posts=cards[start:start+size], navigation=nav)

    XML.ElementTree(rss).write(folder / "feed.xml", encoding="utf-8", xml_declaration=True)
    payload = dict(title=escape(config["title"]), root=root, pages=pages,
                   css=Path("site.css").read_text(encoding="utf-8"))
    subprocess.run([os.getenv("VECTRUNE", "vectrune"), "render.vect"],
                   input=json.dumps(payload, ensure_ascii=False) + "\n", encoding="utf-8", check=True)
    for entry in pages:
        if not Path(entry["output"]).stat().st_size:
            raise ValueError("empty page")


def build(now=None):
    now = now or datetime.now(UTC)
    config = json.loads(Path("site.json").read_text(encoding="utf-8"))
    posts = {}
    for path in sorted(Path("posts").glob("*.md")):
        try:
            post = read_post(path, now)
            if post:
                if post["slug"] in posts:
                    raise ValueError("duplicate published slug")
                posts[post["slug"]] = post
        except (ValueError, KeyError, yaml.YAMLError) as error:
            raise ValueError(f"{path}: {error}") from error
    output = Path("_site")
    if output.exists() and not (output / ".blog-build").is_file():
        raise ValueError("refusing to replace unmanaged _site")
    with tempfile.TemporaryDirectory(dir=".") as temp:
        folder = Path(temp) / "next"
        folder.mkdir()
        generate(folder, config, sorted(posts.values(), key=lambda p: p["when"], reverse=True))
        (folder / ".blog-build").touch()
        previous = Path(temp) / "previous"
        if output.exists():
            output.rename(previous)
        try:
            folder.rename(output)
        except OSError:
            if previous.exists():
                previous.rename(output)
            raise


if __name__ == "__main__":
    build()
