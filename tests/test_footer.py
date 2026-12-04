"""Test the page footer and the sidebar credit."""

from bs4 import BeautifulSoup
from conftest import SAMPLE_DOCS, sphinx_app

LUMINA_LINK = 'a[href="https://github.com/r4sky0/sphinx-lumina-theme"]'


def _page(tmp_path, page="intro.html", **confoverrides):
    """Build the sample docs with overrides and return the parsed page."""
    sphinx_app(SAMPLE_DOCS, tmp_path, confoverrides=confoverrides).build()
    return BeautifulSoup((tmp_path / page).read_text(), "html.parser")


def test_footer_shows_copyright(tmp_path):
    soup = _page(tmp_path, copyright="2026, Example Org")
    footer = soup.select_one("main footer")
    assert "© 2026, Example Org" in footer.get_text()
    assert footer.select_one("nav")  # prev/next still shown by default


def test_html_show_copyright_false_hides_copyright(tmp_path):
    soup = _page(tmp_path, copyright="2026, Example Org", html_show_copyright=False)
    assert "Example Org" not in soup.select_one("main footer").get_text()


def test_sidebar_credit_is_lumina_only(tmp_path):
    soup = _page(tmp_path)
    credits = soup.select(".lumina-sidebar-footer")
    assert credits
    for credit in credits:
        assert " ".join(credit.get_text().split()).startswith("Built with Lumina v")
        assert credit.select_one(LUMINA_LINK)
    assert not soup.select_one('a[href="https://www.sphinx-doc.org/"]')


def test_show_attribution_false_hides_sidebar_credit(tmp_path):
    soup = _page(tmp_path, **{"html_theme_options.show_attribution": "false"})
    assert not soup.select_one(".lumina-sidebar-footer")


def test_footer_omitted_when_empty(tmp_path):
    soup = _page(tmp_path, **{"html_theme_options.show_prev_next": "false"})
    assert soup.select_one("main footer") is None


def test_footer_survives_disabled_prev_next(tmp_path):
    soup = _page(
        tmp_path,
        language="de",
        html_last_updated_fmt="%Y",
        **{
            "html_theme_options.show_prev_next": "false",
            "html_theme_options.footer_text": "Custom footer",
        },
    )
    footer = soup.select_one("main footer")
    assert footer.select_one("nav") is None
    text = footer.get_text()
    assert "Custom footer" in text
    assert "Zuletzt aktualisiert" in text
