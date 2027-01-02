"""
The walk of the records of one repository, shared by the check of the targets and by the record
registry.

The walk lists every file of the repository below its exclusions, keeps the Markdown notes, the
YAML or JSON documents and the TOML documents whose metadata source is ``toml``, and reads each of
them once, through the metadata source of the configuration, for its identifier and its units. A file of a
nested repository, such as a submodule, belongs to that repository, so the walk reads none of them.
The retired manifest ``repository.yml``, and every other reserved file such as the record registry,
is no record.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from typing import Any, Iterator

from anagraphe_read._core.files import walk
from anagraphe_read._core.issues import Issue, pointer
from anagraphe_read._core.metadata import MetadataReader
from anagraphe_read._core.schemas import SchemaReader, Step, values_at
from anagraphe_read._targets.configuration import TargetConfig
from anagraphe_read._targets.declarations import Declarations, UnitList, UnitReference
from anagraphe_read._targets.field_paths import FieldPathError, match_nodes, parse_field_path
from anagraphe_read._targets.identity import MANIFEST_FILE
from anagraphe_read._targets.kinds import (
    DUPLICATE_IDENTIFIER,
    DUPLICATE_UNIT,
    INVALID_IDENTIFIER,
    INVALID_KEY,
    MISSING_IDENTIFIER,
    UNKNOWN_FIELD_REFERENCE,
    UNKNOWN_UNIT_REFERENCE,
)
from anagraphe_read._targets.records import Record, is_record, read_record
from anagraphe_read._targets.resource import matches

#: The entry marking the root of a Git repository, a directory or a file in a submodule.
GIT_ENTRY = ".git"


@dataclass
class RecordWalk:
    """The records of one repository, each read once, and the table of their identifiers.

    Parameters
    ----------
    root : Path
        The root of the repository, resolved.
    config : TargetConfig
        The section ``targets``, which supplies the exclusions and the schema registry.
    reserved : frozenset[str]
        Repository-relative paths that are never records, besides the retired manifest.
    """

    root: Path
    config: TargetConfig
    reserved: frozenset[str] = frozenset()
    declarations: Declarations | None = field(init=False)
    metadata: MetadataReader = field(init=False)
    _nested: dict[PurePosixPath, bool] = field(default_factory=dict, init=False)
    _records: dict[str, Record] = field(default_factory=dict, init=False)
    _table: dict[str, list[Record]] | None = field(default=None, init=False)

    def __post_init__(self) -> None:
        records = self.config.records
        self.declarations = (
            Declarations(SchemaReader(self.root, records.registry)) if records is not None else None
        )
        self.metadata = self.config.metadata or MetadataReader(self.root)

    def covers(self, rel: str) -> bool:
        """Whether a file is a record of the repository: a note or a document, neither reserved
        nor in a nested repository."""
        return (
            is_record(rel, self.metadata.source_of(rel))
            and rel != MANIFEST_FILE
            and rel not in self.reserved
            and not self._in_nested_repository(rel)
        )

    def record(self, rel: str) -> Record:
        """Return a record of the repository, read once."""
        if rel not in self._records:
            binding = self.config.records.binding if self.config.records is not None else "_schema"
            self._records[rel] = read_record(
                self.root, rel, binding, self.declarations, self.metadata.source_of(rel)
            )
        return self._records[rel]

    def identifier(self, rel: str) -> Any:
        """Return the identifier of a file that may be a record, as the check reads it: the field
        declared by ``x-identifier``, else the key ``id`` of its metadata source; None for a file
        that is no record, or that cannot be read."""
        if not is_record(rel, self.metadata.source_of(rel)):
            return None
        record = self.record(rel)
        return record.identifier if record.problem is None else None

    def records(self) -> list[Record]:
        """Return every record of the walk, in the sorted order of the walk."""
        return [
            self.record(rel)
            for rel in walk(self.root, self.root, self.config.exemptions)
            if self.covers(rel)
        ]

    @property
    def table(self) -> dict[str, list[Record]]:
        """Return the records holding each valid identifier, in the order of the walk.

        An unreadable record, and a record whose identifier is absent or lies outside the pattern
        of ``record-id``, enters no entry.
        """
        if self._table is None:
            table: dict[str, list[Record]] = {}
            for record in self.records():
                if record.problem is None and matches("record-id", record.identifier):
                    table.setdefault(record.identifier, []).append(record)
            self._table = table
        return self._table

    def schema_issues(self) -> list[Issue]:
        """Return the defects of the schemas of the schema registry, every contract read once.

        A record whose schema cannot be read shows no declared identifier, so a walk with such a
        defect may leave out records.
        """
        declarations = self.declarations
        if declarations is None:
            return []
        for contract in declarations.reader.contracts():
            declarations.of(contract)
        return [
            Issue(problem.rel, None, problem.kind, problem.detail, locus=problem.pointer)
            for problem in (*declarations.reader.problems, *declarations.problems)
        ]

    def _in_nested_repository(self, rel: str) -> bool:
        """Whether a file lies below the root of a nested repository, such as a submodule."""
        for folder in PurePosixPath(rel).parents:
            if folder == PurePosixPath("."):
                return False
            if folder not in self._nested:
                self._nested[folder] = (self.root / folder / GIT_ENTRY).exists()
            if self._nested[folder]:
                return True
        return False


def identifier_issues(record: Record, table: dict[str, list[Record]]) -> list[Issue]:
    """Return the issues of the identifier of a readable record against the table of the walk.

    A declared field left empty is ``missing-identifier``; an identifier outside ``record-id``, and
    each later key path of the metadata source holding another identifier, is
    ``invalid-identifier``; an identifier that another record holds is ``duplicate-identifier``.
    """
    at = record.identifier_pointer
    issues = [
        Issue(
            record.rel,
            None,
            INVALID_IDENTIFIER,
            f"the metadata source holds the identifier {value!r} at {place}, and the record "
            f"holds {record.identifier!r} at {at}, its first key path holding id",
            locus=place,
        )
        for place, value in record.conflicts
    ]
    if record.identifier is None:
        if record.declared:
            issues.append(
                Issue(
                    record.rel,
                    None,
                    MISSING_IDENTIFIER,
                    f"the contract {record.contract} declares its identifier at {at}, which the "
                    "record leaves empty",
                    locus=at,
                )
            )
        return issues
    if not matches("record-id", record.identifier):
        issues.insert(
            0,
            Issue(
                record.rel,
                None,
                INVALID_IDENTIFIER,
                f"the identifier {record.identifier!r} lies outside the pattern of record-id",
                locus=at,
            ),
        )
        return issues
    others = [other.rel for other in table.get(record.identifier, []) if other.rel != record.rel]
    if others:
        issues.insert(
            0,
            Issue(
                record.rel,
                None,
                DUPLICATE_IDENTIFIER,
                f"the identifier {record.identifier} is also held by {', '.join(others)}",
                locus=at,
            ),
        )
    return issues


def unit_issues(record: Record) -> list[Issue]:
    """Return the issue of each declared unit identifier of a record outside ``unit-id``, then of each
    unit identifier that two units of the record hold: at the field of each declared unit, or at the
    record when only block anchors hold it."""
    places: dict[str, list[str]] = {}
    for place, unit in record.duplicate_units:
        places.setdefault(unit, []).append(place)
    return [
        Issue(
            record.rel,
            None,
            INVALID_IDENTIFIER,
            f"the unit identifier {value!r} lies outside the pattern of unit-id",
            locus=place,
        )
        for place, value in record.invalid_units
    ] + [
        Issue(
            record.rel,
            None,
            DUPLICATE_UNIT,
            f"the unit identifier {unit} is also held {_elsewhere(place, places[unit])}",
            locus=place,
            discriminator="" if place else unit,
        )
        for place, unit in record.duplicate_units
    ]


def key_issues(record: Record) -> list[Issue]:
    """Return the issue of each key of a mapping of a readable record that is not a string, at the
    mapping that holds it, in the order of the document.

    The core schema of YAML 1.2 reads a plain key as a string unless the key writes a null, a
    boolean or a number. A field path names a key by a string, so every walk of the fields of the
    record would skip the value under such a key in silence; the check reports the key instead.

    Examples
    --------
    >>> from anagraphe_read._targets.records import Record
    >>> [(issue.locus, issue.detail) for issue in key_issues(Record("r.yml", {"a": [{True: 1}]}))]
    [('/a/0', 'the key true is a boolean, not a string, so no field path names it')]
    """
    issues: list[Issue] = []
    stack: list[tuple[tuple[str | int, ...], Any]] = [((), record.data)]
    while stack:
        keys, node = stack.pop()
        children: list[tuple[tuple[str | int, ...], Any]] = []
        if isinstance(node, dict):
            for key, value in node.items():
                if not isinstance(key, str):
                    issues.append(
                        Issue(
                            record.rel,
                            None,
                            INVALID_KEY,
                            f"the key {_written(key)} is a {_type_name(key)}, not a string, so no "
                            "field path names it",
                            locus=pointer(*keys),
                            discriminator=_written(key),
                        )
                    )
                children.append(((*keys, str(key)), value))
        elif isinstance(node, list):
            children.extend(((*keys, index), item) for index, item in enumerate(node))
        stack.extend(reversed(children))
    return issues


def _written(key: Any) -> str:
    """Return a key that is not a string as the core schema of YAML 1.2 writes it."""
    if key is None or isinstance(key, bool):
        return {None: "null", True: "true", False: "false"}[key]
    return repr(key) if isinstance(key, float) else str(key)


def _type_name(key: Any) -> str:
    """Return the name of the type of a key that is not a string."""
    if key is None:
        return "null"
    if isinstance(key, bool):
        return "boolean"
    return "integer" if isinstance(key, int) else "float" if isinstance(key, float) else "value"


def _elsewhere(place: str, places: list[str]) -> str:
    """Describe the other units holding an identifier: declared units, or block anchors.

    Examples
    --------
    >>> _elsewhere("/a/0/id", ["/a/0/id", "/b/id"]), _elsewhere("/a/0/id", ["/a/0/id"])
    ('at /b/id', 'by a block anchor')
    """
    others = [other for other in places if other != place]
    return f"at {', '.join(others)}" if others else "by a block anchor"


def unit_reference_issues(record: Record) -> list[Issue]:
    """Return the issue of each value of a field declaring ``x-units`` that names no unit named by a
    declaration of the field.

    A value is a string, or an array whose strings are each a value; any other value names no unit,
    and the validation of the record against its schema judges it.
    """
    issues: list[Issue] = []
    for reference in record.schema.references if record.schema is not None else ():
        admitted = _units_of(record, reference)
        issues.extend(
            Issue(
                record.rel,
                None,
                UNKNOWN_UNIT_REFERENCE,
                f"{value!r} names no unit of {', '.join(units.text for units in reference.lists)}",
                locus=place,
            )
            for place, value in _strings(record.data, reference.path)
            if value not in admitted
        )
    return issues


def field_reference_issues(record: Record) -> list[Issue]:
    """Return the issue of each value of a field declaring ``x-own-field`` that names no field of the
    record: a string that is no field path, the empty path, or a path that reaches no node."""
    issues: list[Issue] = []
    for path in record.schema.own_fields if record.schema is not None else ():
        for place, value in _strings(record.data, path):
            defect = _field_defect(record.data, value)
            if defect is not None:
                issues.append(Issue(record.rel, None, UNKNOWN_FIELD_REFERENCE, defect, locus=place))
    return issues


def _field_defect(data: Any, value: str) -> str | None:
    """Return why a string names no field of a document, None when it names one.

    Examples
    --------
    >>> _field_defect({"a": [{"b": None}]}, "a[0].b") is None
    True
    >>> _field_defect({"a": 1}, "b"), _field_defect({"a": 1}, "")
    ("'b' names no field of the record", "'' names no field of the record")
    """
    try:
        path = parse_field_path(value)
    except FieldPathError as error:
        return str(error)
    if path and match_nodes(path, data):
        return None
    return f"{value!r} names no field of the record"


def _strings(data: Any, path: tuple[Step, ...]) -> Iterator[tuple[str, str]]:
    """Yield the JSON Pointer and the value of each string of a field: the value itself, or each
    string of an array."""
    for keys, value in values_at(data, path):
        if isinstance(value, str):
            yield pointer(*keys), value
        elif isinstance(value, list):
            for number, item in enumerate(value):
                if isinstance(item, str):
                    yield pointer(*keys, number), item


def _units_of(record: Record, reference: UnitReference) -> frozenset[str]:
    """Return the identifiers of the units that a declaration of ``x-units`` names."""
    return frozenset(unit for units in reference.lists for unit in _identifiers(record.data, units))


def _identifiers(data: Any, units: UnitList) -> list[str]:
    """Return the identifier of each unit at each node that the field path of ``units`` names: each
    item of an array, or a single object; an identifier outside the pattern ``unit-id`` is no unit.
    """
    held: list[Any] = []
    for _, node in match_nodes(units.path, data):
        held.extend([node] if units.single else node if isinstance(node, list) else [])
    identifiers: list[str] = []
    for item in held:
        value = item
        for key in units.identifier:
            value = value.get(key) if isinstance(value, dict) else None
        if matches("unit-id", value):
            identifiers.append(value)
    return identifiers
