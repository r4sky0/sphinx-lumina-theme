"""Test the page footer: prev/next, last updated, footer text, copyright, Sphinx credit."""

from bs4 import BeautifulSoup
from conftest import SAMPLE_DOCS, sphinx_app


def _footer(tmp_path, page="intro.html", **confoverrides):
    """Build the sample docs with overrides and return the page's footer (or None)."""
    sphinx_app(SAMPLE_DOCS, tmp_path, confoverrides=confoverrides).build()
    soup = BeautifulSoup((tmp_path / page).read_text(), "html.parser")
    return soup.select_one("main footer")


def test_footer_shows_copyright_and_sphinx_credit(tmp_path):
    footer = _footer(tmp_path, copyright="2026, Example Org")
    assert "© 2026, Example Org" in footer.get_text()
    assert (
        footer.select_one('a[href="https://www.sphinx-doc.org/"]').get_text()
        == "Sphinx"
    )
    assert footer.select_one("nav")  # prev/next still shown by default


def test_footer_respects_html_show_flags(tmp_path):
    footer = _footer(
        tmp_path,
        copyright="2026, Example Org",
        html_show_copyright=False,
        html_show_sphinx=False,
    )
    assert "Example Org" not in footer.get_text()
    assert not footer.select_one('a[href="https://www.sphinx-doc.org/"]')


def test_footer_omitted_when_empty(tmp_path):
    footer = _footer(
        tmp_path,
        html_show_sphinx=False,
        **{"html_theme_options.show_prev_next": "false"},
    )
    assert footer is None


def test_footer_survives_disabled_prev_next(tmp_path):
    footer = _footer(
        tmp_path,
        language="de",
        html_last_updated_fmt="%Y",
        **{
            "html_theme_options.show_prev_next": "false",
            "html_theme_options.footer_text": "Custom footer",
        },
    )
    assert footer.select_one("nav") is None
    text = footer.get_text()
    assert "Custom footer" in text
    assert "Zuletzt aktualisiert" in text
