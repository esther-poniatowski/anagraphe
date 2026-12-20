"""The closure of the metadata of an index under ``indexes.closed_metadata``."""

from __future__ import annotations

import datetime
import textwrap
from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read._core.configuration import ConfigurationError

from anagraphe.configuration import load_config
from anagraphe.indexes.service import RunResult, run

#: A type adding the key ``date``.
DATED: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "dated.schema.yaml",
    "type": "object",
    "x-default-mode": "registry",
    "properties": {"date": {"type": "string", "format": "date"}},
}

#: A metadata schema declaring the universal keys at its root and the keys of each role under a
#: branch selected by the role.
METADATA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "metadata.schema.yml",
    "type": "object",
    "properties": {"role": {}, "aliases": {}, "status": {"enum": ["active", "retired"]}},
    "anyOf": [
        {"required": ["role"], "properties": {"role": {"const": "index"}}},
        {"required": ["role"], "properties": {"role": {"const": "talk"}, "day": {}}},
    ],
}


def _write(path: Path, text: str) -> None:
    """Write one fixture file after creating its parent directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _repository(
    root: Path,
    metadata: dict[str, Any] | None = METADATA,
    closed: Any = True,
    index_type: dict[str, Any] | None = None,
) -> None:
    """Create a repository of the type ``dated``, with the metadata schema, closure and schema of
    the type given."""
    schema = DATED if index_type is None else index_type
    _write(root / "config" / "index-types" / "dated.schema.yaml", yaml.safe_dump(schema))
    section = "entry_point: _index.md\nindex_types: config/index-types\n"
    section += "default_index_type: dated\ninspect_git: false\n"
    if metadata is not None:
        _write(root / "config" / "metadata.schema.yml", yaml.safe_dump(metadata))
        section += "metadata_schema: config/metadata.schema.yml\n"
    if closed is not None:
        section += f"closed_metadata: {yaml.safe_dump(closed).splitlines()[0]}\n"
    _write(
        root / "anagraphe.yml",
        "_schema: anagraphe:configuration@4\nindexes:\n" + textwrap.indent(section, "  "),
    )


def _index(root: Path, **keys: Any) -> None:
    """Write the index of the folder ``m`` with the given frontmatter keys."""
    data = {"role": "index", "aliases": ["Module"], "groups": [{"id": "*"}], **keys}
    text = f"---\n{yaml.safe_dump(data, sort_keys=False)}---\n\n# Module\n"
    _write(root / "m" / "_index.md", text)


def _undeclared(root: Path) -> list[tuple[str, str]]:
    """Check the repository and return the message and locus of each undeclared key."""
    config = load_config(root, root / "anagraphe.yml").indexes
    assert config is not None
    result: RunResult = run(root, config, "check")
    return [
        (issue.detail, issue.locus)
        for issue in result.issues
        if issue.kind == "undeclared-index-key"
    ]


def test_key_that_no_schema_declares_is_reported_at_its_key(tmp_path: Path) -> None:
    """A key that neither the type nor the metadata schema declares must be reported at its key."""
    _repository(tmp_path)
    _index(tmp_path, deadline="2001-02-03")
    found = _undeclared(tmp_path)
    assert [locus for _, locus in found] == ["/deadline"]
    assert "dated" in found[0][0] and "deadline" in found[0][0]


def test_keys_of_the_type_the_root_and_the_matching_branch_are_admitted(tmp_path: Path) -> None:
    """The keys of the type, of the root of the schema and of the branch of the role must pass."""
    _repository(tmp_path)
    _index(tmp_path, status="active", index_type="dated", date="2001-02-03")
    assert _undeclared(tmp_path) == []


def test_common_keys_are_admitted_without_any_declaration(tmp_path: Path) -> None:
    """The keys that Anagraphe reads in every index must pass, though no schema declares them."""
    _repository(tmp_path)
    _index(tmp_path, index_type="dated", files=[], external=[], context_relations=[])
    assert _undeclared(tmp_path) == []


def test_key_of_the_branch_of_another_role_is_reported(tmp_path: Path) -> None:
    """A key that only the branch of another role declares must be reported."""
    _repository(tmp_path)
    _index(tmp_path, day=2)
    assert [locus for _, locus in _undeclared(tmp_path)] == ["/day"]


def test_invalid_value_of_a_type_key_leaves_the_key_declared(tmp_path: Path) -> None:
    """An invalid value must leave its key declared, since the closure reads keys alone."""
    _repository(tmp_path)
    _index(tmp_path, date="March 2001", status="unknown")
    assert _undeclared(tmp_path) == []


def test_metadata_stays_open_without_the_setting(tmp_path: Path) -> None:
    """Without closed_metadata, an index may hold any key."""
    _repository(tmp_path, closed=None)
    _index(tmp_path, deadline="2001-02-03")
    assert _undeclared(tmp_path) == []


def test_key_declared_through_a_reference_to_another_file_is_admitted(tmp_path: Path) -> None:
    """A key declared by a file that the metadata schema references by its path must pass."""
    shared: dict[str, Any] = {"$defs": {"dated": {"properties": {"deadline": {}}}}}
    _write(tmp_path / "config" / "shared.schema.yml", yaml.safe_dump(shared))
    metadata = {**METADATA, "allOf": [{"$ref": "shared.schema.yml#/$defs/dated"}]}
    _repository(tmp_path, metadata=metadata)
    _index(tmp_path, deadline="2001-02-03", extra=1)
    assert [locus for _, locus in _undeclared(tmp_path)] == ["/extra"]


def test_closure_without_a_metadata_schema_fails_the_configuration(tmp_path: Path) -> None:
    """closed_metadata without metadata_schema must stop the configuration."""
    _repository(tmp_path, metadata=None)
    with pytest.raises(ConfigurationError, match="closed_metadata requires"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


def test_closure_that_is_not_a_boolean_fails_the_configuration(tmp_path: Path) -> None:
    """A value of closed_metadata other than a boolean must stop the configuration."""
    _repository(tmp_path, closed="yes please")
    with pytest.raises(ConfigurationError, match="closed_metadata must be a boolean"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


def test_value_error_under_all_of_leaves_its_keys_declared(tmp_path: Path) -> None:
    """A value that breaks a subschema of allOf must leave the keys of that subschema declared."""
    shared = {"properties": {"deadline": {"type": "string"}, "owner": {}}}
    _repository(tmp_path, metadata={**METADATA, "allOf": [shared]})
    _index(tmp_path, deadline=5, owner="x")
    assert _undeclared(tmp_path) == []


def test_then_declares_its_keys_when_if_matches(tmp_path: Path) -> None:
    """The keys under then must count when the index matches if, and the keys under else not."""
    conditional = {
        "if": {"properties": {"role": {"const": "index"}}},
        "then": {"properties": {"venue": {"type": "string"}}},
        "else": {"properties": {"room": {}}},
    }
    _repository(tmp_path, metadata={**METADATA, "allOf": [conditional]})
    _index(tmp_path, venue=3, room="A")
    assert [locus for _, locus in _undeclared(tmp_path)] == ["/room"]


def test_one_of_declares_the_keys_of_its_single_matching_branch(tmp_path: Path) -> None:
    """oneOf must declare the keys of the one branch that the index matches."""
    branches = [
        {"required": ["kind"], "properties": {"kind": {"const": "a"}, "a": {}}},
        {"required": ["kind"], "properties": {"kind": {"const": "b"}, "b": {}}},
    ]
    metadata = {**METADATA, "allOf": [{"oneOf": branches}]}
    metadata["properties"] = {**METADATA["properties"], "kind": {}}
    _repository(tmp_path, metadata=metadata)
    _index(tmp_path, kind="a", a=1, b=1)
    assert [locus for _, locus in _undeclared(tmp_path)] == ["/b"]


def test_nested_date_matches_a_branch_of_text(tmp_path: Path) -> None:
    """A date nested in a list must match a branch that expects text, as a date written in ISO."""
    branch = {
        "required": ["role"],
        "properties": {"role": {"const": "index"}, "dates": {"items": {"type": "string"}}},
    }
    _repository(tmp_path, metadata={**METADATA, "anyOf": [branch]})
    _index(tmp_path, dates=[datetime.date(2001, 2, 3)])
    assert _undeclared(tmp_path) == []


def test_key_under_an_inline_all_of_of_the_type_is_declared(tmp_path: Path) -> None:
    """A key that the schema of the type declares under an inline allOf must pass."""
    index_type = {**DATED, "allOf": [{"properties": {"venue": {}}}]}
    _repository(tmp_path, index_type=index_type)
    _index(tmp_path, venue="Paris")
    assert _undeclared(tmp_path) == []


def test_index_of_an_unknown_type_reports_no_undeclared_key(tmp_path: Path) -> None:
    """An index declaring an unknown type must be reported by index-type alone."""
    _repository(tmp_path)
    _index(tmp_path, index_type="event", venue="Paris")
    assert _undeclared(tmp_path) == []


def test_key_declared_through_a_path_from_the_root_is_admitted(tmp_path: Path) -> None:
    """A $ref opening on / must name a file from the root of the repository."""
    _write(
        tmp_path / "specs" / "shared.schema.yml",
        yaml.safe_dump({"properties": {"deadline": {}}}),
    )
    metadata = {**METADATA, "allOf": [{"$ref": "/specs/shared.schema.yml"}]}
    _repository(tmp_path, metadata=metadata)
    _index(tmp_path, deadline="2001-02-03")
    assert _undeclared(tmp_path) == []


def test_malformed_metadata_schema_fails_the_configuration(tmp_path: Path) -> None:
    """A metadata schema breaking its metaschema must stop the configuration, not the run."""
    _repository(tmp_path, metadata={**METADATA, "properties": {"role": {"type": "list"}}})
    with pytest.raises(ConfigurationError, match="malformed"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")
