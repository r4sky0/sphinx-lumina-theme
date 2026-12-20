# Contributing

How to set up a development environment and contribute to the Sphinx Lumina Theme.

## Pull requests and releases

Keep external contributions on forks. Before approving a workflow run, review
the latest changes to workflows, actions, dependencies and build scripts.
Only branches in this repository get documentation previews.

Release Please opens a version PR based on conventional commits on `main`.
Use the squash commit title to choose the release. The largest change since
the last tag determines the version.

| Change                                              | Version                    |
|-----------------------------------------------------|----------------------------|
| Breaking change (`!` or a `BREAKING CHANGE` footer) | Major, or minor before 1.0 |
| `feat`                                              | Minor                      |
| `fix`, `perf`, `revert`, `deps`                     | Patch                      |

Release notes group these changes by type. Routine docs, build, CI, chores,
refactoring, style and test commits stay out of the notes and do not trigger
a release on their own. Mark breaking changes explicitly even in these commits.

Review the changelog and version changes, then merge once the checks pass.
The Release workflow verifies the tag and versions, builds the distributions
and publishes them automatically to PyPI and GitHub.

If publication fails, choose **Re-run failed jobs** on the original Release
run or use `gh run rerun RUN_ID --failed`. This reuses the successful build
while its artifact is available. Uploads skip files with matching SHA-256
hashes and stop on conflicting files. Investigate any mismatch before
releasing a corrected version.

## Prerequisites

You need the following tools installed:

- **Python 3.12+** and [uv](https://docs.astral.sh/uv/) for Python dependency management
- **Node.js 18+** and [pnpm](https://pnpm.io/) for JavaScript dependency management

## Development Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/r4sky0/sphinx-lumina-theme.git
cd sphinx-lumina-theme
pnpm install        # JS dependencies
uv sync --dev       # Python dependencies
```

Build the theme’s CSS and JavaScript:

```bash
pnpm run build
```

Build the documentation (which dogfoods the theme):

```bash
uv run sphinx-build docs docs/_build/html
```

Open `docs/_build/html/index.html` to see the result.

## Running Tests

```bash
uv run pytest                       # All tests
uv run pytest tests/test_build.py   # Single file
uv run pytest -k test_name          # Single test by name
```

Tests use pytest with BeautifulSoup for HTML assertions. The `build_output` fixture builds `tests/sample_docs/` with Sphinx and verifies the rendered HTML structure.

## Making Changes

1. Create a branch from `main`
2. Edit source files — see [Architecture](architecture.html.md) for where things live
3. If you changed CSS or JS in `_static_src/`, run `pnpm run build`
4. Build docs to verify: `uv run sphinx-build docs docs/_build/html`
5. Run tests: `uv run pytest`
6. Commit with a descriptive message

#### TIP
For a live-reloading workflow while editing docs, run `uv run sphinx-autobuild docs docs/_build/html --open-browser` in one terminal and `pnpm run dev` in another if editing theme assets.

## Pull Requests

- Keep PRs focused on a single change
- Include a clear description of what changed and why
- Ensure all tests pass before requesting review

```rst
Architecture
```

Learn how the theme is structured — build pipeline, templates, Alpine.js components, and testing.

```rst
architecture

Architecture
```

```rst
JavaScript API
```

Auto-generated reference for every Alpine.js component in the theme.

```rst
javascript-api

JavaScript API
```

```rst
Translations
```

Fix or add a bundled translation and make new interface text translatable.

```rst
translations

Translations
```
