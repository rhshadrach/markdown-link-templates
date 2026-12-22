# markdown-link-templates

[![CI](https://github.com/rhshadrach/markdown-link-templates/actions/workflows/ci.yaml/badge.svg?branch=main)](https://github.com/rhshadrach/markdown-link-templates/actions/workflows/ci.yaml)
[![PyPI](https://img.shields.io/pypi/v/markdown-link-templates)](https://pypi.org/project/markdown-link-templates/)

A [Python Markdown](https://python-markdown.github.io/) extension that turns
references like `GH#123` or `CVE-2026-1234` into links, using URL templates you
define. It works with [Zensical](https://zensical.org/) and
[MkDocs](https://www.mkdocs.org/).

See the [documentation](https://rhshadrach.github.io/markdown-link-templates/) for
more examples.

## Getting started

<!-- --8<-- [start:getting-started] -->

```
pip install markdown-link-templates
```

In `zensical.toml`:

```toml
[project.markdown_extensions.link_templates]
templates = [
  { prefix = "GH#", url = "https://github.com/my-org/my-repo/issues/<id>", id = "[0-9]+" },
  { prefix = "CVE-", url = "https://nvd.nist.gov/vuln/detail/CVE-<id>" },
]
```

Zensical uses a default set of Markdown extensions only when you configure none
yourself. If you had no `markdown_extensions` before, also add the
[ones you rely on](https://zensical.org/docs/setup/extensions/about/).

Or in `mkdocs.yml`, for either Zensical or MkDocs:

```yaml
markdown_extensions:
  - link_templates:
      templates:
        - prefix: "GH#"
          url: https://github.com/my-org/my-repo/issues/<id>
          id: "[0-9]+"
        - prefix: "CVE-"
          url: https://nvd.nist.gov/vuln/detail/CVE-<id>
```

Quote prefixes and IDs in YAML, where characters such as `#` and `[` can have a
special meaning.

With either configuration, this Markdown:

```markdown
Fixed in GH#123, which also resolves CVE-2026-1234.
```

becomes:

> Fixed in [GH#123](https://github.com/my-org/my-repo/issues/123), which also
> resolves [CVE-2026-1234](https://nvd.nist.gov/vuln/detail/CVE-2026-1234).

- **prefix**: The text that starts a reference. It is case-sensitive and must be
  at the start of a word.
- **url**: The link target. Every `<id>` is replaced by the ID, which is the text
  following the prefix.
- **id** (optional): A [regular expression](https://docs.python.org/3/library/re.html#regular-expression-syntax)
  for the ID. With `[0-9]+`, `GH#12` is linked but `GH#12s` is not. Use single
  quotes if it contains backslashes, and `(?:...)` rather than `(...)` for groups.
  By default, an ID can contain letters, digits, underscores and inner hyphens.

<!-- --8<-- [end:getting-started] -->

## What is not linked

<!-- --8<-- [start:not-linked] -->

References are left alone in code, existing links, image descriptions, URLs,
paths (`docs/GH#1`) and attribute lists.

This has two side effects:

- In `GH#1/GH#2`, only `GH#1` is linked, since `/GH#2` looks like part of a path.
  Write `GH#1, GH#2` or `GH#1 / GH#2` instead.
- A URL extends to the next space, so `GH#1` is not linked in
  `https://example.com|GH#1`.

To keep any other reference from being linked, put a backslash before a
punctuation character in it: `GH\#123` or `CVE\-2026-1234`.

References inside links written as raw HTML, such as `<a href="...">GH#1</a>`,
are currently linked again. Use a Markdown link or a backslash there.

<!-- --8<-- [end:not-linked] -->

## Migrating from mkdocs-argref-plugin

<!-- --8<-- [start:migrating] -->

Move the configuration from `plugins` to `markdown_extensions`, and rename:

| mkdocs-argref-plugin | markdown-link-templates |
|---|---|
| `argref` | `link_templates` |
| `autolinks` | `templates` |
| `reference_prefix` | `prefix` |
| `target_url` | `url` |
| `<num>` | `<id>` in `url`; remove it from `prefix` |

The behavior differs in these ways:

- References in code are no longer replaced.
- Prefixes are case-sensitive: `tag-1` does not match the prefix `TAG-`.
- Prefixes only match at the start of a word: `MYTAG-1` does not match `TAG-`.
- `[TAG-1]` is linked, keeping the brackets, unless the page defines a link
  target for it.

<!-- --8<-- [end:migrating] -->

## Development

```
uv sync
uv run prek install
uv run pytest
```

`prek install` sets up the checks that run on each commit. To run them on
everything, use `uv run prek run --all-files`.

To preview the documentation, which includes sections of this README, use
`uv run zensical serve`.

## License

MIT. This is the successor to
[mkdocs-argref-plugin](https://github.com/rhshadrach/mkdocs-argref-plugin),
originally built by [Saurabh Kumar](https://saurabh-kumar.com).
