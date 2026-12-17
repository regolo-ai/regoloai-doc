"""MkDocs 2.0.dev6 build with Regolo's Material presentation layer."""

import argparse
import gzip
import itertools
import json
import os
import posixpath
import shutil
import tempfile
from html import escape
from pathlib import Path
from types import SimpleNamespace as Node
from urllib.parse import urljoin

import jinja2
import markdown
import material
import mkdocs
import yaml
from bs4 import BeautifulSoup
from material.extensions import emoji

THEME = Path(material.__file__).parent / "templates"


def toc(items):
    return [
        Node(
            title=i["name"],
            url="#" + i["id"],
            level=i["level"],
            children=toc(i["children"]),
        )
        for i in items
    ]


def search_entries(page):
    """Produce heading-level documents for the Material search worker."""
    soup = BeautifulSoup(page.content, "html.parser")
    for tag in soup.select("script,style,[data-search-exclude]"):
        tag.decompose()
    title, location, words = page.title, page.url, []
    for node in soup.find_all(string=True):
        heading = node.find_parent(["h1", "h2", "h3", "h4", "h5", "h6"])
        if heading:
            if node is not heading.find(string=True):
                continue
            if heading.name != "h1" or words:
                yield {"location": location, "title": title, "text": " ".join(words)}
            title, words = heading.decode_contents().strip(), []
            location = (
                page.url if heading.name == "h1" else page.url + "#" + heading["id"]
            )
        elif node.strip():
            words.append(escape(node.strip()))
    yield {"location": location, "title": title, "text": " ".join(words)}


