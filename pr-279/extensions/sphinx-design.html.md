# sphinx-design

[sphinx-design](https://sphinx-design.readthedocs.io/) adds cards, grids, tabs, badges, buttons, dropdowns, and, from version 0.8, accordions, asides, and step lists. Lumina styles all of these components with its own design language.

## Setup

Lumina installs sphinx-design automatically. Enable the extension in your Sphinx configuration:

```rst
conf.py
```

```python
extensions = ["sphinx_design"]
```

## What You Get

```rst
Cards
```

Contained content blocks with optional headers, footers, and links.

```rst
/reference/cards-and-grids

Cards & Grids
```

```rst
Grids
```

Responsive layouts with configurable columns per breakpoint.

```rst
/reference/cards-and-grids

Cards & Grids
```

```rst
Tabs
```

Tabbed content panels for grouping related information.

```rst
/reference/code-blocks

Code Blocks
```

```rst
Badges
```

Inline status labels with color variants.

```rst
/reference/badges-and-buttons

Badges & Buttons
```

```rst
Buttons
```

Styled link buttons with primary and secondary variants.

```rst
/reference/badges-and-buttons

Badges & Buttons
```

```rst
Dropdowns
```

Collapsible content sections.

```rst
/reference/admonitions

Admonitions
```

```rst
Accordions and asides
```

Grouped dropdowns and margin notes (sphinx-design 0.8+).

```rst
/reference/admonitions

Admonitions
```

```rst
Step lists
```

Numbered procedures on Lumina’s step rail (sphinx-design 0.8+).

```rst
/reference/typography

Typography
```

## Upgrading to sphinx-design 0.8

sphinx-design 0.8 deprecates the `^^^` and `+++` card header and footer separators, and warns once per page that uses them. A build that treats warnings as errors (`-W`) fails until you either move headers and footers into the `card-header` and `card-footer` directives (see [Cards & Grids](../reference/cards-and-grids.html.md)), or add the warning to `suppress_warnings`:

```rst
conf.py
```

```python
suppress_warnings = ["design.card_legacy"]
```
