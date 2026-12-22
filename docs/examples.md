# Examples

The results on this page are live: this site is built with the templates shown
here, which link to [pandas](https://github.com/pandas-dev/pandas).

## GitHub issues and pull requests

One template covers both, since GitHub redirects `/issues/` to `/pull/` when the
number belongs to a pull request.

=== "zensical.toml"

    ```toml
    [project.markdown_extensions.link_templates]
    templates = [
      { prefix = "GH#", url = "https://github.com/pandas-dev/pandas/issues/<id>", id = "[0-9]+" },
    ]
    ```

=== "mkdocs.yml"

    ```yaml
    markdown_extensions:
      - link_templates:
          templates:
            - prefix: "GH#"
              url: https://github.com/pandas-dev/pandas/issues/<id>
              id: "[0-9]+"
    ```

```markdown
Fixed a bug when grouping by a categorical (GH#10000, GH#20000).
```

!!! example "Result"

    Fixed a bug when grouping by a categorical (GH#10000, GH#20000).

## Security advisories

The prefix is not part of `<id>`, so repeat it in the URL where it is needed.

=== "zensical.toml"

    ```toml
    [project.markdown_extensions.link_templates]
    templates = [
      { prefix = "CVE-", url = "https://nvd.nist.gov/vuln/detail/CVE-<id>", id = "[0-9]{4}-[0-9]{4,}" },
    ]
    ```

=== "mkdocs.yml"

    ```yaml
    markdown_extensions:
      - link_templates:
          templates:
            - prefix: "CVE-"
              url: https://nvd.nist.gov/vuln/detail/CVE-<id>
              id: "[0-9]{4}-[0-9]{4,}"
    ```

```markdown
This release fixes CVE-2021-44228.
```

!!! example "Result"

    This release fixes CVE-2021-44228.

## Prefixes with a space

A prefix can contain spaces, so that references read naturally.

=== "zensical.toml"

    ```toml
    [project.markdown_extensions.link_templates]
    templates = [
      { prefix = "RFC ", url = "https://www.rfc-editor.org/rfc/rfc<id>", id = "[0-9]+" },
    ]
    ```

=== "mkdocs.yml"

    ```yaml
    markdown_extensions:
      - link_templates:
          templates:
            - prefix: "RFC "
              url: https://www.rfc-editor.org/rfc/rfc<id>
              id: "[0-9]+"
    ```

```markdown
Dates are formatted as described in RFC 3339.
```

!!! example "Result"

    Dates are formatted as described in RFC 3339.

## Version numbers

By default, an ID cannot contain dots. This `id` allows them between numbers, so
the period that ends the sentence is not part of the link.

=== "zensical.toml"

    ```toml
    [project.markdown_extensions.link_templates]
    templates = [
      { prefix = "pandas v", url = "https://github.com/pandas-dev/pandas/releases/tag/v<id>", id = '[0-9]+(?:\.[0-9]+)+' },
    ]
    ```

=== "mkdocs.yml"

    ```yaml
    markdown_extensions:
      - link_templates:
          templates:
            - prefix: "pandas v"
              url: https://github.com/pandas-dev/pandas/releases/tag/v<id>
              id: '[0-9]+(?:\.[0-9]+)+'
    ```

```markdown
This behavior changed in pandas v2.2.0.
```

!!! example "Result"

    This behavior changed in pandas v2.2.0.

## Commits

The `id` only accepts commit hashes, so the ordinary use of "commit" is left alone.

=== "zensical.toml"

    ```toml
    [project.markdown_extensions.link_templates]
    templates = [
      { prefix = "commit ", url = "https://github.com/pandas-dev/pandas/commit/<id>", id = "[0-9a-f]{7,40}" },
    ]
    ```

=== "mkdocs.yml"

    ```yaml
    markdown_extensions:
      - link_templates:
          templates:
            - prefix: "commit "
              url: https://github.com/pandas-dev/pandas/commit/<id>
              id: "[0-9a-f]{7,40}"
    ```

```markdown
Reverted in commit f538741432, after we commit to a plan.
```

!!! example "Result"

    Reverted in commit f538741432, after we commit to a plan.
