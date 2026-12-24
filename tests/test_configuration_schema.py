"""The published schema of ``anagraphe:configuration@4`` and the parsers admit the same files.

Each case states one section, and whether the parsers admit it. The schema must give the same
verdict. A condition that depends on the repository, or on two values together, lies outside a
schema: its cases are listed apart, admitted by the schema and rejected by the parsers.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from referencing import Registry, Resource

from anagraphe_read._configuration import CONFIGURATION_FORMAT, TOP_LEVEL_KEYS
from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.published import ADDRESSING_FILE, schema
from anagraphe_read._indexes.fields import REQUIRED_FIELDS, IndexField
from anagraphe_read._references.model import Fragments, Region, StyleKind
from anagraphe_read._references.syntaxes import BUILT_IN

from anagraphe.configuration import SECTIONS, load_config
from anagraphe.indexes.configuration import SECTION_KEYS as INDEX_KEYS
from anagraphe.indexes.retired import MIGRATABLE_KEYS
from anagraphe.references.configuration import KINDS

SCHEMA = schema("configuration.v4.schema.yml")
DEFINITIONS = SCHEMA["$defs"]
VALIDATOR = Draft202012Validator(
    SCHEMA,
    registry=Registry().with_resources(
        [(item["$id"], Resource.from_contents(item)) for item in (SCHEMA, schema(ADDRESSING_FILE))]
    ),
)
RECORDS = {"registry": "registry.yml"}
COMMIT = "0" * 40
REMOTE = "https://host.org/lab/notes.git"

#: The sections that the parsers admit.
ADMITTED: tuple[dict[str, Any], ...] = (
    {},
    {"metadata": None, "exclude": None, "references": None, "targets": None, "repository": None},
    {"metadata": [{"from": "none"}, {"when": None, "from": {"toml": "project"}}]},
    {"metadata": [{"when": {"types": ["json"], "paths": ["/a/"]}, "from": {"json": [".", "m"]}}]},
    {"exclude": {"paths": ["build/"], "where": [{"role": ["a", "b"], "draft": False}]}},
    {"exclude": {"gitignore": True, "where": None}},
    {"indexes": {"entry_point": "_index.md"}},
    {"indexes": {"entry_point": "_index.md", "field_keys": {"date": None, "details": "more"}}},
    {"indexes": {"entry_point": "_index.md", "members": [{"types": ["md"], "keys": ["m"]}, None]}},
    {"indexes": {"entry_point": "_index.md", "index_types": ["types"], "task_states": None}},
    {"indexes": {"entry_point": "_index.md", "index_types": "types", "inspect_git": False}},
    {"indexes": {"entry_point": "_index.md", "index_type_locations": {"a/*": "plain"}}},
    {"indexes": {"entry_point": "_index.md", "sequences": {"a/": ["b.md"]}}},
    {"indexes": {"entry_point": "_index.md", "control_files": ["plan.md"]}},
    {"indexes": {"entry_point": "_index.md", "control_files": None}},
    {
        "indexes": {
            "entry_point": "_index.md",
            "metadata_schema": "metadata.yml",
            "closed_metadata": True,
            "ordered_metadata": True,
            "archived_statuses": ["old"],
        }
    },
    {
        "indexes": {
            "entry_point": "_index.md",
            "migrations": [{"key": "cites", "paths": ["a/"], "awaits": "the move"}],
        }
    },
    {"references": {"schemes": {"https": "web"}, "fragments": "any", "ignore": ["broken"]}},
    {"references": {"schemes": ["https"], "fragments": None, "conventions": None}},
    {"references": {"syntaxes": {"code": {"enabled": False, "omit": [".md"]}, "latex": None}}},
    {"references": {"syntaxes": {"x": {"pattern": "a(?P<target>b)", "comment": "#"}}}},
    {"references": {"syntaxes": {"x": {"keys": ["source"], "form": "link", "when": None}}}},
    {"references": {"conventions": [{"path": ["root", {"base": "a"}]}, {"strict": []}]}},
    {
        "references": {
            "conventions": [
                {"when": {"regions": "metadata", "syntaxes": ["code"]}, "format": "markdown"}
            ]
        }
    },
    {"references": {"unlinkable": [{"target": {"where": {"status": "old"}}, "blocking": False}]}},
    {"references": {"unlinkable": [{"target": {"types": ["md"]}, "unless": {"paths": ["/a"]}}]}},
    {"references": {"build_products": ["**/tex/generated/"]}},
    {"references": {"build_products": None}},
    {"bindings": {"index": "_index.md", "roles": {"lab.shade": {"key": "s", "required": {}}}}},
    {"bindings": {"index": "_index.md", "roles": None, "records": RECORDS}},
    {"targets": {"records": {**RECORDS, "binding": "contract", "required": {"types": ["yml"]}}}},
    {"targets": {"records": {**RECORDS, "required": None}, "read_sides": None}},
    {"targets": {"read_sides": [{"path": "sides.yml", "pointer": "/a~1b"}]}},
    {"targets": {}, "records": {"path": "registry.lock.yml"}},
    {"targets": {}, "records": None},
    {"repository": {"id": "lab", "retired": ["old-lab"]}},
    {"resolution": {"repositories": {"notes": {"remote": REMOTE}}, "config": "config/a.yml"}},
    {
        "resolution": {
            "repositories": {"notes": {"remote": REMOTE, "commit": COMMIT, "config": "a"}}
        }
    },
)

#: The sections that the parsers reject, and that the schema rejects too.
REJECTED: tuple[dict[str, Any], ...] = (
    {"_schema": "anagraphe:configuration@3"},
    {"unknown": {}},
    {"metadata": {}},
    {"metadata": [{"when": {"types": ["md"]}}]},
    {"metadata": [{"from": "toml"}]},
    {"metadata": [{"from": {"yaml": ["a"], "json": ["a"]}}]},
    {"metadata": [{"from": {"yaml": []}}]},
    {"metadata": [{"when": {"where": [{"a": "b"}]}, "from": "none"}]},
    {"exclude": {"directories": ["a"]}},
    {"exclude": {"paths": "build/"}},
    {"exclude": {"where": {"role": "a"}}},
    {"exclude": {"where": [{}]}},
    {"exclude": {"gitignore": "yes"}},
    {"indexes": None},
    {"indexes": {}},
    {"indexes": {"entry_point": "a/_index.md"}},
    {"indexes": {"entry_point": "_index.md", "unknown": 1}},
    {"indexes": {"entry_point": "_index.md", "index_types": []}},
    {"indexes": {"entry_point": "_index.md", "index_type_locations": ["a"]}},
    {"indexes": {"entry_point": "_index.md", "field_keys": {"tags": "t"}}},
    {"indexes": {"entry_point": "_index.md", "field_keys": {"title": None}}},
    {"indexes": {"entry_point": "_index.md", "closed_metadata": True}},
    {"indexes": {"entry_point": "_index.md", "ordered_metadata": True}},
    {"indexes": {"entry_point": "_index.md", "closed_metadata": None}},
    {"indexes": {"entry_point": "_index.md", "archived_statuses": "old"}},
    {"indexes": {"entry_point": "_index.md", "sequences": {"a": "b.md"}}},
    {"indexes": {"entry_point": "_index.md", "members": []}},
    {"indexes": {"entry_point": "_index.md", "control_files": "plan.md"}},
    {"indexes": {"entry_point": "_index.md", "control_files": ["plans/plan.md"]}},
    {"indexes": {"entry_point": "_index.md", "control_files": [""]}},
    {"indexes": {"entry_point": "_index.md", "members": [{"key": ["m"]}]}},
    {"indexes": {"entry_point": "_index.md", "migrations": [{"key": "cites", "paths": ["a"]}]}},
    {
        "indexes": {
            "entry_point": "_index.md",
            "migrations": [{"key": "group", "paths": ["a"], "awaits": "b"}],
        }
    },
    {"references": {"markdown": {}}},
    {"references": {"schemes": "https"}},
    {"references": {"fragments": "heading"}},
    {"references": {"ignore": ["unknown"]}},
    {"references": {"build_products": "**/tex/generated/"}},
    {"references": {"build_products": [3]}},
    {"references": {"syntaxes": {"code": {"pattern": "(?P<target>a)"}}}},
    {"references": {"syntaxes": {"x": {}}}},
    {"references": {"syntaxes": {"x": {"pattern": "(?P<target>a)", "keys": ["a"]}}}},
    {"references": {"syntaxes": {"x": {"pattern": "a"}}}},
    {"references": {"syntaxes": {"x": {"keys": ["a"], "form": "wiki"}}}},
    {"references": {"syntaxes": {"x": {"keys": ["a"], "unresolved": True}}}},
    {"references": {"conventions": [{"when": {"types": ["md"]}}]}},
    {"references": {"conventions": [{"path": "base"}]}},
    {"references": {"conventions": [{"path": {"base": "/"}}]}},
    {"references": {"conventions": [{"when": {"regions": ["title"]}, "path": "root"}]}},
    {"references": {"unlinkable": [{"unless": {"types": ["md"]}}]}},
    {"references": {"unlinkable": [{"target": {}}]}},
    {"references": {"unlinkable": [{"target": {"types": ["md"]}, "blocking": None}]}},
    {"bindings": {"roles": {}}},
    {"bindings": {"index": "_index.md", "roles": {"shade": {"key": "s"}}}},
    {"bindings": {"index": "_index.md", "roles": {"lab.shade": {}}}},
    {"bindings": {"index": "_index.md", "records": {**RECORDS, "required": {}}}},
    {"targets": {"records": {}}},
    {"targets": {"records": {**RECORDS, "binding": ""}}},
    {"targets": {"records": {**RECORDS, "required": {"path": ["a"]}}}},
    {"targets": {"records": {**RECORDS, "required": ["a"]}}},
    {"targets": {"read_sides": [{"path": "sides.yml"}]}},
    {"targets": {"read_sides": [{"path": "sides.yml", "pointer": "a"}]}},
    {"records": {}},
    {"targets": {}, "records": {"path": "/tmp/a.yml"}},
    {"targets": {}, "records": {"file": "a.yml"}},
    {"repository": {"id": "Lab"}},
    {"repository": {"retired": ["a", "a"]}},
    {"resolution": {"repositories": {"notes": {"commit": COMMIT}}}},
    {"resolution": {"repositories": {"notes": {"remote": REMOTE, "commit": "abc"}}}},
    {"resolution": {"repositories": {"notes": {"remote": REMOTE, "config": "a.yml"}}}},
    {"resolution": {"repositories": {"Notes": {"remote": REMOTE}}}},
    {"resolution": {"local": ""}},
)

#: The sections that the schema admits and the parsers reject, each for a reason that no schema
#: states: a property of the repository, or a relation between two values.
BEYOND_THE_SCHEMA: dict[str, dict[str, Any]] = {
    "path outside the repository": {"targets": {}, "records": {"path": "../a.yml"}},
    "registry that names no file": {"targets": {"records": {"registry": "absent.yml"}}},
    "type that is not loaded": {"indexes": {"entry_point": "a.md", "default_index_type": "event"}},
    "two fields on one key": {"indexes": {"entry_point": "a.md", "field_keys": {"date": "status"}}},
    "syntax that is not declared": {"references": {"conventions": [{"format": "ghost"}]}},
    "invalid regular expression": {"references": {"syntaxes": {"x": {"pattern": "(?P<target>a"}}}},
    "retired identifier in use": {"repository": {"id": "lab", "retired": ["lab"]}},
    "address holding credentials": {
        "resolution": {"repositories": {"notes": {"remote": "https://user@host.org/a.git"}}}
    },
}


def _parses(root: Path, sections: dict[str, Any]) -> bool:
    """Whether the parsers admit a file holding the sections, in a root holding the named files.

    A command requires one section enabling a capability, whereas the format does not, so a case
    without any receives the empty section ``references``. A case is then rejected for its own content.
    """
    if not set(SECTIONS) & set(sections):
        sections = {**sections, "references": {}}
    (root / "types").mkdir()
    for rel, text in {
        "registry.yml": "_schema: kleisis:schema-registry@2\nschemas: {}\n",
        "metadata.yml": "properties: {status: {enum: [new, old]}}\nadditionalProperties: false\n",
        "types/event.schema.yaml": "$id: event.schema.yaml\nx-default-mode: registry\n",
    }.items():
        (root / rel).write_text(text, encoding="utf-8")
    path = root / "anagraphe.yml"
    path.write_text(yaml.safe_dump({"_schema": CONFIGURATION_FORMAT, **sections}), encoding="utf-8")
    try:
        load_config(root, path)
    except ConfigurationError:
        return False
    return True


def _validates(sections: dict[str, Any]) -> bool:
    """Whether the schema admits a file holding the sections."""
    return bool(VALIDATOR.is_valid({"_schema": CONFIGURATION_FORMAT, **sections}))


def test_the_schema_is_valid_and_names_the_format() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    assert SCHEMA["properties"]["_schema"]["const"] == CONFIGURATION_FORMAT


@pytest.mark.parametrize("sections", ADMITTED, ids=str)
def test_both_admit(tmp_path: Path, sections: dict[str, Any]) -> None:
    assert (_parses(tmp_path, sections), _validates(sections)) == (True, True)


@pytest.mark.parametrize("sections", REJECTED, ids=str)
def test_both_reject(tmp_path: Path, sections: dict[str, Any]) -> None:
    assert (_parses(tmp_path, sections), _validates(sections)) == (False, False)


@pytest.mark.parametrize("reason", sorted(BEYOND_THE_SCHEMA))
def test_only_the_parsers_reject(tmp_path: Path, reason: str) -> None:
    sections = BEYOND_THE_SCHEMA[reason]
    assert (_parses(tmp_path, sections), _validates(sections)) == (False, True)


def test_the_schema_repeats_the_names_of_the_code() -> None:
    """Each list of names that the schema writes equals the one that the parsers read."""
    indexes, references = DEFINITIONS["indexes"], DEFINITIONS["references"]["properties"]
    assert set(SCHEMA["properties"]) == TOP_LEVEL_KEYS
    assert set(indexes["properties"]) == INDEX_KEYS
    fields = indexes["properties"]["field_keys"]["properties"]
    assert set(fields) == {item.value for item in IndexField}
    assert {name for name, entry in fields.items() if "$ref" not in entry} == {
        item.value for item in REQUIRED_FIELDS
    }
    migration = indexes["properties"]["migrations"]["items"]["properties"]
    assert set(migration["key"]["enum"]) == MIGRATABLE_KEYS
    assert set(references["ignore"]["items"]["enum"]) == set(KINDS)
    assert set(references["syntaxes"]["properties"]) == set(BUILT_IN)
    assert set(references["fragments"]["enum"]) - {None} == {item.value for item in Fragments}
    styles = DEFINITIONS["path-style"]["anyOf"][0]["enum"]
    assert {*styles, "base"} == {item.value for item in StyleKind}
    regions = DEFINITIONS["convention"]["properties"]["when"]["properties"]["regions"]["anyOf"]
    assert set(regions[0]["enum"]) == {item.value for item in Region}
