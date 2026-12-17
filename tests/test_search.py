"""Test search modal markup."""

import pytest


def test_search_modal_exists(index_html):
    """Page should have a search modal element."""
    modal = index_html.find(id="lumina-search-modal")
    assert modal is not None


def test_search_modal_has_input(index_html):
    """Search modal should have an input field."""
    modal = index_html.find(id="lumina-search-modal")
    search_input = modal.find("input", attrs={"type": "search"})
    assert search_input is not None, "Missing search input in modal"


def test_search_base_url_meta_tag(index_html):
    """Page should have a lumina-base-url meta tag for search path resolution."""
    meta = index_html.find("meta", attrs={"name": "lumina-base-url"})
    assert meta is not None, "Missing lumina-base-url meta tag"
    assert meta.get("content"), "lumina-base-url meta tag should have content"


def test_search_base_url_under_dirhtml(tmp_path):
    """dirhtml's root page must not get "#" as its base URL (sphinx-themes.org)."""
    from bs4 import BeautifulSoup
    from sphinx.application import Sphinx

    src, out = tmp_path / "src", tmp_path / "out"
    (src / "sub").mkdir(parents=True)
    (src / "conf.py").write_text('html_theme = "lumina"\n')
    (src / "index.rst").write_text("Home\n====\n\n.. toctree::\n\n   sub/page\n")
    (src / "sub/page.rst").write_text("Page\n====\n")
    Sphinx(str(src), str(src), str(out), str(out / ".doctrees"), "dirhtml").build()

    def base_url(path):
        html = BeautifulSoup((out / path).read_text(), "html.parser")
        return html.find("meta", attrs={"name": "lumina-base-url"})["content"]

    assert base_url("index.html") == "./"
    assert base_url("sub/page/index.html") == "../../"


def test_search_metadata_and_heading_anchors(build_output):
    """Index real navigation labels and keep existing section links intact."""
    from bs4 import BeautifulSoup

    html = BeautifulSoup(
        (build_output / "guides/search.html").read_text(), "html.parser"
    )
    assert (
        html.select_one('[data-pagefind-filter="section[content]"]')["content"]
        == "Guides"
    )
    assert (
        html.select_one('[data-pagefind-meta="breadcrumb[content]"]')["content"]
        == "Guides"
    )
    html = BeautifulSoup((build_output / "index.html").read_text(), "html.parser")
    headings = html.select("article section[id] > h2")
    assert headings
    for heading in headings:
        assert heading["id"].startswith("lumina-search-")
        assert heading.select_one("a.headerlink")["href"] == "#" + heading.parent["id"]
    ids = [element["id"] for element in html.select("[id]")]
    assert len(ids) == len(set(ids))


def test_search_sections_follow_toctree_order():
    """Nested/shared documents belong to their first branch; cycles terminate."""
    from types import SimpleNamespace

    from docutils import nodes

    from sphinx_lumina_theme import _prepare_search_sections

    app = SimpleNamespace()
    env = SimpleNamespace(
        config=SimpleNamespace(root_doc="home"),
        titles={
            name: nodes.title(text=title)
            for name, title in [("a", "Guides"), ("b", "API")]
        },
        toctree_includes={
            "home": ["a", "b"],
            "a": ["nested"],
            "nested": ["shared", "home"],
            "b": ["shared", "api"],
        },
    )
    _prepare_search_sections(app, env)
    assert app._lumina_search_sections == {
        "a": "Guides",
        "nested": "Guides",
        "shared": "Guides",
        "b": "API",
        "api": "API",
    }
    env.toctree_includes = {}
    _prepare_search_sections(app, env)
    assert app._lumina_search_sections == {}


def test_search_configured_sections(tmp_path):
    """Search shares the navigation switcher's default and multi-path rules."""
    from bs4 import BeautifulSoup
    from conftest import SAMPLE_DOCS, sphinx_app

    sections = [
        {"name": 'Guides & "Help"', "paths": ["guides", "section"]},
        {"name": "Other docs", "default": True},
    ]
    app = sphinx_app(
        SAMPLE_DOCS,
        tmp_path,
        confoverrides={"html_theme_options.doc_sections": sections},
    )
    app.build()
    for page, expected in [
        ("guides/search", 'Guides & "Help"'),
        ("section/page", 'Guides & "Help"'),
        ("index", "Other docs"),
    ]:
        html = BeautifulSoup((tmp_path / f"{page}.html").read_text(), "html.parser")
        assert (
            html.select_one('[data-pagefind-filter="section[content]"]')["content"]
            == expected
        )


