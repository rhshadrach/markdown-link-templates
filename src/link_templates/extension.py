"""Python Markdown integration."""

from __future__ import annotations

import re
import xml.etree.ElementTree as etree
from typing import Any

from markdown import Markdown
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor
from markdown.util import AtomicString

from link_templates.matching import LinkTemplates

# Run after code spans, escapes, links, raw HTML and emphasis (60 and above in
# Python Markdown). In particular, running before emphasis would make the ID in
# `_GH#1_` include the trailing underscore.
_PRIORITY = 45


class LinkTemplatesProcessor(InlineProcessor):
    ANCESTOR_EXCLUDES = ("a",)

    def __init__(self, templates: LinkTemplates, md: Markdown) -> None:
        super().__init__(templates.pattern, md)
        self._templates = templates

    def handleMatch(
        self, m: re.Match[str], data: str
    ) -> tuple[etree.Element | None, int, int]:
        url = self._templates.url(m)
        if url is None:
            return None, m.start(), m.end()
        link = etree.Element("a", href=url)
        # AtomicString stops other extensions from altering the link text.
        link.text = AtomicString(m[0])
        return link, m.start(), m.end()


class LinkTemplatesExtension(Extension):
    def __init__(self, **kwargs: Any) -> None:
        self.config = {
            "templates": [[], "List of templates, each with a 'prefix' and a 'url'"]
        }
        super().__init__(**kwargs)

    def extendMarkdown(self, md: Markdown) -> None:
        templates = LinkTemplates(self.getConfig("templates"))
        md.inlinePatterns.register(
            LinkTemplatesProcessor(templates, md), "link_templates", _PRIORITY
        )


def makeExtension(**kwargs: Any) -> LinkTemplatesExtension:
    return LinkTemplatesExtension(**kwargs)
