# Regolo Docs on MkDocs 2

This is a trial migration based on the patched Custom Models documentation. The full ZIP includes the registration, deployment timing, and scan scope updates. Extract it alongside the current checkout. The alternative Git patch applies to a checkout with all three documentation patches already present.

## Local preview

Run these commands inside the extracted regolo-docs directory. Python 3.12 was used for verification. Keep a separate environment because the MkDocs 2 prerelease requires a different HTTP client version.

```bash
python3 -m venv .venv-mkdocs2
source .venv-mkdocs2/bin/activate
python -m pip install -r requirements.txt
python build.py serve --port 8001
```

Open [Custom Models](http://127.0.0.1:8001/models/custom-models/). The preview watches docs, overrides, and project.yml. Stop it with Ctrl+C. Restart after changing Python code. The preview loads the existing analytics template and other external assets.

## Build and compare

```bash
python build.py build
python compare.py /path/to/previous/regolo-docs/site
```

Build the reference site separately with the old environment and the same Markdown. Both builds treat site/ as disposable output. The comparison checks page paths, titles, descriptions, headings and anchors, navigation, article text, code samples, tabs, callouts, assets, analytics markup, and search titles and destinations. It does not compare search ranking or external services.

## Editing

Keep editing Markdown under docs/. Add each new Markdown file to nav in project.yml. This file is read by build.py. The regular MkDocs 2 command skips the project's integration, so use the Python commands above.

MkDocs 2.0.dev6 handles file discovery, page URLs, Markdown conversion, and the static build. The local adapter supplies PyMdown extensions, YAML metadata, navigation, and the Material template context. It reuses the installed Material templates, icons, JavaScript, and CSS. It generates a compatible heading-level search index, sitemap and 404 page. No MkDocs 1 plugin runs. This adapter supports the options used by this project and does not provide general MkDocs 1 compatibility.

Keep the MkDocs and Material pins together. Re-run the comparison and browser checks before changing either dependency. The prerelease Python interfaces and Material templates can change independently.

## GitHub Pages

Preview and build do not push. For a future deployment from a Git checkout, the equivalent of the previous deployment command is a separate build followed by ghp-import. Confirm the remote, branch and generated CNAME first. The last line below publishes to the remote.

```bash
git remote get-url origin
git fetch origin gh-pages
python build.py build
cat site/CNAME
# Publish only when the output and remote are correct
ghp-import -n -b gh-pages -p site
```

Use the original checkout and its environment to return to the MkDocs 1 workflow. The migration ZIP can be discarded independently.

## Verification

The two builds matched across 30 Markdown pages and three existing static HTML pages. The comparison found the same 181 search headings and destinations. Chromium screenshots matched at 1400 × 880 and 390 × 880 on Home, Custom Models, Send Requests, and Completions and Chat with external requests blocked. Browser checks included tab switching, copy, search, theme switching, navigation, the mobile drawer, and live reload. A disposable local Git repository verified the gh-pages branch contents. No remote deployment or live analytics test was performed.