class RegoloDocs(mkdocs.MkDocs):
    def __init__(self, source):
        self.config = yaml.safe_load(Path("project.yml").read_text())
        self.config.update(
            mdx_configs={}, plugins={"material/search": Node(config=Node(enabled=True))}
        )
        self.metadata = {}
        self.pages = {}
        self.search = []
        super().__init__(source)
        self.theme = jinja2.Environment(
            loader=jinja2.FileSystemLoader([self.config["theme"]["custom_dir"], THEME]),
            trim_blocks=False,
            lstrip_blocks=False,
        )
        # Prevent Jinja from caching the homepage URL for constant asset paths.
        self.theme.filters.update(
            url=jinja2.pass_context(lambda ctx, path: self.url(path)),
            script_tag=self.script_tag,
        )

    def init_env(self, input_dir):
        # MkDocs 2 calls base.html with its page context. Render Material
        # in a separate environment so its own base.html remains untouched.
        env = jinja2.Environment(
            loader=jinja2.DictLoader({"base.html": "{{ render(page) }}"})
        )
        env.globals["render"] = self.render
        return env

    def init_md(self):
        extensions = [
            "toc",
            "tables",
            "footnotes",
            "mkdocs.extensions.relative_urls",
            "pymdownx.emoji",
            "pymdownx.highlight",
        ]
        options = {
            "pymdownx.emoji": {
                "emoji_index": emoji.twemoji,
                "emoji_generator": emoji.to_svg,
            }
        }
        for item in self.config["markdown_extensions"]:
            if isinstance(item, dict):
                extensions.extend(item)
                options.update(item)
            else:
                extensions.append(item)
        return markdown.Markdown(extensions=extensions, extension_configs=options)

    def load_nav(self, config, site):
        def tree(items):
            for entry in items:
                ((title, value),) = entry.items()
                if isinstance(value, list):
                    yield Node(title=title, children=list(tree(value)))
                elif value.startswith(("https://", "http://")):
                    yield Node(title=title, url=value, active=False)
                else:
                    source = site.lookup_by_path(value)
                    if source is None or value in self.pages:
                        raise ValueError(
                            f"Unknown or duplicate navigation path: {value}"
                        )
                    page = Node(
                        title=title,
                        url=source.url.lstrip("/"),
                        active=False,
                        is_homepage=source.url == "/",
                        meta={},
                    )
                    self.pages[value] = page
                    yield page

        items = list(tree(self.config["nav"]))
        missing = {p.path.as_posix() for p in site.pages} - self.pages.keys()
        if missing:
            raise ValueError(f"Pages missing from navigation: {missing}")
        pages = list(self.pages.values())
        for left, right in itertools.pairwise(pages):
            left.next_page, right.previous_page = right, left
        return Node(items=items, homepage=self.pages["index.md"])

    def url(self, path):
        if str(path).startswith(("https://", "http://", "#", "/")):
            return path
        if self.root == "/":
            return "/" + path
        relative = posixpath.normpath(posixpath.join(self.root, path))
        return (
            relative + "/"
            if relative != "." and (not path or path.endswith("/"))
            else relative
        )

    def script_tag(self, path):
        return f'<script src="{escape(self.url(path))}"></script>'

    def mark_active(self, page):
        def mark(items):
            for item in items:
                if hasattr(item, "children"):
                    mark(item.children)
                    item.active = any(child.active for child in item.children)
                else:
                    item.active = item is page

        mark(self.nav.items)

    def render(self, source):
        key = source.path.as_posix()
        page = self.pages[key]
        self.mark_active(page)
        page.content = source.html
        page.meta = self.metadata[key]
        page.toc = toc(self.md.toc_tokens)
        page.canonical_url = urljoin(
            self.config["site_url"].rstrip("/") + "/", page.url
        )
        self.root = posixpath.relpath("/", source.url)
        self.search.extend(search_entries(page))
        return self.template("main.html", page)

    def template(self, name, page):
        return self.theme.get_template(name).render(
            config=self.config,
            nav=self.nav,
            page=page,
            base_url=self.root,
            mkdocs_version=mkdocs.__version__,
        )

    def generate(self, source, output):
        for key in self.pages:
            file = source / key
            text = file.read_text()
            self.metadata[key] = {}
            if text.startswith("---\n"):
                _, header, body = text.split("---\n", 2)
                self.metadata[key] = yaml.safe_load(header) or {}
                file.write_text(body)
        self.build(source, output)
        shutil.copytree(THEME / "assets", output / "assets", dirs_exist_ok=True)
        self.mark_active(None)
        self.root = "/"
        (output / "404.html").write_text(
            self.template("404.html", Node(meta={}, toc=[]))
        )
        search = {
            "lang": ["en"],
            "separator": r"[\s\-]+",
            "pipeline": ["stopWordFilter"],
            "fields": {
                "title": {"boost": 1000},
                "text": {"boost": 1},
                "tags": {"boost": 1000000},
            },
        }
        (output / "search").mkdir(exist_ok=True)
        (output / "search/search_index.json").write_text(
            json.dumps({"config": search, "docs": self.search})
        )
        urls = "".join(
            f"<url><loc>{escape(p.canonical_url)}</loc></url>"
            for p in self.pages.values()
        )
        sitemap = f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'.encode()
        (output / "sitemap.xml").write_bytes(sitemap)
        (output / "sitemap.xml.gz").write_bytes(gzip.compress(sitemap, mtime=0))


def build():
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        source = Path(tmp) / "docs"
        output = Path(tmp) / "site"
        shutil.copytree("docs", source)
        RegoloDocs(source).generate(source, output)
        dest = Path("site")
        if dest.exists():
            if dest.is_symlink() or not (dest / "index.html").is_file():
                raise RuntimeError(
                    "Expected site/ to be a generated documentation directory"
                )
            dest.rename(Path(tmp) / "previous")
        try:
            output.rename(dest)
        except OSError:
            if (Path(tmp) / "previous").exists():
                (Path(tmp) / "previous").rename(dest)
            raise


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    args = argparse.ArgumentParser()
    args.add_argument("command", choices=["serve", "build"])
    args.add_argument("--port", type=int, default=8000)
    opts = args.parse_args()
    build()
    if opts.command == "serve":
        from livereload import Server

        def rebuild():
            try:
                build()
            except Exception as error:
                print(f"Build failed, keeping the previous preview: {error}")

        server = Server()
        for path in ("docs", "project.yml", "overrides"):
            server.watch(path, rebuild)
        server.serve(root="site", host="127.0.0.1", port=opts.port)
