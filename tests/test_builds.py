"""Build a real site, since a generator could silently ignore the extension."""

import subprocess
import sys

import pytest

PAGE = """\
# Changelog

- GH#1: linked, unlike `GH#2` and GH#4s

```
GH#3
```
"""

TOML = """\
[project]
site_name = "Test"
site_url = "https://example.com/"

[project.markdown_extensions.link_templates]
templates = [{ prefix = "GH#", url = "https://gh.test/<id>", id = "[0-9]+" }]
"""

YAML = """\
site_name: Test
site_url: https://example.com/
markdown_extensions:
  - link_templates:
      templates:
        - prefix: "GH#"
          url: https://gh.test/<id>
          id: "[0-9]+"
"""


@pytest.mark.parametrize(
    "tool, config_name, config",
    [
        ("zensical", "zensical.toml", TOML),
        ("zensical", "mkdocs.yml", YAML),
        ("mkdocs", "mkdocs.yml", YAML),
    ],
)
def test_build(tmp_path, tool, config_name, config):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text(PAGE)
    (tmp_path / config_name).write_text(config)

    result = subprocess.run(
        [sys.executable, "-m", tool, "build", "-f", config_name],
        check=False,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    html = (tmp_path / "site" / "index.html").read_text()
    assert '<a href="https://gh.test/1">GH#1</a>' in html
    assert html.count("https://gh.test/") == 1
