"""
The keys of the section ``indexes`` that the read distribution reads: the field keys of the index
protocol (ADR 0013), the index-type schemas and their placement (ADR 0014), and the readers
``Repository.index_type`` and ``Repository.field_key``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read import ConfigurationError, open_repository
from anagraphe_read._indexes.fields import FieldKeys, IndexField

from resolution_cases import write

#: The dialect that every index-type schema declares.
DIALECT = "https://json-schema.org/draft/2020-12/schema"


def _schema(name: str, **keys: Any) -> str:
    """Return the text of the index-type schema of one type."""
    return yaml.safe_dump(
        {"$schema": DIALECT, "$id": f"{name}.schema.yaml", "x-default-mode": "registry", **keys}
    )


def _repository(root: Path, indexes: str, files: dict[str, str] | None = None) -> Path:
    """Write a repository whose section indexes holds the given keys, with two types."""
    write(
        root,
        {
            "types/module.schema.yaml": _schema("module"),
            "types/artifact.schema.yaml": _schema("artifact"),
            "anagraphe.yml": "_schema: anagraphe:configuration@4\nindexes:\n"
            "  entry_point: _index.md\n" + indexes,
            **(files or {}),
        },
    )
    return root


# --- Field keys -----------------------------------------------------------------------------------


def test_each_field_takes_its_own_name_and_the_title_reads_aliases() -> None:
    """Without field_keys, each field is read under its own name, the title under aliases."""
    keys = FieldKeys()
    assert {item.value: keys.key(item) for item in IndexField} == {
        "index": "index",
        "title": "aliases",
        "id": "id",
        "role": "role",
        "status": "status",
        "superseded_by": "superseded_by",
        "date": "date",
        "description": "description",
        "details": "details",
        "blocked_by": "blocked_by",
    }


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ({"tags": "t"}, "names an unknown field: tags"),
        ({"title": None}, "field_keys.title removes a required field"),
        ({"index": None}, "field_keys.index removes a required field"),
        ({"description": "status"}, "binds the fields status and description to one key"),
        ({"details": "cites"}, "binds the key cites, which ADR 0002 retires"),
        ({"role": "group"}, "binds the key group, which ADR 0002 retires"),
        ({"date": "a..b"}, "must be a field path of the members, or null"),
        ({"status": None}, "superseded_by reads the field status"),
        (["description"], "must map a field to a key, or to null"),
    ],
)
def test_invalid_field_keys_are_rejected(value: Any, message: str) -> None:
    """Each invalid binding is an error of the configuration naming its cause."""
    with pytest.raises(ConfigurationError, match=message):
        FieldKeys.parse(value, "field_keys")


def test_a_removed_field_has_no_key_and_no_value() -> None:
    """A field bound to null is removed: it has no key, and reads no value."""
    keys = FieldKeys.parse({"blocked_by": None, "details": "contribution"}, "field_keys")
    assert keys.key(IndexField.BLOCKED_BY) is None
    assert keys.value(IndexField.BLOCKED_BY, {"blocked_by": ["x"]}) is None
    assert keys.value(IndexField.DETAILS, {"contribution": ["c"]}) == ["c"]
    assert keys.field_of("contribution") is IndexField.DETAILS


def test_the_title_reads_the_first_item_else_the_scalar() -> None:
    """The title is the first item of a list, else a scalar; a boolean is no title."""
    keys = FieldKeys.parse({"title": "name"}, "field_keys")
    assert keys.title({"name": ["First", "Second"]}) == "First"
    assert keys.title({"name": "Only"}) == "Only"
    assert keys.title({"name": True}) is None


# --- Index-type schemas ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("schema", "message"),
    [
        (
            _schema("module", **{"x-location": "*/_index.md"}),
            r"x-location is retired: write '\*/_index.md': module under "
            r"indexes.index_type_locations",
        ),
        (
            _schema(
                "module",
                **{"x-expected-files": [{"name": "TODO.md", "required": True, "role": "log"}]},
            ),
            "holds required and role, which are retired",
        ),
        (_schema("plain"), "the type plain is built in; rename the type"),
    ],
)
def test_retired_annotations_of_a_type_schema_are_rejected(
    tmp_path: Path, schema: str, message: str
) -> None:
    """A schema holding a retired annotation, or naming the built-in type, fails to load."""
    root = _repository(tmp_path, "  index_types: types\n", {"types/module.schema.yaml": schema})
    if "plain" in message:
        (root / "types" / "module.schema.yaml").rename(root / "types" / "plain.schema.yaml")
    with pytest.raises(ConfigurationError, match=message):
        open_repository(root)


@pytest.mark.parametrize(
    ("indexes", "message"),
    [
        ("  index_types: types\n  default_index_type: series\n", "names no loaded type: series"),
        (
            "  index_types: types\n  index_type_locations: {'a/*/_index.md': series}\n",
            "names no loaded type: series",
        ),
        (
            "  index_types: types\n  index_type_locations: [a]\n",
            "must map a glob of index paths to a type",
        ),
        ("  default_index_type: module\n", "names no loaded type: module"),
    ],
)
def test_a_placement_naming_no_loaded_type_is_rejected(
    tmp_path: Path, indexes: str, message: str
) -> None:
    """A default type or a location must name a loaded type, and the locations form a mapping."""
    with pytest.raises(ConfigurationError, match=message):
        open_repository(_repository(tmp_path, indexes))


# --- The readers of the repository ----------------------------------------------------------------


def _index(index_type: str | None = None) -> str:
    """Return an index declaring a type, or none."""
    declared = f"index_type: {index_type}\n" if index_type is not None else ""
    return f"---\naliases: [Index]\n{declared}---\n\n# Index\n"


def test_the_type_of_an_index_follows_location_then_declaration_then_default(
    tmp_path: Path,
) -> None:
    """A location fixes the type; else the declared loaded type; else the default type."""
    root = _repository(
        tmp_path,
        "  index_types: types\n  default_index_type: module\n"
        "  index_type_locations:\n    'artifacts/*/_index.md': artifact\n",
        {
            "artifacts/a/_index.md": _index("module"),
            "artifacts/a/deep/_index.md": _index(),
            "notes/_index.md": _index("artifact"),
            "other/_index.md": _index("unknown"),
            "plain/_index.md": _index(),
        },
    )
    repository = open_repository(root)
    assert repository.index_type("artifacts/a/_index.md") == "artifact"
    # A glob matches one folder name per star, so a deeper index takes the default.
    assert repository.index_type("artifacts/a/deep/_index.md") == "module"
    assert repository.index_type("notes/_index.md") == "artifact"
    assert repository.index_type("other/_index.md") == "module"
    assert repository.index_type("plain/_index.md") == "module"


def test_without_a_default_an_unplaced_index_takes_the_type_plain(tmp_path: Path) -> None:
    """An index outside every location, declaring no loaded type, takes the built-in type."""
    root = _repository(tmp_path, "  index_types: types\n", {"n/_index.md": _index()})
    assert open_repository(root).index_type("n/_index.md") == "plain"


def test_a_repository_without_indexes_reads_plain_types_and_default_keys(tmp_path: Path) -> None:
    """Without the section indexes, each index takes plain and each field its default key."""
    write(tmp_path, {"anagraphe.yml": "_schema: anagraphe:configuration@4\nreferences: {}\n"})
    repository = open_repository(tmp_path)
    assert repository.index_type("n/_index.md") == "plain"
    assert repository.field_key("title") == "aliases"
    assert repository.field_key("description") == "description"


def test_the_field_key_reader_returns_the_bound_key(tmp_path: Path) -> None:
    """field_key returns the bound key, None for a removed field, and rejects an unknown field."""
    root = _repository(
        tmp_path, "  field_keys: {description: purpose, details: contribution, blocked_by: null}\n"
    )
    repository = open_repository(root)
    assert repository.field_key("description") == "purpose"
    assert repository.field_key("details") == "contribution"
    assert repository.field_key("blocked_by") is None
    assert repository.field_key("status") == "status"
    with pytest.raises(ValueError, match="no field of the index protocol: purpose"):
        repository.field_key("purpose")


def test_the_metadata_schema_is_the_declared_file(tmp_path: Path) -> None:
    """metadata_schema returns the file of the key, and None without the key or the section."""
    declared = _repository(tmp_path / "declared", "  metadata_schema: specs/note.schema.yml\n")
    assert open_repository(declared).metadata_schema == (
        declared.resolve() / "specs" / "note.schema.yml"
    )
    assert open_repository(_repository(tmp_path / "bare", "")).metadata_schema is None
    empty = tmp_path / "empty"
    empty.mkdir()
    assert open_repository(empty).metadata_schema is None


def test_a_metadata_schema_outside_the_repository_is_rejected(tmp_path: Path) -> None:
    """The metadata schema is a file of the repository."""
    root = _repository(tmp_path, "  metadata_schema: ../note.schema.yml\n")
    with pytest.raises(ConfigurationError, match="indexes.metadata_schema must stay inside"):
        open_repository(root)


def test_the_type_reader_rejects_a_path_outside_the_repository(tmp_path: Path) -> None:
    """index_type reads a path inside the repository only."""
    repository = open_repository(_repository(tmp_path, ""))
    with pytest.raises(ValueError):
        repository.index_type("../_index.md")


# --- The former format ----------------------------------------------------------------------------


def test_the_former_format_names_each_move_of_the_field_keys(tmp_path: Path) -> None:
    """A configuration in anagraphe:configuration@3 stops, and names each move to the format @4."""
    write(tmp_path, {"anagraphe.yml": "_schema: anagraphe:configuration@3\nindexes: {}\n"})
    with pytest.raises(ConfigurationError) as raised:
        open_repository(tmp_path)
    message = str(raised.value)
    assert message.startswith(
        "_schema: anagraphe:configuration@3 is retired: write _schema: anagraphe:configuration@4"
    )
    for move in (
        "indexes.index_type_locations",
        "default_index_type: module",
        "required and role are removed",
        "field_keys: {description: purpose, details: contribution}",
        "missing-purpose becomes missing-description",
    ):
        assert move in message


# --- Several folders of index types ---------------------------------------------------------------


def test_index_types_may_name_several_folders(tmp_path: Path) -> None:
    """The types of every listed folder load, and an index takes a type of any of them."""
    write(
        tmp_path,
        {
            "owner-a/series.schema.yaml": _schema("series"),
            "owner-b/digest.schema.yaml": _schema("digest"),
            "n/_index.md": _index("digest"),
            "anagraphe.yml": "_schema: anagraphe:configuration@4\nindexes:\n"
            "  entry_point: _index.md\n  index_types: [owner-a, owner-b]\n"
            "  default_index_type: series\n",
        },
    )
    repository = open_repository(tmp_path)
    assert repository.index_type("n/_index.md") == "digest"
    assert repository.index_type("m/_index.md") == "series"


def test_a_schema_repeated_with_equal_content_loads_once(tmp_path: Path) -> None:
    """One $id in two folders loads once when both copies are equal, and fails otherwise."""
    files = {
        "a/base.schema.yaml": _schema("base"),
        "b/base.schema.yaml": _schema("base"),
        "anagraphe.yml": "_schema: anagraphe:configuration@4\nindexes:\n"
        "  entry_point: _index.md\n  index_types: [a, b]\n",
    }
    write(tmp_path, files)
    assert open_repository(tmp_path).index_type("_index.md") == "plain"
    write(tmp_path, {"b/base.schema.yaml": _schema("base", title="Another")})
    with pytest.raises(ConfigurationError, match="base.schema.yaml differs between"):
        open_repository(tmp_path)


@pytest.mark.parametrize("value", ["[]", "3", "[a, '']"])
def test_an_invalid_list_of_folders_is_rejected(tmp_path: Path, value: str) -> None:
    """index_types names a folder or a non-empty list of folders."""
    root = _repository(tmp_path, f"  index_types: {value}\n", {"a/base.schema.yaml": _schema("b")})
    with pytest.raises(ConfigurationError, match="index_types"):
        open_repository(root)
