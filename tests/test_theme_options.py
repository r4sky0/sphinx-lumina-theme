"""Test theme option rendering."""

import io

from bs4 import BeautifulSoup
from conftest import sphinx_app


def test_nav_links_render(index_html):
    """Header should contain configured nav link items."""
    nav = index_html.find("nav", attrs={"aria-label": "Top navigation"})
    assert nav is not None, "Missing top navigation nav element"
    links = nav.find_all("a")
    link_texts = [a.get_text(strip=True) for a in links]
    assert "Guide" in link_texts


def test_nav_links_resolve_docnames(build_output):
    """Docname URLs are relative to the current page; external links open a new tab."""
    soup = BeautifulSoup(
        (build_output / "guides/index.html").read_text(), "html.parser"
    )
    nav = soup.find("nav", attrs={"aria-label": "Top navigation"})
    guide = nav.find("a", string="Guide")
    assert guide["href"] == "../getting-started.html"
    github = nav.find("a", string="GitHub")
    assert github["href"] == "https://github.com/example/test"
    assert github["target"] == "_blank"


def test_no_edit_link_on_generated_pages(build_output):
    """Generated pages such as the index have no source file to edit."""
    soup = BeautifulSoup((build_output / "genindex.html").read_text(), "html.parser")
    assert not [a for a in soup.find_all("a") if "Edit this page" in a.get_text()]


def test_social_links_render(index_html):
    """Header should contain social link icons."""
    social = index_html.find("a", attrs={"aria-label": lambda v: v and "Github" in v})
    assert social is not None, "Missing GitHub social link"
    assert social.get("target") == "_blank"


def test_edit_on_github_link(index_html):
    """TOC sidebar should have an 'Edit this page' link with correct URL."""
    edit_link = None
    for a in index_html.find_all("a"):
        if "Edit" in a.get_text():
            edit_link = a
            break
    assert edit_link is not None, "Missing edit link"
    href = edit_link.get("href", "")
    assert "github.com/example/test" in href


def test_default_options(tmp_path):
    """Build with no custom theme options should succeed with defaults."""
    conf_dir = tmp_path / "src"
    conf_dir.mkdir()
    out_dir = tmp_path / "build"

    (conf_dir / "conf.py").write_text(
        'project = "Defaults Test"\n'
        'extensions = ["myst_parser"]\n'
        'html_theme = "lumina"\n'
        'exclude_patterns = ["_build"]\n'
    )
    (conf_dir / "index.md").write_text("# Hello\n\nMinimal page.\n")

    app = sphinx_app(conf_dir, out_dir)
    app.build()
    html = BeautifulSoup((out_dir / "index.html").read_text(), "html.parser")

    assert html.find("header") is not None
    assert html.find(class_="lumina-sidebar-nav") is not None


def test_code_wrap_toggle_is_opt_in(tmp_path):
    """The wrap-long-lines toggle is off unless code_wrap_toggle is "true"."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('project = "Wrap"\nhtml_theme = "lumina"\n')
    (src / "index.rst").write_text("Wrap\n====\n\n::\n\n    code\n")

    sphinx_app(src, tmp_path / "default").build()
    assert "dataset.codeWrap" not in (tmp_path / "default/index.html").read_text()

    sphinx_app(
        src,
        tmp_path / "enabled",
        confoverrides={"html_theme_options.code_wrap_toggle": "true"},
    ).build()
    assert "dataset.codeWrap" in (tmp_path / "enabled/index.html").read_text()


def test_boolean_options_accept_python_bools(tmp_path):
    """``True``/``False`` work like the strings ``"true"``/``"false"``."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        'html_theme = "lumina"\n'
        'html_theme_options = {"show_toc": True, "try_it_out": False}\n'
    )
    (src / "index.rst").write_text("Home\n====\n\nPart\n----\n\nText.\n")
    sphinx_app(src, tmp_path / "out").build()
    html = (tmp_path / "out/index.html").read_text()
    assert BeautifulSoup(html, "html.parser").find(id="lumina-toc") is not None
    assert 'dataset.tryItOut = "false"' in html


def test_social_links_custom_icons(tmp_path):
    """Social links render Lucide icons, images, and custom labels."""
    src = tmp_path / "src"
    (src / "_static").mkdir(parents=True)
    (src / "_static/chat.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
    (src / "conf.py").write_text(
        'html_theme = "lumina"\n'
        'html_static_path = ["_static"]\n'
        "html_theme_options = {'social_links': [\n"
        "    {'icon': 'rss', 'url': 'https://example.com/feed.xml'},\n"
        "    {'image': '_static/chat.svg', 'label': 'Slack',"
        " 'url': 'https://slack.example.com'},\n"
        "    {'image': 'https://cdn.example.com/m.png', 'label': 'Mastodon',"
        " 'url': 'https://m.example'},\n"
        "    {'icon': 'no-such-icon', 'url': 'https://example.org'},\n"
        "    {'image': '_static/chat.svg', 'url': 'https://chat.example'},\n"
        "]}\n"
    )
    (src / "index.rst").write_text("Home\n====\n\n.. toctree::\n\n   sub/page\n")
    (src / "sub").mkdir()
    (src / "sub/page.rst").write_text("Page\n====\n")
    sphinx_app(src, tmp_path / "out").build()

    def links(page):
        soup = BeautifulSoup((tmp_path / "out" / page).read_text(), "html.parser")
        return {a["href"]: a for a in soup.select("header a[target=_blank]")}

    home = links("index.html")
    assert home["https://example.com/feed.xml"].find("svg") is not None
    slack = home["https://slack.example.com"]
    assert slack["title"] == "Slack"
    assert slack["aria-label"].startswith("Slack ")
    assert slack.find("img")["src"] == "_static/chat.svg"
    unlabeled = home["https://chat.example"]
    assert unlabeled["title"] == "https://chat.example"
    assert unlabeled["aria-label"].startswith("https://chat.example ")
    mastodon = home["https://m.example"]
    assert mastodon.find("img")["src"] == "https://cdn.example.com/m.png"
    # Unknown icon names fall back to a generic link icon instead of an empty link.
    assert home["https://example.org"].find("svg") is not None

    nested = links("sub/page.html")
    assert nested["https://slack.example.com"].find("img")["src"] == (
        "../_static/chat.svg"
    )


def test_social_links_string_warns(tmp_path):
    """A string social_links warns and renders no links, not one per character."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        'html_theme = "lumina"\n'
        "html_theme_options = {'social_links': 'github:https://github.com/x'}\n"
    )
    (src / "index.rst").write_text("Home\n====\n")
    warnings = io.StringIO()
    sphinx_app(src, tmp_path / "out", warning=warnings).build()

    assert "social_links must be a list" in warnings.getvalue()
    soup = BeautifulSoup((tmp_path / "out/index.html").read_text(), "html.parser")
    assert not soup.select("header a[target=_blank]")


def test_logo_only_home_link_has_name(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('project = "Atlas"\nhtml_theme = "lumina"\n')
    (src / "index.rst").write_text("Home\n====\n")
    for icon in ("", "hexagon"):
        out = tmp_path / (icon or "default")
        options = {"logo_only": "true", "logo_icon": icon}
        sphinx_app(src, out, confoverrides={"html_theme_options": options}).build()
        html = BeautifulSoup((out / "index.html").read_text(), "html.parser")
        home = html.select_one("header a")
        assert not home.get_text(strip=True)
        assert home["aria-label"] == "Atlas"
