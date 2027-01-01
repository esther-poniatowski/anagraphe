"""
The mentions of a file: each path written in a syntax or bare, counted once, with its readings.

Each planted file names the absent folder ``gone/`` in one form of pointer. Each test compares the
complete list of mentions of one file, so that a path found twice, or missed, fails it.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from anagraphe_read import Mention, RepositoryReader, open_repository

CONFIGURATION = """\
_schema: anagraphe:configuration@4
targets:
  records: {registry: registry.yml}
references:
  syntaxes:
    python:
      when: {types: [py]}
      pattern: "[\\"'](?P<target>[\\\\w./-]+/[\\\\w.-]+)[\\"']"
      unresolved: ignore
"""
FILES = {
    "anagraphe.yml": CONFIGURATION,
    "registry.yml": (
        "_schema: kleisis:schema-registry@2\nschemas:\n  test:note@1: schemas/note.schema.yml\n"
    ),
    "schemas/note.schema.yml": (
        "type: object\nproperties:\n  _schema: {type: string}\n"
        "  source: {type: string, x-path: root}\n"
    ),
    "docs/other.md": "# Other\n",
    "docs/note.md": (
        "# Note\n\n"
        "A [link](../gone/a.md), a wikilink [[gone/b]], a code span `gone/c.md`, and gone/ in\n"
        "prose. An [existing note](other.md), and https://example.org/gone/d.md.\n"
    ),
    "tex/main.tex": "\\documentclass{article}\n\\begin{document}\n\\input{../gone/e}\n\\end{document}\n",
    "notes/record.md": "---\n_schema: test:note@1\nsource: gone/f.md\n---\n# Record\n",
    "scripts/run.py": 'PATH = "gone/g.txt"\n',
    "config/settings.yml": "output: gone/h/\n",
    "README.md": "The notes lie in docs/.\n",
}


@pytest.fixture(name="reader")
def _reader(tmp_path: Path) -> RepositoryReader:
    """Write the planted repository, and open it."""
    for rel, text in FILES.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return open_repository(tmp_path)


def summary(mentions: tuple[Mention, ...]) -> list[tuple[str, str, str | None, tuple[str, ...]]]:
    """Return the syntax, the raw text, the target and the readings of each mention."""
    return [(item.syntax, item.raw, item.target, item.readings) for item in mentions]


def test_each_form_of_a_note_is_one_mention(reader: RepositoryReader) -> None:
    """A link, a wikilink, a code span and a bare path each count once, and a URL not at all."""
    assert summary(reader.mentions("docs/note.md")) == [
        ("markdown", "../gone/a.md", None, ("gone/a.md",)),
        ("wikilink", "gone/b", None, ("docs/gone/b", "gone/b")),
        ("code", "gone/c.md", None, ("docs/gone/c.md", "gone/c.md")),
        ("bare", "gone/", None, ("docs/gone", "gone")),
        ("markdown", "other.md", "docs/other.md", ("docs/other.md",)),
    ]


def test_a_latex_input_is_read_from_its_compile_folder(reader: RepositoryReader) -> None:
    """An input naming no file is one mention, read from the folder of its main document."""
    assert summary(reader.mentions("tex/main.tex")) == [
        ("latex", "../gone/e", None, ("gone/e",)),
    ]


def test_a_marked_field_of_a_record_is_one_mention(reader: RepositoryReader) -> None:
    """A field marked by `x-path` is a mention of its syntax, in the region of the metadata."""
    mentions = reader.mentions("notes/record.md")
    assert summary(mentions) == [
        ("record-path", "gone/f.md", None, ("notes/gone/f.md", "gone/f.md")),
    ]
    assert mentions[0].region == "metadata"


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("scripts/run.py", [("python", "gone/g.txt", None, ("scripts/gone/g.txt", "gone/g.txt"))]),
        ("config/settings.yml", [("bare", "gone/h/", None, ("config/gone/h", "gone/h"))]),
        ("README.md", [("bare", "docs/", "docs", ("docs",))]),
    ],
    ids=["declared-syntax", "bare-value", "existing-folder"],
)
def test_a_path_outside_the_syntaxes_is_one_mention(
    reader: RepositoryReader, path, expected
) -> None:
    """A declared syntax takes its paths; a bare path counts elsewhere, an existing one alone."""
    assert summary(reader.mentions(path)) == expected


def test_the_position_of_a_mention_is_its_first_character(reader: RepositoryReader) -> None:
    """The line and the column locate the mention as the pointers locate a target."""
    bare = [item for item in reader.mentions("docs/note.md") if item.syntax == "bare"][0]
    assert (bare.source, bare.line, bare.column) == ("docs/note.md", 3, 77)


def test_a_mention_leaving_the_repository_has_no_reading(tmp_path: Path) -> None:
    """A relative path climbing above the root names no path of the repository."""
    (tmp_path / "a.md").write_text("See `../../outside/x.md`.\n", encoding="utf-8")
    assert summary(open_repository(tmp_path).mentions("a.md")) == [
        ("code", "../../outside/x.md", None, ()),
    ]


def test_a_name_too_long_for_the_system_names_no_file(tmp_path: Path) -> None:
    """A bare token longer than a file name may be is read, and names no file."""
    token = "a" * 300 + ".svg"
    (tmp_path / "icon.svg").write_text(f'<path d="M {token}"/>\n', encoding="utf-8")
    assert summary(open_repository(tmp_path).mentions("icon.svg")) == [
        ("bare", token, None, (token,)),
    ]


def test_a_link_outside_a_note_keeps_its_syntax(tmp_path: Path) -> None:
    """A Markdown link and a wikilink in a file of another type are read by their syntaxes."""
    (tmp_path / "a.txt").write_text(
        "See [a](old/x.md), [[old/w]] and old/y.md.\n", encoding="utf-8"
    )
    assert [mention.syntax for mention in open_repository(tmp_path).mentions("a.txt")] == [
        "markdown",
        "wikilink",
        "bare",
    ]


def test_the_numbers_of_a_drawing_are_no_mention(tmp_path: Path) -> None:
    """A number holds no suffix of a format, and a path in the same drawing is one mention."""
    text = '<path d="M 1.5 2.0.1 3.25-4.5"/><image href="img/a.png"/>\n'
    (tmp_path / "icon.svg").write_text(text, encoding="utf-8")
    assert summary(open_repository(tmp_path).mentions("icon.svg")) == [
        ("bare", "img/a.png", None, ("img/a.png",)),
    ]