def test_search_symbols_use_configured_section(tmp_path):
    import json

    from conftest import sphinx_app

    (tmp_path / "conf.py").write_text(
        'html_theme = "lumina"\n'
        'html_theme_options = {"doc_sections": [{"name": "Reference", "path": "api"}]}\n'
    )
    (tmp_path / "index.rst").write_text("Home\n====\n\n.. toctree::\n\n   api\n")
    (tmp_path / "api.rst").write_text(
        "Python API\n==========\n\n.. py:function:: widget()\n"
    )
    out = tmp_path / "_build"
    sphinx_app(tmp_path, out).build()
    data = json.loads((out / "_static/lumina-symbols.json").read_text())
    assert ["api.html", "Reference"] in data["pages"]


def test_search_heading_alias_collision():
    from types import SimpleNamespace

    from docutils import nodes

    from sphinx_lumina_theme import _add_search_heading_ids

    tree = nodes.document("", "")
    section = nodes.section(ids=["example"])
    title = nodes.title(text="Example")
    section += title
    section += nodes.target(ids=["lumina-search-example"])
    tree += section
    _add_search_heading_ids(
        SimpleNamespace(builder=SimpleNamespace(format="html")), tree, "index"
    )
    assert section["ids"] == ["example"]
    assert title["ids"] == ["lumina-search-example-"]


def test_search_symbols_follow_sphinx_search_rules(tmp_path):
    """Domain objects are written for the modal; labels and nosearch pages are not."""
    import json

    from conftest import sphinx_app

    (tmp_path / "conf.py").write_text('html_theme = "lumina"\n')
    (tmp_path / "index.rst").write_text(
        "API\n===\n\n.. toctree::\n\n   hidden\n\n"
        ".. py:function:: connect(host)\n\n"
        ".. py:class:: Widget\n\n   .. py:method:: draw(canvas)\n"
    )
    (tmp_path / "hidden.rst").write_text(
        ":nosearch:\n\nHidden\n======\n\n.. py:function:: secret()\n"
    )
    out = tmp_path / "_build"
    sphinx_app(
        tmp_path, out, confoverrides={"html_theme_options.search_backend": "sphinx"}
    ).build()
    data = json.loads((out / "_static/lumina-symbols.json").read_text())
    symbols = {
        (name, prefix, data["kinds"][kind], *data["pages"][page], anchor)
        for name, prefix, kind, page, anchor in data["symbols"]
    }
    assert symbols == {
        ("connect", "", "Python function", "index.html", "", "connect"),
        ("Widget", "", "Python class", "index.html", "", "Widget"),
        ("draw", "Widget", "Python method", "index.html", "", "Widget.draw"),
    }


@pytest.mark.parametrize(
    ("option", "installed", "expected"),
    [
        ("auto", True, "pagefind"),
        ("auto", False, "sphinx"),
        ("pagefind", False, "sphinx"),
        ("sphinx", True, "sphinx"),
    ],
)
def test_search_backend_resolution(tmp_path, monkeypatch, option, installed, expected):
    """Pagefind runs only when it is installed and not switched off."""
    import importlib.util
    import io
    import subprocess
    import sys

    from bs4 import BeautifulSoup
    from conftest import sphinx_app

    find_spec = importlib.util.find_spec
    monkeypatch.setattr(
        importlib.util,
        "find_spec",
        lambda name, *a: (
            None if name == "pagefind" and not installed else find_spec(name, *a)
        ),
    )
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: calls.append(cmd))
    (tmp_path / "conf.py").write_text('html_theme = "lumina"\n')
    (tmp_path / "index.rst").write_text("Home\n====\n")
    warnings = io.StringIO()

    out = tmp_path / "_build"
    sphinx_app(
        tmp_path,
        out,
        confoverrides={"html_theme_options.search_backend": option},
        warning=warnings,
    ).build()

    html = BeautifulSoup((out / "index.html").read_text(), "html.parser")
    meta = html.find("meta", attrs={"name": "lumina-search-backend"})
    assert meta["content"] == expected
    ran = [cmd[:3] for cmd in calls]
    assert ran == (
        [[sys.executable, "-m", "pagefind"]] if expected == "pagefind" else []
    )
    assert ("Pagefind is not installed" in warnings.getvalue()) == (
        option == "pagefind"
    )
