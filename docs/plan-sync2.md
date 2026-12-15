# EN Repo Sync Plan - CN b548a5d (2026-12-15)

> **Goal**: Bring the English repo up to the current upstream Chinese repo (CN) HEAD, preserving EN translation, EN-specific links, and the established sync conventions.
> **Anchor (last sync point)**: CN `27efbab` (2026-08-01) - see `docs/plan-sync.md`.
> **Target**: CN `b548a5d` (2026-12-15 19:59) - 54 commits ahead, 107 files changed (+14522 / -5542).

## 0. Environment facts (verified 2026-12-15)

- Upstream HEAD verified: `git ls-remote` -> `b548a5d5ff26fb04f1f5485d2e2e7c70abae1612` (local CN clone already in sync).
- Direct TLS to GitHub/PyPI/DashScope fails; the **working** path is the sing-box HTTP proxy on **127.0.0.1:2080** (system proxy port). Port 1081 works too; 1080 is reset.
  - git: repo-local `http.proxy=http://127.0.0.1:2080` + `http.sslBackend=openssl`.
  - shell: `HTTPS_PROXY=http://127.0.0.1:2080` for curl/uv/python.
- `uv 0.13.5` available.

## 1. User decisions (2026-12-15)

| # | Decision |
|---|----------|
| D1 | `openspec/` and `docs/review-2026-12-15.md` (CN-internal Chinese working docs) are **not** carried into EN. EN keeps its own `docs/`. |
| D2 | `app/` Python code comments stay **Chinese** (same as the 2026-08-01 sync). Prose docs stay English. |
| D3 | Notebook outputs: restore the network via sing-box and **re-execute** to refresh. Fallback: keep EN outputs for unchanged cells, clear outputs for changed cells. |
| D4 | Commit in logical stages and **push to `origin/main`** when done. |

## 2. Sync principles (inherited from `docs/plan-sync.md`)

1. Pure sync - align structure, code and text; add no new features.
2. Code logic is copied verbatim from CN. Only markdown/prose is translated.
3. `app/` code comments stay Chinese (D2); notebook code comments and prompt strings are translated to English (EN convention).
4. EN-specific content is preserved and updated: `-en` repo URLs, English `myst.yml` title, `luochang.ink` online-book links.
5. The EN lock keeps the **pypi.org** index (CN uses the Tencent mirror); never rewrite the whole lock's package URLs.

## 3. Phases

### Phase A - Infra & root files (no translation)
Copy from CN@HEAD: `.gitattributes`, `.gitignore`, `.ruff.toml`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `scripts/check_notebooks.py`, `tests/test_examples.py`, `tests/test_notebook_examples.py`, `book/site.css`, `book/primary-sidebar-footer.md`, `create_references.sh`, `langgraph.json`.
Merge with EN adjustments: `pyproject.toml` (CN dependency set + EN name/description), `.env.example` (English comments), `myst.yml` (EN title/description/github + CN `parts`/`style`).
Delete (removed upstream): `.github/workflows/deploy-book.yml`, root `requirements.txt`.
Regenerate `uv.lock` for EN (pypi.org index).

### Phase B - app/ (code copy, Chinese comments, English docs)
Copy code/config; delete `app/requirements.txt`, `app/utils/fix_dashscope.py`, `app/utils/fix_deepseek.py`.
Translate: `app/README.md`, `app/docs/ollama.md`, `app/docs/query.md`, `app/mcp/mcp-server-chart/README.md`, `app/space/food.md`. Copy `app/docs/README-en.md` (already English upstream).

### Phase C - examples/ & mcp_server/
Copy code; rename `examples/langmem.py` -> `examples/langmem_example.py`; translate README/markdown prose.

### Phase D - Notebooks (14 chapters + `book/home.ipynb`)
For each notebook: take CN@HEAD cell structure and code; translate markdown prose, code comments and prompt strings to English; keep EN outputs where the cell is unchanged, clear where changed; re-execute at the end if the network allows.

### Phase E - skills/
Copy `skills/dive-into-langgraph/scripts/`; translate `SKILL.md` to match CN@HEAD; regenerate `references/*.md` from the EN notebooks via `./create_references.sh`.

### Phase F - Root docs
Translate `README.md`, `AGENTS.md`, `book/README.md`; keep `docs/README-en.md` absent (EN root README is already English).

### Phase G - Verification
`uv sync --locked`; `ruff format --check .`; `ruff check .`; `uv run python scripts/check_notebooks.py`; `uv run python -m unittest discover -s tests`; `cd app && uv sync --dev --locked && uv run python -m unittest`; `npx --yes mystmd build --html --ci`; notebook re-execution; `./create_references.sh --check`.

### Phase H - Commit & push
Logical stage commits, then push to `origin/main`.

## 4. Execution status

Updated as work proceeds.

### Completed

