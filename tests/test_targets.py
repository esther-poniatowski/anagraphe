"""Behavioral tests of the logical targets of ADR 0006.

The conformance cases of ``specs/conformance/targets.yml`` fix the readings of a target, the
matching of ``x-target-contract`` and one planted case per finding of the check, with a valid
repository on which every finding stays silent. The tests below run them, show that the reader
agrees with the definition ``target`` of the packaged resource, and cover what the cases cannot
state: the packaged schemas and registry, the schema defects, and the command line.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from typer.testing import CliRunner

from anagraphe_read import addressing_schema
from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._targets import kinds as target_kinds
from anagraphe_read._targets.kinds import KINDS
from anagraphe_read._targets.model import InvalidTarget, Target, admits
from anagraphe_read._targets.registry.contract import REGISTRY_FILE
from anagraphe_read._targets.resource import (
    ADDRESSING_FILE,
    ADDRESSING_ID,
    REPOSITORY_CONTRACT,
    REPOSITORY_FILE,
    schema,
)
from anagraphe_read._targets.specification import IMPLEMENTED_SPECIFICATION

from anagraphe.cli import app
from anagraphe.configuration import load_config
from anagraphe.targets.service import TargetChecker

PROJECT = Path(__file__).resolve().parent.parent
CASES_FILE = PROJECT / "specs" / "conformance" / "targets.yml"
SUITE: dict[str, Any] = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))
READINGS = {case["id"]: case for case in SUITE["readings"]}
CONTRACTS = {case["id"]: case for case in SUITE["contracts"]}
CASES = {case["id"]: case for case in SUITE["cases"]}
#: The findings of the first version of ADR 0006, each with a planted case.
FIRST_VERSION = (
    "invalid-target",
    "invalid-identifier-declaration",
    "invalid-target-contract",
    "missing-identifier",
    "invalid-identifier",
    "duplicate-identifier",
    "unknown-record",
    "unknown-unit",
    "ambiguous-unit",
    "target-contract-mismatch",
    "unbound-target",
    "unverified-target",
)


def test_cases_name_the_resource_of_the_package() -> None:
    assert SUITE["resource"] == ADDRESSING_ID


# --- Readings and contracts.


@pytest.mark.parametrize("case_id", sorted(READINGS))
def test_reading_conforms(case_id: str) -> None:
    case = READINGS[case_id]
    if "invalid" in case:
        with pytest.raises(InvalidTarget) as raised:
            Target.parse(case["value"])
        assert raised.value.reason == case["invalid"]
    else:
        target = Target.parse(case["value"]).normalized(case["repository"])
        assert target.as_mapping() == case["normalized"]
        assert target == Target.parse(case["normalized"])


@pytest.mark.parametrize("case_id", sorted(READINGS))
def test_reader_agrees_with_the_definition_of_the_resource(case_id: str) -> None:
    """A value is a target exactly when the definition target of the resource validates it."""
    resource = schema(ADDRESSING_FILE)
    validator = Draft202012Validator({**resource, "$ref": "#/$defs/target"})
    assert validator.is_valid(READINGS[case_id]["value"]) == ("invalid" not in READINGS[case_id])


@pytest.mark.parametrize("case_id", sorted(CONTRACTS))
def test_contract_conforms(case_id: str) -> None:
    case = CONTRACTS[case_id]
    assert admits(case["entries"], case["contracts"]) is case["admits"]


# --- Check cases.


def _write(root: Path, files: dict[str, str]) -> None:
    """Write files below a root, creating their folders."""
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _check(
    root: Path,
    section: dict[str, Any] | None = None,
    repository: dict[str, Any] | None = None,
    metadata: list[dict[str, Any]] | None = None,
) -> list[list[str]]:
    """Check a repository under the section targets, and the sections repository and metadata when
    they are given, and return its sorted issues."""
    declared = {
        "_schema": "anagraphe:configuration@4",
        "targets": SUITE["section"] if section is None else section,
        **({"repository": repository} if repository is not None else {}),
        **({"metadata": metadata} if metadata is not None else {}),
    }
    (root / "anagraphe.yml").write_text(yaml.safe_dump(declared), encoding="utf-8")
    config = load_config(root, root / "anagraphe.yml")
    assert config.targets is not None
    checker = TargetChecker(config.reading)
    return sorted([issue.rel, issue.kind, issue.locus] for issue in checker.check().issues)


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_case_conforms(tmp_path: Path, case_id: str) -> None:
    case = CASES[case_id]
    root = tmp_path / SUITE["folder"]
    shared = {
        rel: text for rel, text in SUITE["files"].items() if rel not in case.get("remove", [])
    }
    _write(root, {**shared, **case["files"]})
    repository = case.get("repository", SUITE["repository"])
    assert _check(root, repository=repository, metadata=case.get("metadata")) == case["issues"]


def test_every_first_version_finding_has_a_planted_case() -> None:
    """The cases of the resolver plant unverified-target, since ADR 0009 resolves a target into
    another repository, and the cases of the identity plant identity-disagreement."""
    planted = {issue[1] for case in CASES.values() for issue in case["issues"]}
    assert set(FIRST_VERSION) - {"unverified-target"} <= planted
    assert "retired-repository-manifest" in planted
    assert CASES["valid-repository"]["issues"] == []


def test_every_kind_constant_is_in_the_catalogue() -> None:
    constants = {
        value
        for name, value in vars(target_kinds).items()
        if name.isupper() and isinstance(value, str)
    }
    assert constants == {kind.kind for kind in KINDS}
    assert set(FIRST_VERSION) <= constants
    levels = {kind.kind: kind.level for kind in KINDS}
    assert (
        levels["identity-disagreement"],
        levels["retired-repository-manifest"],
        levels["unverified-target"],
    ) == ("warning", "warning", "note")


def test_schema_defects_are_reported(tmp_path: Path) -> None:
    """An unresolved reference and an unreadable schema leave fields unread, so both are reported."""
    _write(
        tmp_path,
        {
            "registry.yml": (
                "_schema: kleisis:schema-registry@2\nschemas:\n"
                "  test:a@1: a.schema.yml\n  test:b@1: missing.schema.yml\n"
            ),
            "a.schema.yml": "properties:\n  x: {$ref: 'https://example.org/absent.yml'}\n",
        },
    )
    assert _check(tmp_path, {"records": {"registry": "registry.yml"}}) == [
        ["a.schema.yml", "unresolved-schema-reference", "/properties/x/$ref"],
        ["missing.schema.yml", "unreadable-schema", ""],
    ]


def test_a_check_without_registry_reads_identifiers_and_the_identity(tmp_path: Path) -> None:
    _write(
        tmp_path,
        {
            "repository.yml": "schema_version: 1\nrepository: {id: lab}\n",
            "a.md": "---\nid: same\n---\n",
            "b.md": "---\nid: same\n---\n",
        },
    )
    assert _check(tmp_path, {}, {"id": "lab"}) == [
        ["a.md", "duplicate-identifier", "/id"],
        ["b.md", "duplicate-identifier", "/id"],
        ["repository.yml", "retired-repository-manifest", ""],
    ]


def test_a_misspelled_key_of_the_section_fails(tmp_path: Path) -> None:
    (tmp_path / "anagraphe.yml").write_text(
        "_schema: anagraphe:configuration@4\ntargets: {registry: r.yml}\n", encoding="utf-8"
    )
    with pytest.raises(ConfigurationError, match="targets declares unknown keys: registry"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


# --- References to units of the same record.

#: A schema whose record holds two arrays of units, and fields naming units of them by ``x-units``.
RECIPE_SCHEMA = """\
properties:
  _schema: {const: test:recipe@1}
  actions:
    type: array
    items: {$ref: '#/$defs/action'}
  ingredients:
    type: array
    items:
      x-identifier: name
      properties:
        name: {type: string}
  root:
    x-units: [ingredients]
    type: [string, 'null']
