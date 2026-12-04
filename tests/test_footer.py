"""Test the page footer and the sidebar credit."""

from bs4 import BeautifulSoup
from conftest import SAMPLE_DOCS, sphinx_app

SPHINX_LINK = 'a[href="https://www.sphinx-doc.org/"]'
LUMINA_LINK = 'a[href="https://github.com/r4sky0/sphinx-lumina-theme"]'


def _page(tmp_path, page="intro.html", **confoverrides):
    """Build the sample docs with overrides and return the parsed page."""
    sphinx_app(SAMPLE_DOCS, tmp_path, confoverrides=confoverrides).build()
    return BeautifulSoup((tmp_path / page).read_text(), "html.parser")


def test_footer_shows_copyright_and_sidebar_credits_both(tmp_path):
    soup = _page(tmp_path, copyright="2026, Example Org")
    footer = soup.select_one("main footer")
    assert "© 2026, Example Org" in footer.get_text()
    assert footer.select_one("nav")  # prev/next still shown by default
    assert not footer.select_one(SPHINX_LINK)

    for credit in soup.select(".lumina-sidebar-footer"):
        assert " ".join(credit.get_text().split()).startswith(
            "Built with Sphinx & Lumina"
        )
        assert credit.select_one(SPHINX_LINK) and credit.select_one(LUMINA_LINK)


def test_html_show_flags_hide_copyright_and_sphinx_credit(tmp_path):
    soup = _page(
        tmp_path,
        copyright="2026, Example Org",
        html_show_copyright=False,
        html_show_sphinx=False,
    )
    assert "Example Org" not in soup.select_one("main footer").get_text()
    assert not soup.select_one(SPHINX_LINK)
    assert soup.select_one(f".lumina-sidebar-footer {LUMINA_LINK}")


def test_sidebar_credit_without_lumina_attribution(tmp_path):
    soup = _page(tmp_path, **{"html_theme_options.show_attribution": "false"})
    credit = soup.select_one(".lumina-sidebar-footer")
    assert " ".join(credit.get_text().split()) == "Built with Sphinx"
    assert not credit.select_one(LUMINA_LINK)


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
