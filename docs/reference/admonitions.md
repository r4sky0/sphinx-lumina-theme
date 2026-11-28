# Admonitions

Callout boxes that highlight important information. Each type has a distinct color and icon.

## Standard Types

### Note

:::{note}
This is a **note** admonition. Use it for supplementary information the reader might find useful.
:::

### Tip

:::{tip}
This is a **tip** admonition. Use it for helpful suggestions and best practices.
:::

### Warning

:::{warning}
This is a **warning** admonition. Use it to alert readers about potential pitfalls.
:::

### Danger

:::{danger}
This is a **danger** admonition. Use it for critical warnings that could cause data loss or security issues.
:::

### Important

:::{important}
This is an **important** admonition. Use it for key information the reader must not miss.
:::

### Caution

:::{caution}
This is a **caution** admonition. Use it for actions that need care but aren't dangerous.
:::

### See Also

:::{seealso}
Check out the {doc}`typography` page for text formatting options.
:::

### Hint

:::{hint}
This is a **hint** admonition. Use it for subtle guidance or clues.
:::

### Error

:::{error}
This is an **error** admonition. Use it to document error conditions or common failure modes.
:::

### Attention

:::{attention}
This is an **attention** admonition. Use it when something requires the reader's immediate focus.
:::

The MyST syntax for any admonition type:

```markdown
:::{note}
Content goes here with **Markdown** support.
:::
```

## Custom Titles

Override the default title with the `admonition` directive.

:::{admonition} Did You Know?
Sphinx supports over 10 built-in admonition types, and you can create custom ones with any title you like.
:::

:::{admonition} Breaking Change
:class: danger
You can also apply a type's styling to a custom-titled admonition using the `:class:` option.
:::

The MyST syntax:

```markdown
:::{admonition} Custom Title
Content here.
:::

:::{admonition} Styled Custom Title
:class: danger
This uses danger styling with a custom title.
:::
```

## Rich Content Inside Admonitions

Admonitions can contain any content — code blocks, lists, tables, and more.

:::{tip}
Here's a configuration example inside an admonition:

```python
html_theme_options = {
    "accent_color": "#10b981",
    "dark_mode_default": "auto",
}
```

Key points:

- Use `accent_color` to customize the primary color
- Set `dark_mode_default` to `"auto"` for system preference detection
:::

## Nested Admonitions

Admonitions can be nested by increasing the number of colons.

::::{warning}
This is an outer warning.

:::{tip}
This tip is nested inside the warning. Use nested admonitions sparingly — they can be hard to follow.
:::
::::

The MyST syntax (note the extra colon on the outer directive):

```markdown
::::{warning}
Outer admonition.

:::{tip}
Inner admonition.
:::
::::
```

## Dropdown Admonitions

Use the sphinx-design `dropdown` directive for collapsible content.

:::{dropdown} Click to expand
This content is hidden by default. Dropdowns are useful for lengthy details, optional context, or spoilers.

- Item one
- Item two
- Item three
:::

:::{dropdown} Open by default
:open:
This dropdown starts expanded. Use the `:open:` option when the content is important but you still want the collapsible behavior.
:::

The MyST syntax:

```markdown
:::{dropdown} Click to expand
Hidden content here.
:::

:::{dropdown} Open by default
:open:
Expanded content here.
:::
```

## Accordions

Group dropdowns with `accordion` so that opening one closes the others. Requires sphinx-design 0.8 or later.

::::{accordion}
:::{dropdown} Which Python versions are supported?
Python 3.12 and later.
:::
:::{dropdown} Does Lumina work on Read the Docs?
Yes. Lumina picks up the canonical URL and version list that Read the Docs provides.
:::
:::{dropdown} Can I use my own fonts?
Yes. Set the `--lumina-font-sans` and `--lumina-font-mono` tokens.
:::
::::

Add `:flush:` to drop the outer border, for an accordion that sits directly in the page:

::::{accordion}
:flush:
:::{dropdown} First question
The answer to the first question.
:::
:::{dropdown} Second question
The answer to the second question.
:::
::::

The MyST syntax:

```markdown
::::{accordion}
:::{dropdown} First question
Answer.
:::
:::{dropdown} Second question
Answer.
:::
::::
```

## Asides

An `aside` floats a short note beside the text that follows it, for context the reader can skip. Requires sphinx-design 0.8 or later.

:::{aside} Why a float?
An aside sits next to the paragraph it relates to instead of interrupting it.
:::

Lumina keeps the reading column at a comfortable width, so an aside takes a third of it by default and the text wraps around it. On narrow screens the aside spans the full width above the text instead. Use `:align: left` to float it on the other side and `:width:` (`25%`, `33%`, or `50%`) to change its size.

Keep asides short. A long aside pushes the following content far down on small screens, and an admonition is usually the better choice for anything the reader must not miss.

The MyST syntax:

```markdown
:::{aside} Title
:align: right
:width: 33%
Short note.
:::
```

