import pytest
from markdown import markdown

TEMPLATES = [
    {"prefix": "GH#", "url": "https://gh.test/<id>"},
    {"prefix": "GH#PR", "url": "https://gh.test/pull/<id>"},
    {"prefix": "TAG-", "url": "https://tag.test/TAG-<id>?q=<id>"},
    {"prefix": "#", "url": "https://hash.test/<id>"},
]


def render(text, templates=TEMPLATES, extensions=()):
    return markdown(
        text,
        extensions=["link_templates", *extensions],
        extension_configs={"link_templates": {"templates": templates}},
    )


def gh(id_):
    return f'<a href="https://gh.test/{id_}">GH#{id_}</a>'


def tag(id_):
    return f'<a href="https://tag.test/TAG-{id_}?q={id_}">TAG-{id_}</a>'


@pytest.mark.parametrize(
    "text, expected",
    [
        ("GH#1", gh(1)),
        ("x GH#1 y GH#2, GH#1.", f"x {gh(1)} y {gh(2)}, {gh(1)}."),
        ("(GH#1)", f"({gh(1)})"),
        ("[GH#1]", f"[{gh(1)}]"),
        ("TAG-1", tag(1)),
        ("TAG-Ab12_3-4", tag("Ab12_3-4")),
        # Punctuation after the ID is not part of it
        ("GH#1- x", f"{gh(1)}- x"),
        ("GH#1--x", f"{gh(1)}--x"),
        # The longest prefix wins
        ("GH#PR5", '<a href="https://gh.test/pull/5">GH#PR5</a>'),
        # A prefix made only of punctuation
        ("see #12", 'see <a href="https://hash.test/12">#12</a>'),
        # Emphasis
        ("_GH#1_", f"<em>{gh(1)}</em>"),
        ("**GH#1**", f"<strong>{gh(1)}</strong>"),
    ],
)
def test_linked(text, expected):
    assert render(text) == f"<p>{expected}</p>"


@pytest.mark.parametrize(
    "text, expected",
    [
        # Not at a word boundary, or a different case
        ("MYTAG-1", "MYTAG-1"),
        ("tag-1", "tag-1"),
        ("TAG-", "TAG-"),
        # Code and escapes
        ("`GH#1`", "<code>GH#1</code>"),
        (r"GH\#1", "GH#1"),
        # HTML entities
        ("&#169;", "&#169;"),
        # Existing links and images
        ("[GH#1](/x)", '<a href="/x">GH#1</a>'),
        ("[see **GH#1** here](/x)", '<a href="/x">see <strong>GH#1</strong> here</a>'),
        ("[GH#1]\n\n[GH#1]: /x", '<a href="/x">GH#1</a>'),
        ("![GH#1](/x.png)", '<img alt="GH#1" src="/x.png" />'),
        # URLs and paths
        ("https://x.test/?q=TAG-1", "https://x.test/?q=TAG-1"),
        ("https://x.test/a#b", "https://x.test/a#b"),
        ("x...https://x.test/?q=TAG-1", "x...https://x.test/?q=TAG-1"),
        ("docs/TAG-1", "docs/TAG-1"),
    ],
)
def test_not_linked(text, expected):
    assert render(text) == f"<p>{expected}</p>"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("GH#12, GH#1.", f"{gh(12)}, {gh(1)}."),
        ("GH#1-x", f"{gh(1)}-x"),
        # The whole ID must match
        ("GH#12s", "GH#12s"),
        ("GH#x", "GH#x"),
        ("V-1.2.", '<a href="https://v.test/1.2">V-1.2</a>.'),
        ("V-dev", '<a href="https://v.test/dev">V-dev</a>'),
        # Templates without an ID regex keep the default
        ("TAG-a-1", tag("a-1")),
    ],
)
def test_id(text, expected):
    templates = [
        {"prefix": "GH#", "url": "https://gh.test/<id>", "id": "[0-9]+"},
        {
            "prefix": "V-",
            "url": "https://v.test/<id>",
            "id": r"[0-9]+(?:\.[0-9]+)*|dev",
        },
        {"prefix": "TAG-", "url": "https://tag.test/TAG-<id>?q=<id>"},
    ]
    assert render(text, templates=templates) == f"<p>{expected}</p>"


@pytest.mark.parametrize(
    "id_, message",
    [
        (1, "'id' must be a non-empty string"),
        ("", "'id' must be a non-empty string"),
        ("[0-9", "not a valid regex"),
        ("(?i)a", "not a valid regex"),
        ("a)(?:b", "not a valid regex"),
        ("([0-9]+)", "capturing groups"),
        ("[0-9]*", "empty text"),
    ],
)
def test_invalid_id(id_, message):
    with pytest.raises(ValueError, match=message):
        render("x", [{"prefix": "GH#", "url": "https://x.test/<id>", "id": id_}])


def test_continues_after_skipped_text():
    text = "GH#1 https://x.test/TAG-1 GH#2 `GH#3` GH#4"
    expected = f"<p>{gh(1)} https://x.test/TAG-1 {gh(2)} <code>GH#3</code> {gh(4)}</p>"
    assert render(text) == expected


def test_code_block():
    assert render("    GH#1") == "<pre><code>GH#1\n</code></pre>"


@pytest.mark.parametrize("attrs", ["{ #TAG-1 }", '{ .c title="GH#1" }', "{: .TAG-1 }"])
def test_attr_list(attrs):
    result = render(f"## Title {attrs}", extensions=["attr_list"])
    assert result.startswith("<h2 ")
    assert result.endswith(">Title</h2>")
    assert "<a " not in result


def test_heading_id_and_toc_label():
    result = render("[TOC]\n\n# Fix GH#1", extensions=["toc"])
    assert f'<h1 id="fix-gh1">Fix {gh(1)}</h1>' in result
    assert '<a href="#fix-gh1">Fix GH#1</a>' in result


def test_pymdownx():
    extensions = ["magiclink", "superfences", "betterem", "smartsymbols", "tilde"]
    result = render(
        "~~GH#1~~ _GH#2_ https://x.test/TAG-1\n\n```\nGH#3\n```",
        extensions=[f"pymdownx.{name}" for name in extensions],
    )
    assert f"<del>{gh(1)}</del> <em>{gh(2)}</em>" in result
    assert '<a href="https://x.test/TAG-1">https://x.test/TAG-1</a>' in result
    assert result.count("<a ") == 3


@pytest.mark.parametrize(
    "templates, message",
    [
        ([], "non-empty list"),
        ({"GH#": "https://x.test/<id>"}, "non-empty list"),
        (["GH#"], "must have the keys"),
        ([{"prefix": "GH#"}], "must have the keys"),
        ([{"prefix": "", "url": "https://x.test/<id>"}], "'prefix' must be"),
        ([{"prefix": "GH#", "url": "https://x.test/<num>"}], "'url' must be"),
        ([{"prefix": "GH#", "url": "https://x.test/<id>"}] * 2, "duplicate prefix"),
    ],
)
def test_invalid_config(templates, message):
    with pytest.raises(ValueError, match=message):
        render("x", templates=templates)
