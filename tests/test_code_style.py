"""Tests for the code_style Pygments preset feature."""

import io
from pathlib import Path

import pytest
from conftest import sphinx_app

SAMPLE_DOCS = Path(__file__).parent / "sample_docs"


def _build_with_code_style(tmp_path, code_style):
    """Build sample docs with a given code_style and return the output path."""
    out_dir = tmp_path / "build"
    app = sphinx_app(
        SAMPLE_DOCS,
        out_dir,
        confoverrides={"html_theme_options.code_style": code_style},
    )
    app.build()
    return out_dir


def test_default_preset_unchanged(build_output):
    """Default build should use the 'default' Pygments style (green keywords)."""
    css = (build_output / "_static" / "pygments.css").read_text()
    # The 'default' Pygments style uses #008000 for keywords
    assert "#008000" in css


def test_nord_preset_applies(tmp_path):
    """The 'nord' preset should produce tango light and nord dark CSS."""
    out = _build_with_code_style(tmp_path, "nord")
    light_css = (out / "_static" / "pygments.css").read_text()
    dark_css = (out / "_static" / "pygments_dark.css").read_text()
    # Tango uses #204a87 for keywords
    assert "#204a87" in light_css.lower()
    # Nord uses #81a1c1 for keywords
    assert "#81a1c1" in dark_css.lower()


def test_invalid_preset_warns(tmp_path):
    """An unknown code_style should emit a warning and fall back to default."""
    out_dir = tmp_path / "build"
    app = sphinx_app(
        SAMPLE_DOCS,
        out_dir,
        confoverrides={"html_theme_options.code_style": "nonexistent"},
        warningiserror=False,
    )
    app.build()
    # Build should still succeed with default style
    css = (out_dir / "_static" / "pygments.css").read_text()
    assert "#008000" in css


def test_lumina_preset_applies(tmp_path):
    """The 'lumina' preset should load the theme's own emerald styles."""
    out = _build_with_code_style(tmp_path, "lumina")
    assert "#047857" in (out / "_static" / "pygments.css").read_text().lower()
    assert "#5ed9a3" in (out / "_static" / "pygments_dark.css").read_text().lower()


def test_custom_pair_applies(tmp_path):
    """A [light, dark] pair accepts style names and dotted class paths."""
    out = _build_with_code_style(
        tmp_path, ["tango", "sphinx_lumina_theme.pygments_styles.LuminaDarkStyle"]
    )
    assert "#204a87" in (out / "_static" / "pygments.css").read_text().lower()
    assert "#5ed9a3" in (out / "_static" / "pygments_dark.css").read_text().lower()


@pytest.mark.parametrize("code_style", [["tango"], ["tango", "nord", "monokai"]])
def test_invalid_pair_warns(tmp_path, code_style):
    """A pair that isn't exactly two styles warns and keeps the default."""
    out_dir = tmp_path / "build"
    warnings = io.StringIO()
    sphinx_app(
        SAMPLE_DOCS,
        out_dir,
        confoverrides={"html_theme_options.code_style": code_style},
        warning=warnings,
    ).build()
    assert "[light, dark] pair" in warnings.getvalue()
    assert "#008000" in (out_dir / "_static" / "pygments.css").read_text()


@pytest.mark.parametrize(
    "preset", ["default", "nord", "one-dark", "gruvbox", "material", "lumina"]
)
def test_all_presets_build(tmp_path, preset):
    """Every preset should build successfully and produce both CSS files."""
    out = _build_with_code_style(tmp_path, preset)
    assert (out / "_static" / "pygments.css").exists()
    assert (out / "_static" / "pygments_dark.css").exists()
