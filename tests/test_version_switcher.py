"""Test the version switcher dropdown."""

from bs4 import BeautifulSoup
from conftest import copy_sample_docs, sphinx_app


def _build_with_options(tmp_path, options=None, version=""):
    """Build sample docs with custom options and return parsed index HTML."""
    conf_dir = tmp_path / "conf"
    conf_dir.mkdir()
    out_dir = tmp_path / "build"

    opts = options or {}
    (conf_dir / "conf.py").write_text(
        'project = "Test"\n'
        f"version = {version!r}\n"
        'extensions = ["myst_parser"]\n'
        'html_theme = "lumina"\n'
        f"html_theme_options = {opts!r}\n"
        'exclude_patterns = ["_build"]\n'
    )

    copy_sample_docs(conf_dir)

    app = sphinx_app(conf_dir, out_dir)
    app.build()
    return BeautifulSoup((out_dir / "index.html").read_text(), "html.parser")


def test_no_switcher_by_default(index_html):
    """Version switcher should not render when options are empty."""
    switcher = index_html.find(id="lumina-version-switcher")
    assert switcher is None, "Version switcher should not render without config"


def test_switcher_renders_when_configured(tmp_path):
    """Version switcher should render when json URL and match are set."""
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    assert switcher is not None, "Version switcher not found"


def test_switcher_has_json_url_data(tmp_path):
    """Switcher element should have the JSON URL as a data attribute."""
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    assert switcher.get("data-json-url") == "https://example.com/versions.json"


def test_switcher_has_version_match_data(tmp_path):
    """Switcher element should have the version match as a data attribute."""
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    assert switcher.get("data-version-match") == "1.17"


def test_switcher_not_rendered_without_json(tmp_path):
    """Switcher should not render if only match is set (no JSON URL)."""
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    assert switcher is None, "Switcher should not render without JSON URL"


def test_switcher_has_aria_label(tmp_path):
    """Switcher button should have an accessible label."""
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    button = switcher.find("button")
    assert button is not None, "Switcher should contain a button"
    assert button.get("aria-label") or button.get("aria-haspopup"), (
        "Switcher button should have ARIA attributes"
    )


def test_build_warns_when_json_set_without_match(tmp_path):
    """Build should succeed when json is set but match is empty."""
    conf_dir = tmp_path / "conf"
    conf_dir.mkdir()
    out_dir = tmp_path / "build"

    (conf_dir / "conf.py").write_text(
        'project = "Test"\n'
        'extensions = ["myst_parser"]\n'
        'html_theme = "lumina"\n'
        'html_theme_options = {"version_switcher_json": "https://example.com/versions.json"}\n'
        'exclude_patterns = ["_build"]\n'
    )

    copy_sample_docs(conf_dir)

    app = sphinx_app(conf_dir, out_dir)
    # Build should succeed (warning, not error)
    app.build()

    html = BeautifulSoup((out_dir / "index.html").read_text(), "html.parser")
    switcher = html.find(id="lumina-version-switcher")
    assert switcher is not None, "Switcher should still render even without match"


def test_switcher_uses_readthedocs_versions(tmp_path, monkeypatch):
    """On Read the Docs the switcher renders without JSON and reads addons data."""
    monkeypatch.setenv("READTHEDOCS", "True")
    monkeypatch.setenv("READTHEDOCS_VERSION", "latest")
    html = _build_with_options(tmp_path)
    switcher = html.find(id="lumina-version-switcher")
    assert switcher.get("data-source") == "readthedocs"
    assert switcher.get("data-version-match") == "latest"
    assert not switcher.has_attr("data-json-url")
    assert html.find("meta", attrs={"name": "readthedocs-addons-api-version"})


