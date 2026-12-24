"""Behavioral tests for the fields that a record schema marks by ``x-path`` (ADR 0021).

Each case writes a repository whose section ``targets`` names a schema registry, and reads the
issues of ``anagraphe refs check`` on its records.
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read import open_repository

from anagraphe.configuration import load_config
from anagraphe.refactor import MoveService
from anagraphe.references.service import KINDS, ReferenceChecker

#: The registry of the records, mapping one contract to its schema.
REGISTRY = "_schema: kleisis:schema-registry@2\nschemas:\n  test:note@1: schemas/note.schema.yml\n"

#: The schema of the contract: a field of each style, a definition reached through $ref, and an
#: array of marked strings.
SCHEMA = """\
type: object
properties:
  _schema: {type: string}
  status: {type: string}
  source: {type: string, x-path: root}
  near: {type: string, x-path: relative}
  local: {type: string, x-path: {base: notes}}
  cover: {$ref: '#/$defs/file'}
  figures:
    type: array
    items: {type: string, x-path: root}
  title: {type: string}
$defs:
  file: {type: string, x-path: root}
"""

#: The files that the records cite.
CITED = {
    "notes/b.md": "# Target\n\nA claim holds. ^claim\n",
    "notes/c.md": "# Other\n",
    "fig/plot.png": "png",
}


def _write(root: Path, files: dict[str, str]) -> None:
    """Write fixture files below a repository root."""
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _repository(
    root: Path,
    files: dict[str, str],
    schema: str = SCHEMA,
    section: str = "targets",
    **references: Any,
) -> None:
    """Write the registry, the schema, the cited files, the given files and a configuration
    declaring the registry under a section and the section references."""
    declared = {
        "_schema": "anagraphe:configuration@4",
        section: {
            "records": {"registry": "registry.yml"},
            **({"index": "_index.md"} if section == "bindings" else {}),
        },
        "references": references,
    }
    _write(
        root,
        {
            "registry.yml": REGISTRY,
            "schemas/note.schema.yml": schema,
            "anagraphe.yml": yaml.safe_dump(declared),
            **CITED,
            **files,
        },
    )


def _issues(root: Path) -> list[tuple[str, int | None, str, str]]:
    """Return the file, the line, the kind and the target of each issue of the repository."""
    config = load_config(root, root / "anagraphe.yml").references
    assert config is not None
    return [
        (issue.rel, issue.line, issue.kind, issue.detail.split(": ")[0])
        for issue in ReferenceChecker(root, config).check().issues
    ]


def _record(**fields: Any) -> str:
    """Return a YAML record of the contract of the schema, with the given fields."""
    return yaml.safe_dump({"_schema": "test:note@1", **fields}, sort_keys=False)


def test_a_marked_field_naming_a_file_raises_nothing(tmp_path: Path) -> None:
    """A value of a marked field naming a file under the style of its mark is a valid pointer."""
    _repository(tmp_path, {"data/a.yml": _record(source="notes/b.md")})
    assert not _issues(tmp_path)


def test_a_broken_value_is_reported_at_its_line(tmp_path: Path) -> None:
    """A value naming no file is reported as broken, at the line of its field in the record, and the
    read side locates it at its column."""
    _repository(tmp_path, {"data/a.yml": _record(title="A", source="notes/gone.md")})
    assert _issues(tmp_path) == [("data/a.yml", 3, "broken", "notes/gone.md")]
    pointers = open_repository(tmp_path).references("data/a.yml")
    assert [(item.line, item.column, item.syntax, item.named) for item in pointers] == [
        (3, 9, "record-path", "notes/gone.md")
    ]


def test_a_broken_value_names_the_styles_tried(tmp_path: Path) -> None:
    """The detail of a broken value names each path style from which the check sought its file,
    the base folder of a mark included."""
    _repository(tmp_path, {"data/a.yml": _record(source="notes/gone.md", local="gone.md")})
    config = load_config(tmp_path, tmp_path / "anagraphe.yml").references
    assert config is not None
    assert [issue.detail for issue in ReferenceChecker(tmp_path, config).check().issues] == [
        "notes/gone.md: names no file, from the folder of the file nor from the repository root",
        "gone.md: names no file, from the folder of the file, from the repository root, nor from"
        " the folder notes",
    ]


def test_anchors_resolve_as_the_anchors_of_other_references(tmp_path: Path) -> None:
    """A block anchor of the cited file resolves, a missing one is reported, and a heading
    fragment is reported under the fragments of blocks alone."""
    _repository(
        tmp_path,
        {
            "data/a.yml": _record(
                source="notes/b.md#^claim", cover="notes/b.md#^gone", near="../notes/c.md#Other"
            )
        },
    )
    assert _issues(tmp_path) == [
        ("data/a.yml", 3, "broken-anchor", "notes/b.md#^gone"),
        ("data/a.yml", 4, "heading-fragment", "../notes/c.md#Other"),
    ]


def test_the_style_of_the_mark_fixes_the_style_of_the_field(tmp_path: Path) -> None:
    """Each field resolves under the style of its mark, a base folder included, and a value naming
    its file under another style breaks the convention of the field."""
    _repository(
        tmp_path,
        {
            "data/a.yml": _record(source="notes/b.md", near="../notes/b.md", local="c.md"),
            "data/b.yml": _record(source="../notes/b.md", near="notes/b.md", local="notes/c.md"),
        },
    )
    assert _issues(tmp_path) == [
        ("data/b.yml", 2, "convention", "../notes/b.md"),
        ("data/b.yml", 3, "convention", "notes/b.md"),
        ("data/b.yml", 4, "convention", "notes/c.md"),
    ]


def test_the_mark_of_a_definition_and_of_the_items_of_an_array(tmp_path: Path) -> None:
    """A mark reached through $ref, and a mark on the items of an array, mark their values."""
    _repository(
        tmp_path,
        {"data/a.yml": _record(cover="notes/gone.md", figures=["fig/plot.png", "fig/gone.png", 3])},
    )
    assert _issues(tmp_path) == [
        ("data/a.yml", 2, "broken", "notes/gone.md"),
        ("data/a.yml", 5, "broken", "fig/gone.png"),
    ]


def test_notes_and_json_and_toml_records_are_read(tmp_path: Path) -> None:
    """The frontmatter of a note, and a JSON or a TOML document, hold the fields of a record."""
    _repository(
        tmp_path,
        {
            "notes/r.md": "---\n_schema: test:note@1\nsource: notes/gone.md\n---\n# Body\n",
            "data/r.json": '{\n  "_schema": "test:note@1",\n  "source": "gone.json"\n}\n',
            "data/r.toml": '_schema = "test:note@1"\nsource = "gone.toml"\n',
        },
    )
    assert _issues(tmp_path) == [
        ("data/r.json", 3, "broken", "gone.json"),
        ("data/r.toml", 2, "broken", "gone.toml"),
        ("notes/r.md", 3, "broken", "notes/gone.md"),
    ]


def test_records_without_a_registered_contract_are_not_read(tmp_path: Path) -> None:
    """A record naming no contract, or a contract outside the registry, holds no marked field."""
    _repository(
        tmp_path,
        {
            "data/a.yml": yaml.safe_dump({"source": "notes/gone.md"}),
            "data/b.yml": yaml.safe_dump({"_schema": "test:other@1", "source": "notes/gone.md"}),
            "data/c.yml": "source: [unclosed\n",
        },
    )
    assert not _issues(tmp_path)


def test_without_a_registry_the_syntax_reads_no_file(tmp_path: Path) -> None:
    """A configuration declaring no schema registry reads no record, and counts no file for it."""
    _write(
        tmp_path,
        {
            "anagraphe.yml": yaml.safe_dump(
                {"_schema": "anagraphe:configuration@4", "references": {}}
            ),
            "data/a.yml": _record(source="notes/gone.md"),
        },
    )
    config = load_config(tmp_path, tmp_path / "anagraphe.yml").references
    assert config is not None
    report = ReferenceChecker(tmp_path, config).check()
    assert (report.processed, report.issues) == (0, ())


def test_the_registry_of_the_bindings_serves_without_targets(tmp_path: Path) -> None:
    """The schema registry declared by the section bindings serves when no section targets does."""
    _repository(tmp_path, {"data/a.yml": _record(source="notes/gone.md")}, section="bindings")
    assert _issues(tmp_path) == [("data/a.yml", 2, "broken", "notes/gone.md")]


def test_the_unlinkable_files_and_the_strictness_apply(tmp_path: Path) -> None:
    """An entry of unlinkable naming the syntax governs its pointers, and a syntax redefined to
    ignore unresolved targets reports none."""
    files = {
        "notes/old.md": "---\nstatus: archived\n---\n# Old\n",
        "data/a.yml": _record(source="notes/old.md", cover="notes/gone.md"),
    }
    _repository(
        tmp_path,
        files,
        unlinkable=[{"target": {"where": [{"status": "archived"}]}, "syntaxes": ["record-path"]}],
    )
    assert _issues(tmp_path) == [
        ("data/a.yml", 2, "unlinkable-target", "notes/old.md"),
        ("data/a.yml", 3, "broken", "notes/gone.md"),
    ]
    _repository(tmp_path, files, syntaxes={"record-path": {"unresolved": "ignore"}})
    assert not _issues(tmp_path)


def test_a_convention_rule_governs_the_syntax_when_it_names_it(tmp_path: Path) -> None:
    """A rule naming the syntax and admitting other syntaxes alone reports a marked value as a link
    format."""
    _repository(
        tmp_path,
        {"data/a.yml": _record(source="notes/b.md")},
        conventions=[{"when": {"syntaxes": ["record-path"]}, "format": ["markdown"]}],
    )
    assert _issues(tmp_path) == [("data/a.yml", 2, "link-format", "notes/b.md")]


def test_a_convention_rule_naming_no_syntax_leaves_the_syntax_out(tmp_path: Path) -> None:
    """A rule naming no syntax governs no marked value: its formats leave the syntax admitted, and
    its strictness leaves the syntax strict."""
    _repository(
        tmp_path,
        {"data/a.yml": _record(source="notes/b.md", cover="notes/gone.md")},
        conventions=[{"format": ["markdown"]}, {"strict": ["markdown"]}],
    )
    assert _issues(tmp_path) == [("data/a.yml", 3, "broken", "notes/gone.md")]


def test_the_disabled_syntax_reads_nothing(tmp_path: Path) -> None:
    """A repository disables the syntax, which then reads no record and reports no schema mark."""
    _repository(
        tmp_path,
        {"data/a.yml": _record(source="notes/gone.md")},
        schema=SCHEMA + "  bad: {type: string, x-path: nearest}\n",
        syntaxes={"record-path": {"enabled": False}},
    )
    assert not _issues(tmp_path)


@pytest.mark.parametrize(
    ("mark", "pointer", "detail"),
    [
        (
            "properties:\n  source: {type: string, x-path: nearest}\n",
            "/properties/source/x-path",
            "x-path must name styles among",
        ),
        (
            "properties:\n  source: {type: string, x-path: {base: ''}}\n",
            "/properties/source/x-path",
            "x-path must write a base folder as {base: folder}",
        ),
        ("x-path: root\nproperties: {}\n", "/x-path", "x-path marks the root of a schema"),
        (
            "properties:\n  source: {not: {x-path: root}}\n",
            "/properties/source/not/x-path",
            "x-path sits under not",
        ),
    ],
)
def test_an_invalid_mark_is_reported_in_its_schema(
    tmp_path: Path, mark: str, pointer: str, detail: str
) -> None:
    """An invalid mark is a finding of its schema, located by its pointer, and its field is left
    unread while the other records are still checked."""
    _repository(
        tmp_path,
        {"data/a.yml": _record(source="notes/gone.md"), "notes/a.md": "[x](gone.md)\n"},
        schema=mark,
    )
    config = load_config(tmp_path, tmp_path / "anagraphe.yml").references
    assert config is not None
    issues = ReferenceChecker(tmp_path, config).check().issues
    assert [(issue.rel, issue.kind) for issue in issues] == [
        ("notes/a.md", "broken"),
        ("schemas/note.schema.yml", "invalid-path-declaration"),
    ]
    assert issues[1].locus == pointer
    assert issues[1].detail.startswith(detail)
    assert "invalid-path-declaration" in {kind.kind for kind in KINDS}


class FileMover:
    """Rename with the file system."""

    def move(self, root: Path, old: str, new: str) -> None:
        (root / new).parent.mkdir(parents=True, exist_ok=True)
        (root / old).rename(root / new)


def test_a_move_rewrites_a_marked_value(tmp_path: Path) -> None:
    """Moving a cited file rewrites the value of the marked field in its style."""
    _repository(
        tmp_path, {"data/a.yml": _record(source="notes/b.md#^claim", near="../fig/plot.png")}
    )
    service = MoveService(
        tmp_path, load_config(tmp_path, tmp_path / "anagraphe.yml"), "anagraphe.yml", FileMover()
    )
    service.apply(service.plan("notes/b.md", "archive/b.md"))
    service.apply(service.plan("fig/plot.png", "figures/plot.png"))
    assert yaml.safe_load((tmp_path / "data/a.yml").read_text(encoding="utf-8")) == {
        "_schema": "test:note@1",
        "source": "archive/b.md#^claim",
        "near": "../figures/plot.png",
    }
    assert not _issues(tmp_path)


def _typed_record(suffix: str, **fields: str) -> str:
    """Return a record of the contract of the schema in the syntax of a file suffix."""
    values = {"_schema": "test:note@1", **fields}
    if suffix == "json":
        return json.dumps(values, indent=2) + "\n"
    if suffix == "toml":
        return "".join(f"{key} = {json.dumps(value)}\n" for key, value in values.items())
    if suffix == "md":
        return f"---\n{yaml.safe_dump(values, sort_keys=False)}---\n# Body\n"
    return yaml.safe_dump(values, sort_keys=False)


def _typed_fields(path: Path) -> dict[str, Any]:
    """Return the fields of a record written by :func:`_typed_record`."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        return dict(json.loads(text))
    if path.suffix == ".toml":
        return tomllib.loads(text)
    if path.suffix == ".md":
        return dict(yaml.safe_load(text.split("---\n")[1]))
    return dict(yaml.safe_load(text))


