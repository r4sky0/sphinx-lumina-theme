# sphinx-design

[sphinx-design](https://sphinx-design.readthedocs.io/) adds cards, grids, tabs, badges, buttons, dropdowns, and, from version 0.8, accordions, asides, and step lists. Lumina styles all of these components with its own design language.

## Setup

Lumina installs sphinx-design automatically. Enable the extension in your Sphinx configuration:

```{code-block} python
:caption: conf.py
extensions = ["sphinx_design"]
```

## What You Get

::::{grid} 1 1 2 3
:gutter: 3

:::{grid-item-card} Cards
:link: /reference/cards-and-grids
:link-type: doc
:icon: square
:icon-style: featured
Contained content blocks with optional headers, footers, and links.
:::

:::{grid-item-card} Grids
:link: /reference/cards-and-grids
:link-type: doc
:icon: layout-grid
:icon-style: featured
Responsive layouts with configurable columns per breakpoint.
:::

:::{grid-item-card} Tabs
:link: /reference/code-blocks
:link-type: doc
:icon: folder
:icon-style: featured
Tabbed content panels for grouping related information.
:::

:::{grid-item-card} Badges
:link: /reference/badges-and-buttons
:link-type: doc
:icon: badge-check
:icon-style: featured
Inline status labels with color variants.
:::

:::{grid-item-card} Buttons
:link: /reference/badges-and-buttons
:link-type: doc
:icon: mouse-pointer-click
:icon-style: featured
Styled link buttons with primary and secondary variants.
:::

:::{grid-item-card} Dropdowns
:link: /reference/admonitions
:link-type: doc
:icon: chevron-down
:icon-style: featured
Collapsible content sections.
:::

:::{grid-item-card} Accordions and asides
:link: /reference/admonitions
:link-type: doc
:icon: panel-right
:icon-style: featured
Grouped dropdowns and margin notes (sphinx-design 0.8+).
:::

:::{grid-item-card} Step lists
:link: /reference/typography
:link-type: doc
:icon: list-ordered
:icon-style: featured
Numbered procedures on Lumina's step rail (sphinx-design 0.8+).
:::

::::

## Upgrading to sphinx-design 0.8

sphinx-design 0.8 deprecates the `^^^` and `+++` card header and footer separators, and warns once per page that uses them. A build that treats warnings as errors (`-W`) fails until you either move headers and footers into the `card-header` and `card-footer` directives (see {doc}`/reference/cards-and-grids`), or add the warning to `suppress_warnings`:

```{code-block} python
:caption: conf.py
suppress_warnings = ["design.card_legacy"]
```

