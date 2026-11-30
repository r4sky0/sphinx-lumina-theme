# sphinx-design

[sphinx-design](https://sphinx-design.readthedocs.io/) adds cards, grids, tabs, badges, buttons, dropdowns, and, from version 0.8, accordions, asides, and step lists. Lumina styles all of these components with its own design language.

## Setup

Lumina installs sphinx-design automatically. Enable the extension in your Sphinx configuration:

```python
extensions = ["sphinx_design"]
```

## What You Get

Contained content blocks with optional headers, footers, and links.

Responsive layouts with configurable columns per breakpoint.

Tabbed content panels for grouping related information.

Inline status labels with color variants.

Styled link buttons with primary and secondary variants.

Collapsible content sections.

Grouped dropdowns and margin notes (sphinx-design 0.8+).

Numbered procedures on Lumina’s step rail (sphinx-design 0.8+).

## Upgrading to sphinx-design 0.8

sphinx-design 0.8 deprecates the `^^^` and `+++` card header and footer separators, and warns once per page that uses them. A build that treats warnings as errors (`-W`) fails until you either move headers and footers into the `card-header` and `card-footer` directives (see [Cards & Grids](../reference/cards-and-grids.html.md)), or add the warning to `suppress_warnings`:

```python
suppress_warnings = ["design.card_legacy"]
```
