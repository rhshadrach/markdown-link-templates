"""Matching and URL logic.

This module must not import Python Markdown. Zensical plans to replace Python
Markdown with its own parser, and this logic should be reusable there.
"""

from __future__ import annotations

import re
from typing import Any

ID = "<id>"
_DEFAULT_ID = r"\w+(?:-\w+)*"

# Text in which references are never replaced: bare URLs, and attribute lists
# such as `{ #GH-1 .some-class }` or `{: title="GH#1" }`. URLs are matched from
# `://`, since also matching the scheme takes quadratic time on long words.
_SKIP = r"://\S+|\{:?\s*(?:[#.][\w-]+|[\w-]+=)[^}\n]*\}"


class LinkTemplates:
    """The configured templates, compiled to a single regular expression."""

    def __init__(self, templates: Any) -> None:
        # Try longer prefixes first, so that `GH#PR` wins over `GH#`.
        validated = sorted(_validate(templates), key=lambda t: len(t[0]), reverse=True)
        self._urls = {f"id{i}": url for i, (_, url, _) in enumerate(validated)}
        references = "|".join(
            rf"{re.escape(prefix)}(?P<id{i}>{id_})"
            for i, (prefix, _, id_) in enumerate(validated)
        )
        self.pattern = rf"{_SKIP}|(?<![\w#/])(?:{references})(?!\w)"

    def url(self, match: re.Match[str]) -> str | None:
        """Return the URL for a match of `pattern`, or None if it is skipped text."""
        # The only groups are the IDs, of which at most one takes part in a match.
        group = match.lastgroup
        if group is None:
            return None
        return self._urls[group].replace(ID, match[group])


def _validate(templates: Any) -> list[tuple[str, str, str]]:
    """Return the prefix, URL template and ID regex of each template."""
    if not isinstance(templates, list) or not templates:
        raise ValueError("link_templates: 'templates' must be a non-empty list")

    validated: dict[str, tuple[str, str, str]] = {}
    for template in templates:
        if not isinstance(template, dict) or set(template) - {"id"} != {
            "prefix",
            "url",
        }:
            raise ValueError(
                "link_templates: each template must have the keys 'prefix' and "
                f"'url', and optionally 'id', got {template!r}"
            )
        prefix, url = template["prefix"], template["url"]
        id_ = template.get("id", _DEFAULT_ID)
        if not isinstance(prefix, str) or not prefix:
            raise ValueError(
                f"link_templates: 'prefix' must be a non-empty string, got {prefix!r}"
            )
        if not isinstance(url, str) or ID not in url:
            raise ValueError(
                f"link_templates: 'url' must be a string containing {ID!r}, got {url!r}"
            )
        _validate_id(id_)
        if prefix in validated:
            raise ValueError(f"link_templates: duplicate prefix {prefix!r}")
        validated[prefix] = (prefix, url, id_)
    return list(validated.values())


def _validate_id(id_: object) -> None:
    if not isinstance(id_, str) or not id_:
        raise ValueError(
            f"link_templates: 'id' must be a non-empty string, got {id_!r}"
        )
    try:
        regex = re.compile(id_)
        # Some valid regexes, such as `(?i)a`, cannot be part of a larger one.
        re.compile(f"(?:{id_})")
    except re.error as err:
        raise ValueError(
            f"link_templates: 'id' is not a valid regex, got {id_!r}: {err}"
        ) from err
    if regex.groups:
        raise ValueError(
            "link_templates: 'id' must not contain capturing groups, use (?:...) "
            f"instead of (...), got {id_!r}"
        )
    if regex.fullmatch(""):
        raise ValueError(f"link_templates: 'id' must not match empty text, got {id_!r}")