def test_switcher_json_wins_on_readthedocs(tmp_path, monkeypatch):
    """An explicit version_switcher_json keeps priority over the addons data."""
    monkeypatch.setenv("READTHEDOCS", "True")
    html = _build_with_options(
        tmp_path,
        {
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
    )
    switcher = html.find(id="lumina-version-switcher")
    assert switcher.get("data-json-url") == "https://example.com/versions.json"
    assert not switcher.has_attr("data-source")


def test_no_addons_meta_off_readthedocs(index_html):
    """The addons API meta tag is only emitted for Read the Docs builds."""
    assert not index_html.find("meta", attrs={"name": "readthedocs-addons-api-version"})


def test_version_label_is_opt_in(tmp_path):
    """Setting a version alone doesn't add a label to the header."""
    html = _build_with_options(tmp_path, version="1.17")
    assert html.select_one(".lumina-version-label") is None


def test_version_label_plain_text(tmp_path):
    """Without version_url the version is plain text under a title link."""
    html = _build_with_options(tmp_path, {"show_version": "true"}, version="1.17")
    title, label = html.select_one("header .lumina-version-label").find_all(
        recursive=False
    )
    assert title.name == "a" and title.get_text(strip=True) == "Test"
    assert label.name == "span" and label.get_text(strip=True) == "v1.17"
    # The title moves out of the logo link instead of showing twice.
    assert not html.select("header span.font-semibold")


def test_version_label_needs_a_version(tmp_path):
    """With no Sphinx version there is nothing to show."""
    html = _build_with_options(tmp_path, {"show_version": "true"})
    assert html.select_one(".lumina-version-label") is None


def test_version_label_keeps_v_prefix_once(tmp_path):
    """A version that already starts with "v" isn't prefixed again."""
    html = _build_with_options(tmp_path, {"show_version": "true"}, version="v2.0")
    assert (
        html.select_one(".lumina-version-label > span").get_text(strip=True) == "v2.0"
    )


def test_version_label_links_docname(tmp_path):
    """A document name resolves to that page."""
    html = _build_with_options(
        tmp_path, {"show_version": "true", "version_url": "intro"}, version="1.17"
    )
    assert html.select_one(".lumina-version-label a[title]")["href"] == "intro.html"


def test_version_label_links_absolute_url(tmp_path):
    """An absolute URL is used as given."""
    url = "https://example.com/versions/"
    html = _build_with_options(
        tmp_path, {"show_version": "true", "version_url": url}, version="1.17"
    )
    assert html.select_one(".lumina-version-label a[title]")["href"] == url


def test_version_label_yields_to_switcher(tmp_path):
    """The dropdown already shows the version, so the label stays hidden."""
    html = _build_with_options(
        tmp_path,
        {
            "show_version": "true",
            "version_switcher_json": "https://example.com/versions.json",
            "version_switcher_match": "1.17",
        },
        version="1.17",
    )
    assert html.select_one(".lumina-version-label") is None
    assert html.find(id="lumina-version-switcher") is not None


def test_readthedocs_canonical_url_default(tmp_path, monkeypatch):
    """READTHEDOCS_CANONICAL_URL fills in html_baseurl when it is unset."""
    monkeypatch.setenv("READTHEDOCS_CANONICAL_URL", "https://example.org/en/latest/")
    html = _build_with_options(tmp_path)
    canonical = html.find("link", rel="canonical")
    assert canonical["href"] == "https://example.org/en/latest/index.html"


def test_version_label_keeps_logo_link_named(tmp_path):
    """The title leaves the logo link, so the link carries the name instead."""
    html = _build_with_options(tmp_path, {"show_version": "true"}, version="1.17")
    logo_link = html.select_one("header .lumina-header-inner > div > a")
    assert logo_link["aria-label"] == "Test"


def test_version_label_accepts_html_filename(tmp_path):
    """A version_url given as a file name doesn't get a second .html."""
    html = _build_with_options(
        tmp_path, {"show_version": "true", "version_url": "intro.html"}, version="1.17"
    )
    assert html.select_one(".lumina-version-label a[title]")["href"] == "intro.html"