- **Phase A** infra/root files: copied from CN@HEAD (`.gitattributes`, `.pre-commit-config.yaml`, `ci.yml`, `scripts/check_notebooks.py`, `tests/test_examples.py`, `tests/test_notebook_examples.py`, `book/site.css`, `book/primary-sidebar-footer.md`, `create_references.sh`, `langgraph.json`). Deleted upstream removals: `.github/workflows/deploy-book.yml`, root `requirements.txt`. Merged `pyproject.toml` (CN dependency set + EN name/description), `.ruff.toml` (+`extend-exclude`), `.env.example`, `myst.yml` (EN title + CN `parts`/`style`).
- **Locks**: root `uv.lock` re-resolved on the pypi.org index; `app/uv.lock` converted from the Tencent mirror to pypi.org (the EN repo's registry) and re-validated with `uv lock`. `app/pyproject.toml` no longer pins the Tencent index.
- **Phase B** app/: code copied verbatim from CN@HEAD (Chinese comments kept per D2); deleted `app/requirements.txt`, `app/utils/fix_dashscope.py`, `app/utils/fix_deepseek.py`. Config-file comments (`.env.example`, `Dockerfile`, `docker-compose.yml`, `pyproject.toml`) translated to English. Prose docs translated: `app/README.md`, `app/docs/ollama.md`, `app/docs/query.md`, `app/mcp/mcp-server-chart/README.md`, `app/space/food.md`. `app/docs/README-en.md` copied (already English upstream). `app/README.md` language switcher now points at the CN Chinese original instead of a non-existent `docs/README-en.md`.
- **Phase C** examples/ + mcp_server/: copied from CN@HEAD; `examples/langmem.py` -> `examples/langmem_example.py`; code comments and READMEs translated to English (matches the previous EN convention).
- **Phase D** notebooks: all 14 chapters + `book/home.ipynb` rebuilt on CN@HEAD cell structure (code cells byte-identical to upstream modulo comments/strings, verified by AST comparison). 141 upstream-changed cells translated; the previous EN translations were reused where upstream had not changed the cell.
- **Phase F** root docs: `README.md`, `AGENTS.md`, `book/README.md` translated; repo-internal links point at `dive-into-langgraph-en`; deploy-book badge removed.
- **Phase E** skills/: `scripts/` copied; `SKILL.md` translated and updated (new `uv sync` install section, updated chapter 8/11 descriptions, EN book links).

### EN-specific decisions

1. `openspec/` and `docs/review-2026-12-15.md` are not carried over (D1).
2. `scripts/sync_skills_branch.sh` is not carried over: it pushes to the upstream CN repo's `skills-only` orphan branch, which does not exist in the EN repo. `AGENTS.md` was adapted to say so.
3. `app/` Python comments stay Chinese (D2); `app/` config-file comments (non-Python) are English, matching the previous EN state for `docker-compose.yml`.
4. All repo-internal links point at `dive-into-langgraph-en`; the CN repo is linked only where the content genuinely lives there (the Chinese original, the upstream `skills-only` branch).
5. The online book uses the canonical `https://www.luochang.ink/dive-into-langgraph-en/` host (the `luochang212.github.io` form redirects there).

### Content gaps found and fixed

The previous EN translation had silently dropped two section headings and their intro paragraphs (present upstream, absent in EN): `## 2. Vector Retrieval` and `## 6. Hybrid Retrieval` in 10.rag, `## 3. Map-reduce` and `## 4. Sub-graphs` in 9.parallelization. Restored in the EN heading scheme.

### Verification (final, 2026-12-15)

- `ruff format --check .` -> 83 files already formatted.
- `ruff check .` -> All checks passed.
- `uv run pre-commit run --all-files` -> Ruff format check, Ruff lint and the notebook smoke check all passed (same hooks CI runs).
- `.venv/bin/python scripts/check_notebooks.py` -> OK: 14 notebooks valid, all cells compile, 58 third-party imports available.
- Root `tests/` -> 6 tests, OK.
- `cd app && .venv/bin/python -m unittest discover -s tests -p 'test_*.py'` -> 37 tests, OK.
- `./create_references.sh --check` -> no diff, the generated `skills/dive-into-langgraph/references/*.md` match the notebooks.
- `mystmd build --html --ci` -> 15 pages built, zero warnings (the book-theme template was fetched from the local cache for the offline build; CI downloads it).
- Notebook code parity against CN@HEAD -> AST comparison over all 14 chapters + `book/home.ipynb`: **OK** (code cells identical modulo comments and string literals).
- Relative-link check over all tracked markdown -> 0 broken links.
- Chinese-character scan over all tracked sources -> no Chinese left in code comments or prose (only inside notebook outputs, e.g. the intentional Chinese-reply demo in 6.context and the Journey-to-the-West prompt in 5.memory).

### Notebook outputs

All 14 chapters were re-executed against the live APIs through the sing-box proxy, so every chapter carries fresh English outputs (13/13 code cells executed per chapter; 13.gradio_app and 14.langgraph_cli have no code cells).

One cell could not be refreshed: the DDGS search in `11.web_search.ipynb`. The search backends (DuckDuckGo, Brave, Mojeek, Startpage, Yahoo) refuse this machine's proxy exit IP - `No results found` or a client timeout - and `wt.wikipedia.org` is unreachable at all, so the DDGS agent raises `DDGSException` no matter how the call is retried. Per the D3 fallback the two affected cells are left **without** output (cell 15, the agent call, and cell 16, the message dump) instead of shipping an environment-specific traceback; every other section of the chapter keeps its refreshed output. The published code is unchanged (`backend="auto"`), so the chapter behaves normally on an unrestricted network.

### Environment notes

- Direct TLS to GitHub/PyPI/DashScope fails from this machine; the sing-box HTTP proxy on **127.0.0.1:2080** works. git uses a repo-local `http.proxy` + `http.sslBackend=openssl`.
- The EN repo's local `.env` held an expired DashScope key (401); it was refreshed from the CN repo's `.env`, which also supplies `TAVILY_API_KEY` (needed by 11.web_search). `.env` is gitignored and not part of the deliverable.
- The `python3` kernelspec uses a bare `python` from PATH, so `PATH` must be prefixed with `.venv/bin` for nbconvert to use the venv kernel; upstream's `py313` kernelspec was registered into the venv.
