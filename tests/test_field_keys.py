"""
The index protocol under bound keys (ADR 0013) and the placement of the index types (ADR 0014).

A configuration binds each field of the index protocol to a key of the members under
``indexes.field_keys``; the generator renders, sorts and checks each key as its field. The type of
an index follows ``indexes.index_type_locations``, else its declared type, else
``indexes.default_index_type``, else the built-in type ``plain``.
"""

from __future__ import annotations

import re
import textwrap
from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.issues import Issue
from anagraphe_read._indexes.fields import RETIRED_MEMBER_KEYS

from anagraphe.configuration import load_config
from anagraphe.indexes.retired import RETIRED_KEYS
from anagraphe.indexes.service import RunResult, run
from anagraphe.refactor import MoveService

#: A rendered entry: its link target.
ENTRY = re.compile(r"^\s*- \[[^\]]*\]\(([^)]+)\)", re.M)
#: The binding of a repository that keeps the former keys of the description and the details.
FORMER = "field_keys: {description: purpose, details: contribution}\n"


def _write(path: Path, text: str) -> None:
    """Write one fixture file after creating its parent directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _markdown(data: dict[str, Any], body: str) -> str:
    """Return a Markdown file with a frontmatter and a body."""
    return f"---\n{yaml.safe_dump(data, sort_keys=False)}---\n\n{body}"


def _type(root: Path, name: str, mode: str = "registry", **keys: Any) -> None:
    """Write the index-type schema of one type."""
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"{name}.schema.yaml",
        "type": "object",
        "x-default-mode": mode,
        **keys,
    }
    _write(root / "config" / "index-types" / f"{name}.schema.yaml", yaml.safe_dump(schema))


def _repository(root: Path, configuration: str = "", schema: dict[str, Any] | None = None) -> None:
    """Create a repository of the type module, with the given keys of the section indexes."""
    _type(root, "module")
    if schema is not None:
        _write(root / "config" / "metadata.schema.yml", yaml.safe_dump(schema))
        configuration = "metadata_schema: config/metadata.schema.yml\n" + configuration
    _write(
        root / "anagraphe.yml",
        "_schema: anagraphe:configuration@4\nindexes:\n  entry_point: _index.md\n"
        "  index_types: config/index-types\n  inspect_git: false\n"
        + textwrap.indent(configuration, "  "),
    )


def _index(root: Path, groups: list[dict[str, Any]], folder: str = "m", **keys: Any) -> None:
    """Write the index of a folder with its groups and its region."""
    data = {"aliases": ["Module"], "groups": groups, **keys}
    _write(
        root / folder / "_index.md",
        _markdown(data, "# Module\n\n<!-- index groups -->\n<!-- /index -->\n"),
    )


def _note(root: Path, name: str, index_key: str = "index", **keys: Any) -> None:
    """Write one member of the folder ``m``, titled by its name."""
    title = name.removesuffix(".md").capitalize()
    data = {index_key: "[Module](m/_index.md)", "aliases": [title], **keys}
    _write(root / "m" / name, _markdown(data, f"# {title}\n"))


def _run(root: Path, mode: str = "check") -> RunResult:
    """Run one command over the fixture repository."""
    config = load_config(root, root / "anagraphe.yml").indexes
    assert config is not None
    return run(root, config, mode)  # type: ignore[arg-type]


def _found(result: RunResult, kind: str) -> list[Issue]:
    """Return the issues of one kind."""
    return [issue for issue in result.issues if issue.kind == kind]


def _region(root: Path, folder: str = "m") -> str:
    """Return the text of the region of groups of an index."""
    text = (root / folder / "_index.md").read_text(encoding="utf-8")
    return text.split("<!-- index groups -->\n")[1].split("<!-- /index -->")[0]


# --- Rendering and sorting under bound keys -------------------------------------------------------


def test_a_bound_key_renders_as_its_field(tmp_path: Path) -> None:
    """Under the former binding, purpose renders after the title and contribution below it."""
    _repository(tmp_path, FORMER)
    _index(tmp_path, [{"id": "*", "show": ["purpose", "contribution", "kind"]}])
    _note(tmp_path, "a.md", purpose="derives the bound", contribution=["the value"], kind="lemma")
    assert _run(tmp_path, "write").blocking_count == 0
    assert _region(tmp_path) == "- [A](a.md): derives the bound (lemma)\n  - the value\n"


def test_an_unbound_name_keeps_the_generic_rendering(tmp_path: Path) -> None:
    """Under the default keys, purpose is a key like any other, shown in parentheses."""
    _repository(tmp_path)
    _index(tmp_path, [{"id": "*", "show": ["purpose", "description"]}])
    _note(tmp_path, "a.md", purpose="old", description="derives the bound")
    _run(tmp_path, "write")
    assert _region(tmp_path) == "- [A](a.md): derives the bound (old)\n"


def test_the_key_bound_to_the_date_sorts_by_date(tmp_path: Path) -> None:
    """The key bound to date sorts by date, a date opening the file name standing in."""
    _repository(tmp_path, "field_keys: {date: created}\n")
    _index(tmp_path, [{"id": "*", "sort": "created"}])
    _note(tmp_path, "a.md", created="2003-01-01")
    _note(tmp_path, "2001-05-05_b.md")
    _note(tmp_path, "c.md", created="2002-01-01")
    assert _run(tmp_path, "write").blocking_count == 0
    assert ENTRY.findall(_region(tmp_path)) == ["2001-05-05_b.md", "c.md", "a.md"]


def test_the_control_block_shows_the_bound_keys(tmp_path: Path) -> None:
    """The control block lists the expected files and admits the keys bound to displayed fields."""
    _repository(tmp_path, FORMER + "default_index_type: module\n")
    _type(tmp_path, "module", **{"x-expected-files": [{"name": "TODO.md"}]})
    _write(
        tmp_path / "m" / "_index.md",
        _markdown(
            {"aliases": ["Module"]},
            "# Module\n\n<!-- index control show=purpose -->\n<!-- /index -->\n",
        ),
    )
    _write(tmp_path / "m" / "TODO.md", _markdown({"aliases": ["Tasks"], "purpose": "plans"}, ""))
    result = _run(tmp_path, "write")
    assert not _found(result, "malformed-block")
    text = (tmp_path / "m" / "_index.md").read_text(encoding="utf-8")
    assert "- [Tasks](TODO.md): plans\n" in text


def test_a_control_block_naming_an_unbound_key_is_malformed(tmp_path: Path) -> None:
    """A key bound to no displayed field is a problem of the marker."""
    _repository(tmp_path)
    _write(
        tmp_path / "m" / "_index.md",
        _markdown(
            {"aliases": ["Module"]}, "<!-- index control show=purpose -->\n<!-- /index -->\n"
        ),
    )
    found = _found(_run(tmp_path), "malformed-block")
    assert [issue.detail for issue in found] == [
        "show names a key bound to no displayed field: purpose; the keys are description, "
        "status, blocked_by, details"
    ]


# --- Checks under bound keys ----------------------------------------------------------------------


def test_the_checks_name_and_locate_the_bound_keys(tmp_path: Path) -> None:
    """A missing description, title or index is reported under its bound key."""
    _repository(tmp_path, "field_keys: {description: purpose, title: name, index: parent}\n")
    _index(tmp_path, [{"id": "*", "show": ["purpose"]}])
    _write(
        tmp_path / "m" / "a.md",
        _markdown({"parent": "[Other](n/_index.md)", "purpose": ""}, "# A\n"),
    )
    result = _run(tmp_path)
    found = {
        issue.kind: (issue.detail, issue.locus)
        for issue in result.issues
        if issue.kind in ("missing-description", "missing-alias", "index-location")
    }
    assert found == {
        "missing-description": (
            "the group displays purpose, which the file does not declare",
            "/purpose",
        ),
        "missing-alias": ("a listed file declares no name, which holds its title", "/name"),
        "index-location": (
            "parent names n/_index.md, whereas the file is listed by m/_index.md",
            "/parent",
        ),
    }


def test_a_rebound_successor_key_is_checked(tmp_path: Path) -> None:
    """The key bound to superseded_by needs an archived status under the key bound to status."""
    _repository(
        tmp_path,
        "field_keys: {status: state, superseded_by: replaced_by}\narchived_statuses: [archived]\n",
    )
    _index(tmp_path, [{"id": "*"}])
    _note(tmp_path, "a.md", description="a", state="new", replaced_by="[B](m/b.md)")
    _note(tmp_path, "b.md", description="b", state="archived")
    found = _found(_run(tmp_path), "unarchived-superseded")
    assert [(issue.rel, issue.locus) for issue in found] == [("m/a.md", "/replaced_by")]
    assert found[0].detail.startswith("replaced_by belongs to an archived note")


def test_without_a_description_an_unassigned_member_is_unplaced(tmp_path: Path) -> None:
    """A removed description leaves no unmigrated state: an unassigned member is unplaced."""
    _repository(tmp_path, "field_keys: {description: null}\n")
    _index(tmp_path, [{"id": "minors", "where": {"kind": "minor"}}])
    _note(tmp_path, "a.md", kind="major")
    result = _run(tmp_path)
    assert [issue.rel for issue in _found(result, "unplaced-member")] == ["m/a.md"]
    assert not _found(result, "unmigrated-member")


# --- The configuration ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("configuration", "message"),
    [
        (
            "field_keys: {status: null, superseded_by: null}\narchived_statuses: [archived]\n",
            "indexes.archived_statuses reads the field status",
        ),
        (
            "field_keys: {role: null}\nunlisted_roles: [log]\n",
            "indexes.unlisted_roles reads the field role",
        ),
        (
            "field_keys: {blocked_by: null}\ntask_states: tasks.yml\n",
            "indexes.task_states reads the field blocked_by",
        ),
    ],
)
def test_a_setting_reading_a_removed_field_is_rejected(
    tmp_path: Path, configuration: str, message: str
) -> None:
    """A setting that reads a field fails when the field keys remove that field."""
    _repository(tmp_path, configuration)
    _write(tmp_path / "tasks.yml", "first: false\n")
    with pytest.raises(ConfigurationError, match=message):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


def test_archived_statuses_are_bounded_by_the_key_bound_to_the_status(tmp_path: Path) -> None:
    """An archived status lies in the enumeration of the key bound to status."""
    schema = {"properties": {"state": {"enum": ["new", "archived"]}, "status": {"enum": ["x"]}}}
    _repository(tmp_path, "field_keys: {status: state}\narchived_statuses: [old]\n", schema)
    with pytest.raises(ConfigurationError, match="outside the enumeration of state"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


def test_an_undeclared_key_is_a_warning_silenced_by_its_removal(tmp_path: Path) -> None:
    """Each effective key that the metadata schema does not declare yields a warning."""
    declared = ["index", "aliases", "id", "role", "status", "superseded_by", "date"]
    schema = {"properties": {key: {} for key in [*declared, "purpose"]}}
    _repository(tmp_path, "field_keys: {description: purpose}\n", schema)
    _index(tmp_path, [{"id": "*"}])
    found = _found(_run(tmp_path), "undeclared-field-key")
    assert [(issue.rel, issue.blocking) for issue in found] == [
        ("config/metadata.schema.yml", False),
        ("config/metadata.schema.yml", False),
    ]
    assert [issue.detail.split(";")[0] for issue in found] == [
        "the metadata schema declares no key details, which holds the field details",
        "the metadata schema declares no key blocked_by, which holds the field blocked_by",
    ]
    _repository(
        tmp_path, "field_keys: {description: purpose, details: null, blocked_by: null}\n", schema
    )
    assert not _found(_run(tmp_path), "undeclared-field-key")


def test_the_read_and_the_command_line_retire_the_same_member_keys() -> None:
    """The keys that a field may not bind are the member keys that ADR 0002 retires."""
    member_keys = {entry.key for entry in RETIRED_KEYS if entry.scope in ("member", "note")}
    assert RETIRED_MEMBER_KEYS == member_keys


# --- The placement of the index types -------------------------------------------------------------


def test_a_location_fixes_the_type_and_reports_a_contrary_declaration(tmp_path: Path) -> None:
    """A location fixes the type of an index; an index declaring another type is reported."""
    _repository(tmp_path, "index_type_locations: {'m/_index.md': series}\n")
    _type(tmp_path, "series", "sequence")
    _index(tmp_path, [{"id": "*"}], index_type="module")
    _note(tmp_path, "a.md", description="a")
    result = _run(tmp_path)
    assert [issue.detail for issue in _found(result, "index-type")] == [
        "the location m/_index.md fixes the type series"
    ]
    # The type series orders by sequence, so a group without a source of order is reported.
    assert _found(result, "missing-sequence")


def test_the_metadata_of_an_index_is_checked_against_its_type(tmp_path: Path) -> None:
    """A key of an index breaking the schema of its type is reported at the key, and blocks."""
    _repository(tmp_path, "default_index_type: module\n")
    _type(tmp_path, "module", properties={"website": {"type": "string", "pattern": "^https?://"}})
    _index(tmp_path, [{"id": "*"}], website="example.org")
    _note(tmp_path, "a.md", description="a")
    result = _run(tmp_path)
    found = _found(result, "index-schema")
    assert [(issue.detail, issue.locus) for issue in found] == [
        ("website: 'example.org' does not match '^https?://'", "/website")
    ]
    assert all(issue.blocking for issue in found)


def test_an_index_without_a_region_is_typed_and_checked(tmp_path: Path) -> None:
    """The type and the metadata belong to the index, so an index without a region is checked."""
    _repository(tmp_path, "index_type_locations: {'m/_index.md': module}\n")
    _type(tmp_path, "module", properties={"website": {"type": "string"}})
    _write(
        tmp_path / "m" / "_index.md",
        _markdown({"aliases": ["Module"], "index_type": "series", "website": 1}, "# Module\n"),
    )
    result = _run(tmp_path)
    assert [issue.detail for issue in _found(result, "index-type")] == [
        "unknown index type: series"
    ]
    # The location still fixes the type module, whose schema the metadata breaks.
    assert [issue.detail for issue in _found(result, "index-schema")] == [
        "website: 1 is not of type 'string'"
    ]


def test_without_a_default_an_index_takes_the_plain_registry(tmp_path: Path) -> None:
    """An index outside every location and declaring no type takes plain, a registry."""
    _repository(tmp_path)
    _type(tmp_path, "module", "sequence")
    _index(tmp_path, [{"id": "*"}])
    _note(tmp_path, "b.md", description="b")
    _note(tmp_path, "a.md", description="a")
    result = _run(tmp_path, "write")
    assert result.blocking_count == 0
    assert ENTRY.findall(_region(tmp_path)) == ["a.md", "b.md"]


def test_a_type_composes_a_part_of_another_folder(tmp_path: Path) -> None:
    """A type of one folder composes, by absolute $ref, a part that another folder holds."""
    dialect = "https://json-schema.org/draft/2020-12/schema"
    part = {
        "$schema": dialect,
        "$id": "https://owner.org/base.schema.yaml",
        "type": "object",
        "x-expected-files": [{"name": "TODO.md"}],
    }
    kind = {
        "$schema": dialect,
        "$id": "https://consumer.org/module.schema.yaml",
        "type": "object",
        "x-default-mode": "registry",
        "allOf": [{"$ref": "https://owner.org/base.schema.yaml"}],
    }
    _write(tmp_path / "owner" / "base.schema.yaml", yaml.safe_dump(part))
    _write(tmp_path / "consumer" / "module.schema.yaml", yaml.safe_dump(kind))
    _write(
        tmp_path / "anagraphe.yml",
        "_schema: anagraphe:configuration@4\nindexes:\n  entry_point: _index.md\n"
        "  index_types: [owner, consumer]\n  default_index_type: module\n  inspect_git: false\n",
    )
    _write(
        tmp_path / "m" / "_index.md",
        _markdown({"aliases": ["Module"]}, "<!-- index control -->\n<!-- /index -->\n"),
    )
    _write(tmp_path / "m" / "TODO.md", _markdown({"aliases": ["Tasks"]}, ""))
    assert _run(tmp_path, "write").blocking_count == 0
    assert "- [Tasks](TODO.md)\n" in (tmp_path / "m" / "_index.md").read_text(encoding="utf-8")


def test_an_absent_expected_file_is_no_longer_reported(tmp_path: Path) -> None:
    """The files that a folder requires belong to a layout tool, so an absent one raises none."""
    _repository(tmp_path, "default_index_type: module\n")
    _type(tmp_path, "module", **{"x-expected-files": [{"name": "TODO.md"}]})
    _index(tmp_path, [{"id": "*"}])
    _note(tmp_path, "a.md", description="a")
    assert _run(tmp_path, "write").blocking_count == 0


# --- Moves ----------------------------------------------------------------------------------------


class FileMover:
    """Rename with the file system only, so that the test needs no Git repository."""

    def move(self, root: Path, old: str, new: str) -> None:
        (root / new).parent.mkdir(parents=True, exist_ok=True)
        (root / old).rename(root / new)


def test_a_move_rewrites_the_key_bound_to_the_index(tmp_path: Path) -> None:
    """A moved file points the key bound to index at its new index, titled by the bound title."""
    _repository(tmp_path, "field_keys: {index: parent, title: name}\n")
    for folder, title in (("m", "Module"), ("n", "Next")):
        _write(
            tmp_path / folder / "_index.md",
            _markdown({"name": title, "groups": [{"id": "*"}]}, f"# {title}\n"),
        )
    _note(tmp_path, "a.md", index_key="parent")
    config = load_config(tmp_path, tmp_path / "anagraphe.yml")
    service = MoveService(tmp_path, config, "anagraphe.yml", FileMover())
    service.apply(service.plan("m/a.md", "n/a.md"))
    moved = (tmp_path / "n" / "a.md").read_text(encoding="utf-8")
    assert yaml.safe_load(moved.split("---\n")[1])["parent"] == "[Next](n/_index.md)"