def _mover(root: Path) -> MoveService:
    """Return the move service of a repository written by :func:`_repository`."""
    return MoveService(
        root, load_config(root, root / "anagraphe.yml"), "anagraphe.yml", FileMover()
    )


@pytest.mark.parametrize("suffix", ["yml", "md", "json", "toml"])
def test_a_move_keeps_the_style_of_the_mark(tmp_path: Path, suffix: str) -> None:
    """A move rewrites a marked value in the style of its mark, as the check resolves it: a value
    marked root stays root though a file of the same path lies in the folder of the record, a value
    marked by a base folder that no convention declares is rewritten under that base, and the
    fragment of the value is kept."""
    record = f"data/r.{suffix}"
    _repository(
        tmp_path,
        {
            "data/notes/b.md": "# Near\n",
            record: _typed_record(suffix, source="notes/b.md#^claim", local="c.md"),
        },
    )
    service = _mover(tmp_path)
    service.apply(service.plan("notes/b.md", "archive/b.md"))
    service.apply(service.plan("notes/c.md", "notes/sub/c.md"))
    fields = _typed_fields(tmp_path / record)
    assert (fields["source"], fields["local"]) == ("archive/b.md#^claim", "sub/c.md")
    assert not _issues(tmp_path)


def test_a_move_leaves_a_value_naming_its_file_under_the_mark(tmp_path: Path) -> None:
    """Moving a file that a marked value names only under another style leaves the value, since the
    value names its file under the style of its mark."""
    _repository(
        tmp_path,
        {"data/notes/b.md": "# Near\n", "data/a.yml": _record(source="notes/b.md")},
    )
    service = _mover(tmp_path)
    plan = service.plan("data/notes/b.md", "data/other/b.md")
    assert not plan.pointer_edits
    service.apply(plan)
    assert yaml.safe_load((tmp_path / "data/a.yml").read_text(encoding="utf-8"))["source"] == (
        "notes/b.md"
    )
    assert not _issues(tmp_path)


def test_a_move_edits_no_value_that_the_text_does_not_spell(tmp_path: Path) -> None:
    """A JSON value spelled with an escape is located inexactly, at the start of its document, so a
    move leaves the document unedited instead of overwriting its first characters."""
    text = '{\n  "_schema": "test:note@1",\n  "source": "notes\\/b.md"\n}\n'
    _repository(tmp_path, {"data/r.json": text})
    service = _mover(tmp_path)
    plan = service.plan("notes/b.md", "archive/b.md")
    assert "data/r.json" not in plan.texts
