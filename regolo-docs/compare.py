"""Compare the public, rendered site against a MkDocs 1 build of the same docs."""

import argparse
import json
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def inspect(root, path):
    doc = BeautifulSoup((root / path).read_text(), "html.parser")
    base = "/" + path.parent.as_posix().strip(".") + "/"
    if path.parent == Path("."):
        base = "/"

    def links(css, attr="href"):
        return [urljoin(base, item[attr]) for item in doc.select(css)]

    return {
        "title": doc.title.text,
        "description": doc.select_one("meta[name=description]")["content"],
        "head": links("link[href]"),
        "images": links("img[src]", "src"),
        "scripts": links("script[src]", "src"),
        "navigation": links("nav a[href]"),
        "content links": links("article a[href]"),
        "anchors": [item["id"] for item in doc.select("article [id]")],
        "text": doc.article.get_text(" ", strip=True).split(),
        "code": [item.text for item in doc.select("article pre")],
        "tabs": [label.text.strip() for label in doc.select(".tabbed-labels label")],
        "callouts": [item.get("class") for item in doc.select(".admonition")],
        "active page": links("a.md-nav__link--active"),
        "Matomo": [
            tag.text.strip() for tag in doc.select("script") if "matomo.js" in tag.text
        ],
    }


def search(root):
    data = json.loads((root / "search/search_index.json").read_text())
    return sorted((entry["location"], entry["title"]) for entry in data["docs"])


def compare(old, new):
    failures = []
    paths = {p.relative_to(old) for p in old.rglob("index.html")}
    if not paths or paths != {p.relative_to(new) for p in new.rglob("index.html")}:
        raise SystemExit("Page paths differ or baseline is empty")
    for path in sorted(paths):
        if (old / path).read_bytes() == (new / path).read_bytes():
            continue
        before, after = inspect(old, path), inspect(new, path)
        for key in before:
            if before[key] != after[key]:
                failures.append(f"{path} differs in {key}")
    if search(old) != search(new):
        failures.append("Search headings or URLs differ")
    for path in ["CNAME", "styles/extra.css", "js/open_in_new_tab.min.js"]:
        if (old / path).read_bytes() != (new / path).read_bytes():
            failures.append(f"{path} differs")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Matched {len(paths)} page paths and {len(search(new))} search entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path, nargs="?", default=Path("site"))
    args = parser.parse_args()
    compare(args.baseline, args.candidate)
