# MyST Ebook

[MyST](https://mystmd.org/) builds this tutorial directly from the `myst.yml` in the repo root and the Jupyter Notebooks.

Sync the repository environment:

```bash
uv sync
```

Build the HTML and run the CI checks:

```bash
npx --yes mystmd build --html --ci
```

Preview locally:

```bash
npx --yes mystmd start
```

Build and preview the static pages:

```bash
npx --yes mystmd build --html

uv run python -m http.server 8000 --directory _build/html
```