$defs:
  action:
    x-identifier: id
    properties:
      id: {type: string}
      uses:
        x-units: [actions, ingredients]
        type: array
        items: {type: string}
      after:
        x-units: ['actions']
        type: string
"""


def _recipe(root: Path, record: str, schema: str = RECIPE_SCHEMA) -> list[list[str]]:
    """Check one record of the contract test:recipe@1, and return its sorted issues."""
    _write(
        root,
        {
            "registry.yml": (
                "_schema: kleisis:schema-registry@2\nschemas:\n"
                "  test:recipe@1: recipe.schema.yml\n"
            ),
            "recipe.schema.yml": schema,
            "d.yml": record,
        },
    )
    return _check(root, {"records": {"registry": "registry.yml"}})


def test_a_reference_names_a_unit_of_an_admitted_array(tmp_path: Path) -> None:
    record = (
        "_schema: test:recipe@1\nid: d\nroot: p\n"
        "ingredients: [{name: p}]\n"
        "actions:\n  - {id: a, uses: [p]}\n  - {id: b, uses: [a, p], after: a}\n"
    )
    assert _recipe(tmp_path, record) == []


def test_a_reference_naming_no_unit_of_its_arrays_is_reported(tmp_path: Path) -> None:
    """A unit of an array that the field does not admit counts as no unit, and a value other than a
    string names none."""
    record = (
        "_schema: test:recipe@1\nid: d\nroot: a\n"
        "ingredients: [{name: p}]\n"
        "actions:\n  - {id: a, uses: [p, ghost, 3]}\n  - {id: b, after: p}\n"
    )
    assert _recipe(tmp_path, record) == [
        ["d.yml", "unknown-unit-reference", "/actions/0/uses/1"],
        ["d.yml", "unknown-unit-reference", "/actions/1/after"],
        ["d.yml", "unknown-unit-reference", "/root"],
    ]


@pytest.mark.parametrize(
    "declaration",
    [
        "[]",
        "ingredients",
        "['ingredients[']",
        "[3]",
        "[actions.id]",
        "['']",
        "[undeclared]",
        "['*']",
        "['ingredients[*]']",
    ],
)
def test_an_invalid_units_declaration_is_reported(tmp_path: Path, declaration: str) -> None:
    """A declaration that is no list of field paths, or names no array whose items declare
    x-identifier, is reported on the schema, and its field is not checked."""
    schema = RECIPE_SCHEMA.replace("x-units: [ingredients]", f"x-units: {declaration}")
    record = "_schema: test:recipe@1\nid: d\nroot: ghost\ningredients: [{name: p}]\nactions: []\n"
    assert _recipe(tmp_path, record, schema) == [
        ["recipe.schema.yml", "invalid-units-declaration", "/properties/root/x-units"]
    ]


def test_a_repeated_unit_names_the_other_places(tmp_path: Path) -> None:
    """The detail of duplicate-unit names the other declared units holding the identifier, and the
    issues of two block anchors repeated in one note remain distinct."""
    _recipe(
        tmp_path,
        "_schema: test:recipe@1\nid: d\ningredients: [{name: p}]\nactions: [{id: p}]\n",
    )
    _write(tmp_path, {"n.md": "One. ^a\n\nTwo. ^a\n\nThree. ^b\n\nFour. ^b\n"})
    config = load_config(tmp_path, tmp_path / "anagraphe.yml")
    assert config.targets is not None
    checker = TargetChecker(config.reading)
    details = [issue.detail for issue in checker.check().issues]
    assert details == [
        "/actions/0/id: the unit identifier p is also held at /ingredients/0/name",
        "/ingredients/0/name: the unit identifier p is also held at /actions/0/id",
        "the unit identifier a is also held by a block anchor",
        "the unit identifier b is also held by a block anchor",
    ]


# --- Records that must name a contract.


REQUIRED = {"types": ["yml", "md"], "paths": ["/data/", "/notes/"]}


def _required(root: Path, files: dict[str, str], condition: Any) -> list[list[str]]:
    """Check files under a condition on the records that must name a contract."""
    registry = "_schema: kleisis:schema-registry@2\nschemas: {}\n"
    _write(root, {"registry.yml": registry, **files})
    return _check(root, {"records": {"registry": "registry.yml", "required": condition}})


def test_a_required_record_without_contract_is_reported(tmp_path: Path) -> None:
    """The condition selects by type and by path, a value other than a string names no contract, and
    a record that cannot be parsed keeps its single finding."""
    files = {
        "data/bare.yml": "title: a\n",
        "data/number.yml": "_schema: 3\n",
        "data/bound.yml": "_schema: test:absent@1\n",
        "data/bare.json": "{}",
        "data/broken.yml": "key: [unclosed\n",
        "notes/bare.md": "---\ntitle: b\n---\n",
        "other/bare.yml": "title: c\n",
    }
    assert _required(tmp_path, files, REQUIRED) == [
        ["data/bare.yml", "unbound-record", "/_schema"],
        ["data/broken.yml", "unreadable-record", ""],
        ["data/number.yml", "unbound-record", "/_schema"],
        ["notes/bare.md", "unbound-record", "/_schema"],
    ]


def test_no_record_must_name_a_contract_by_default(tmp_path: Path) -> None:
    assert _required(tmp_path, {"data/bare.yml": "title: a\n"}, None) == []


def test_an_invalid_condition_on_the_records_stops_the_check(tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="targets.records.required declares unknown keys"):
        _required(tmp_path, {}, {"path": ["/data/"]})


# --- Packaged schemas and registry.


def test_packaged_schemas_are_valid_and_identified() -> None:
    for name in (ADDRESSING_FILE, REPOSITORY_FILE):
        Draft202012Validator.check_schema(schema(name))
    assert schema(ADDRESSING_FILE)["$id"] == ADDRESSING_ID
    assert set(schema(ADDRESSING_FILE)["$defs"]) == {
        "repository-id",
        "record-id",
        "unit-id",
        "contract-entry",
        "property-path",
        "field-path",
        "field-path-pattern",
        "target",
    }
    assert schema(REPOSITORY_FILE)["properties"]["_schema"]["const"] == REPOSITORY_CONTRACT


def test_addressing_titles_preserve_the_lowercase_labels() -> None:
    """Keep the labels that forms inherit from the addressing resource."""
    resource = addressing_schema()
    assert resource["title"] == "addressing primitives"
    assert {key: definition["title"] for key, definition in resource["$defs"].items()} == {
        "repository-id": "repository identifier",
        "record-id": "record identifier",
        "unit-id": "unit identifier",
        "contract-entry": "contract entry",
        "property-path": "property path",
        "field-path": "field path",
        "field-path-pattern": "field-path pattern",
        "target": "logical target",
    }


def test_each_packaged_schema_is_identified_by_its_file_name() -> None:
    """Each packaged schema carries an absolute $id ending with its file name, which numbers the
    major version of its contract."""
    folder = PROJECT / "packages/read-python/src/anagraphe_read/data/schemas"
    for path in sorted(folder.glob("*.schema.yml")):
        identifier = yaml.safe_load(path.read_text("utf-8"))["$id"]
        assert identifier == f"https://github.com/esther-poniatowski/anagraphe/schemas/{path.name}"


def test_implemented_specification_names_the_packaged_versions() -> None:
    """The declared versions are the $id of the resource and the contract of the registry; the
    contract of the retired manifest is no longer read, so it is not declared."""
    assert dict(IMPLEMENTED_SPECIFICATION) == {
        "addressing": schema(ADDRESSING_FILE)["$id"],
        "registry": schema(REGISTRY_FILE)["properties"]["_schema"]["const"],
    }


def test_registry_maps_the_resource_and_the_contract_to_package_files() -> None:
    registry = yaml.safe_load((PROJECT / "specs" / "schema-registry.yml").read_text("utf-8"))
    assert registry["_schema"] == "kleisis:schema-registry@2"
    resource = PROJECT / registry["resources"][ADDRESSING_ID]
    assert yaml.safe_load(resource.read_text("utf-8"))["$id"] == ADDRESSING_ID
    contract = PROJECT / registry["schemas"][REPOSITORY_CONTRACT]
    assert contract.name == REPOSITORY_FILE and contract.parent == resource.parent
    assert REPOSITORY_CONTRACT in registry["exports"]


# --- The command line.


def _cli_repository(root: Path) -> None:
    """Write a repository holding one verified target, one target into a declared repository
    whose state no provider reads, and a retired manifest."""
    _write(root, SUITE["files"])
    _write(
        root,
        {
            "repository.yml": "schema_version: 1\nrepository: {id: lab}\n",
            "cite.yml": (
                "_schema: test:citing@1\nsource: {id: ada}\n"
                "cites:\n  - {repository: other-lab, id: x}\n"
            ),
            "anagraphe.yml": yaml.safe_dump(
                {
                    "_schema": "anagraphe:configuration@4",
                    "targets": SUITE["section"],
                    "repository": {"id": "lab"},
                    "resolution": {
                        "repositories": {
                            "other-lab": {
                                "commit": "0" * 40,
                                "remote": "https://example.org/other-lab.git",
                            }
                        }
                    },
                }
            ),
        },
    )


def test_cli_warns_of_an_unread_state_and_exits_cleanly(tmp_path: Path) -> None:
    _cli_repository(tmp_path)
    result = CliRunner().invoke(app, ["targets", "check", "--root", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert (
        "cite.yml:1: warning: unreadable-target-state: /cites/0: {repository: other-lab, id: x}: "
        f"the state {'0' * 40} of other-lab cannot be read (absent)" in result.output
    )
    assert "repository.yml:1: warning: retired-repository-manifest:" in result.output
    assert "0 violations, 2 warnings" in result.output


def test_cli_check_writes_the_levels_of_the_targets(tmp_path: Path) -> None:
    _cli_repository(tmp_path)
    (tmp_path / "people" / "dup.md").write_text("---\nid: ada\n---\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["check", "--root", str(tmp_path), "--format", "sarif"])
    assert result.exit_code == 1
    log = json.loads(result.stdout)
    levels = sorted(
        (item["ruleId"], item["level"], item["locations"][0]["logicalLocations"][0]["name"])
        for item in log["runs"][0]["results"]
    )
    assert levels == [
        ("targets/duplicate-identifier", "error", "path:people/ada.yml#/about/id"),
        ("targets/duplicate-identifier", "error", "path:people/dup.md#/id"),
        ("targets/retired-repository-manifest", "warning", "path:repository.yml"),
        ("targets/unreadable-target-state", "warning", "path:cite.yml#/cites/0"),
    ]
