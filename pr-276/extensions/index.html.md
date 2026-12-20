# Extensions

Lumina is designed to work with extensions that target standard Sphinx output. These are the ones we recommend and style specifically.

```rst
MyST Parser recommended

:bdg-success:`recommended`
```

Write documentation in Markdown with full Sphinx directive support.

```rst
myst-parser

MyST Parser
```

```rst
sphinx-design recommended

:bdg-success:`recommended`
```

Cards, grids, tabs, badges, buttons, and dropdowns.

```rst
sphinx-design
```

```rst
sphinx-copybutton recommended

:bdg-success:`recommended`
```

Copy-to-clipboard button on every code block.

```rst
sphinx-copybutton
```

```rst
Mermaid optional

:bdg-secondary:`optional`
```

Flowcharts, sequence diagrams, class diagrams, and more.

```rst
mermaid

Mermaid Diagrams
```

```rst
OpenAPI optional

:bdg-secondary:`optional`
```

Auto-generated HTTP API docs from OpenAPI specs.

```rst
openapi

OpenAPI
```

```rst
sphinx-js optional

:bdg-secondary:`optional`
```

Auto-generated JavaScript API docs from JSDoc comments.

```rst
sphinx-js
```

```rst
sphinx-llm optional

:bdg-secondary:`optional`
```

LLM-friendly docs following the llms.txt convention.

```rst
sphinx-llm
```

```rst
sphinx-last-updated-by-git optional

:bdg-secondary:`optional`
```

Show “Last updated” dates in the page footer from git history.

```rst
sphinx-last-updated-by-git
```

```rst
MathJax built-in

:bdg-secondary:`built-in`
```

LaTeX math rendering with MathJax.

```rst
mathjax

MathJax
```

## Other Compatible Extensions

Lumina inherits from Sphinx’s `basic` theme, so it works with any extension that targets standard Sphinx output:

| Extension                  | Purpose                                           |
|----------------------------|---------------------------------------------------|
| `sphinx.ext.autodoc`       | Generate API docs from Python docstrings.         |
| `sphinx.ext.intersphinx`   | Cross-reference objects in other Sphinx projects. |
| `sphinx.ext.viewcode`      | Add links to highlighted source code.             |
| `sphinx.ext.napoleon`      | Support for Google and NumPy docstring styles.    |
| `sphinx.ext.todo`          | Collect and display TODO items.                   |
| `sphinx_autodoc_typehints` | Render type hints in API documentation.           |

## Recommended `conf.py`

A well-rounded configuration that includes all the recommended extensions:

```rst
conf.py — Recommended extensions setup
```

```python
extensions = [
    # Content
    "myst_parser",
    "sphinx_design",
    "sphinx_copybutton",
    "sphinxcontrib.mermaid",
    "sphinxcontrib.openapi",

    # LLM-friendly output
    "sphinx_llm.txt",

    # API documentation (if applicable)
    "sphinx_js",                    # JS API from JSDoc
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

# MyST configuration
myst_enable_extensions = [
    "colon_fence",
    "dollarmath",
    "amsmath",
    "tasklist",
    "deflist",
    "fieldlist",
    "substitution",
]

# Copy button: strip shell prompts
copybutton_prompt_text = r">>> |\.\.\. |\$ |> "
copybutton_prompt_is_regexp = True

# Intersphinx: link to Python and Sphinx docs
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "sphinx": ("https://www.sphinx-doc.org/en/master", None),
}
```
