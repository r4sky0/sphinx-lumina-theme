# sphinx-copybutton

[sphinx-copybutton](https://sphinx-copybutton.readthedocs.io/) adds a copy-to-clipboard button to every code block. Lumina positions and styles it automatically.

## Setup

```bash
uv add sphinx-copybutton
```

```{code-block} python
:caption: conf.py
extensions = ["sphinx_copybutton"]
```

No additional configuration is needed. The copy button stays visible in the top-right corner of each code block. If the example has a caption, the button sits beside it. Try copying either example above.

## Filtering Prompt Characters

If your code blocks include shell prompts (e.g., `$` for bash, `>>>` for Python REPL), configure the extension to strip them when copying:

```{code-block} python
:caption: conf.py
copybutton_prompt_text = r">>> |\.\.\. |\$ |> "
copybutton_prompt_is_regexp = True
```

This strips `>>>`, `...`, `$`, and `>` prompts so readers copy only the actual commands.

:::{seealso}
{doc}`/reference/code-blocks` — for syntax highlighting, line numbers, captions, diffs, and tabbed code examples.
:::
