"""
The declarations that the schema of a contract makes for the logical targets.

The walk of :mod:`anagraphe_read._core.schemas` reads six keywords on the nodes of the schema, each node
taken with the key path of the values that it describes:

- ``x-identifier`` on a node of the root, reached through ``allOf`` and ``$ref``, names the field
  holding the identifier of the record, as a dotted path of property names;
- ``x-identifier`` on a definition reached as the items of an array names the field holding the
  identifier of each item, and makes each item a unit of the record;
- ``x-identifier`` on a definition reached as the value of a property names the field holding the
  identifier of that object, and makes the object a single unit of the record;
- a ``$ref`` equal to the URI of the definition ``target`` makes its value a target field, and
  ``x-target-contract`` on a node of the same key path lists the contracts that its record must
  satisfy;
- ``x-implements`` on a node of the root names the contracts that the records of the contract also
  implement;
- ``x-units`` on a node lists the field paths, from the root of the record, of the units that its
  values name: each path names an array whose items ``x-identifier`` declares as units, or an
  object that ``x-identifier`` declares as a single unit. The wildcard ``[*]`` of a path steps into
  every item of an array, so that one path names the arrays nested in the items of another;
- ``x-own-field: true`` on a node makes each of its values the field path of a field of the same
  record.

A node reached through ``anyOf`` or ``oneOf`` describes only the values matching its branch. Its
``x-identifier`` is therefore not read, and a value of its target field is read as a target only
when the value is a mapping.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from anagraphe_read._core.issues import pointer
from anagraphe_read._core.schemas import (
    Items,
    Property,
    SchemaNode,
    SchemaProblem,
    SchemaReader,
    Step,
)
from anagraphe_read._targets.field_paths import (
    ANY_KEY,
    FieldPathError,
    PatternSegment,
    parse_field_path_pattern,
)
from anagraphe_read._targets.kinds import (
    INVALID_IDENTIFIER_DECLARATION,
    INVALID_OWN_FIELD_DECLARATION,
    INVALID_TARGET_CONTRACT,
    INVALID_UNITS_DECLARATION,
)
from anagraphe_read._targets.model import parse_contracts
from anagraphe_read._targets.resource import ADDRESSING_ID, TARGET_REFERENCE, matches

#: The keyword naming the field of an identifier.
IDENTIFIER = "x-identifier"
#: The keyword typing a target field by the contracts of its record.
TARGET_CONTRACT = "x-target-contract"
#: The keyword naming the contracts that a root schema implements.
IMPLEMENTS = "x-implements"
#: The keyword naming the arrays of units of the same record that the values of a field name.
UNITS = "x-units"
#: The keyword declaring that the values of a field name fields of the same record.
OWN_FIELD = "x-own-field"


@dataclass(frozen=True)
class TargetField:
    """A field of a record whose values are logical targets."""

    path: tuple[Step, ...]
    #: Whether every node reaching the definition does so through ``anyOf`` or ``oneOf``, so that a
    #: value is a target only when it is a mapping.
    conditional: bool
    #: The valid declarations of ``x-target-contract`` at the key path of the field; the record of
    #: a target satisfies each of them.
    contracts: tuple[tuple[str, ...], ...] = ()


@dataclass(frozen=True)
class UnitDeclaration:
    """The items of an array of a record that form its units, or an object of a record that forms a
    single unit, with the field of their identifier."""

    #: The key path of the units: its last step names every item of an array, or the property
    #: holding a single object.
    path: tuple[Step, ...]
    identifier: tuple[str, ...]


@dataclass(frozen=True)
class UnitList:
    """The units of a record named by an entry of ``x-units``: the items of an array, or a single
    object, in each place that the wildcards of the entry reach."""

    #: The entry as written, a field path from the root of the record, with or without ``[*]``.
    text: str
    path: tuple[PatternSegment, ...]
    #: The field of the identifier of each unit, from its declaration of units.
    identifier: tuple[str, ...]
    #: Whether the entry names a single object, rather than an array whose items are units.
    single: bool = False


@dataclass(frozen=True)
class UnitReference:
    """A field of a record whose values name units of the same record, among the units named by one
    declaration of ``x-units``."""

    path: tuple[Step, ...]
    lists: tuple[UnitList, ...]


@dataclass(frozen=True)
class ContractSchema:
    """What the schema of one contract declares for the targets."""

    contract: str
    #: The field of the identifier of a record; None when the schema declares none, so that the
    #: default applies.
    identifier: tuple[str, ...] | None = None
    units: tuple[UnitDeclaration, ...] = ()
    targets: tuple[TargetField, ...] = ()
    #: The contracts named by ``x-implements`` at the root.
    implements: tuple[str, ...] = ()
    #: The fields declaring ``x-units``, one entry per valid declaration; a value of the field
    #: names a unit named by each of its declarations.
    references: tuple[UnitReference, ...] = ()
    #: The key path of each field declaring ``x-own-field``, whose values name fields of the record.
    own_fields: tuple[tuple[Step, ...], ...] = ()


@dataclass
class Declarations:
    """The declarations of each contract of a registry, read from its schema once.

    The invalid declarations met are recorded under :attr:`problems`, each once.
    """

    reader: SchemaReader
    problems: list[SchemaProblem] = field(default_factory=list, init=False)
    _schemas: dict[str, ContractSchema | None] = field(default_factory=dict, init=False)

    def of(self, contract: str) -> ContractSchema | None:
        """Return the declarations of a contract, None when the registry holds no readable schema
        for it."""
        if contract not in self._schemas:
            start = self.reader.root_of(contract)
            self._schemas[contract] = None if start is None else self._read(contract, start)
        return self._schemas[contract]

    def _read(self, contract: str, start: SchemaNode) -> ContractSchema:
        """Read the declarations of a contract from the nodes of its schema."""
        nodes = [
            node
            for node in self.reader.walk(start, opaque=frozenset({ADDRESSING_ID}))
            if node.path is not None
        ]
        paths = {node.path for node in nodes}
        identifier: tuple[str, ...] | None = None
        units: dict[UnitDeclaration, None] = {}
        targets: dict[tuple[Step, ...], bool] = {}
        contracts: dict[tuple[Step, ...], list[tuple[str, ...]]] = {}
        implements: dict[str, None] = {}
        referencing: list[SchemaNode] = []
        own_fields: dict[tuple[Step, ...], None] = {}
        for node in nodes:
            assert node.path is not None
            value = node.value
            if IDENTIFIER in value and not node.conditional:
                if not node.path or isinstance(node.path[-1], (Items, Property)):
                    segments = self._identifier(node, paths)
                    if segments is not None and not node.path:
                        identifier = identifier or segments
                    elif segments is not None:
                        units[UnitDeclaration(node.path, segments)] = None
            if TARGET_CONTRACT in value:
                entries = self._contracts(node)
                if entries is not None and entries not in contracts.setdefault(node.path, []):
                    contracts[node.path].append(entries)
            if value.get("$ref") == TARGET_REFERENCE:
                targets[node.path] = targets.get(node.path, True) and node.conditional
            if IMPLEMENTS in value and not node.path and not node.conditional:
                implements.update(dict.fromkeys(_names(value[IMPLEMENTS])))
            if UNITS in value:
                referencing.append(node)
            if OWN_FIELD in value and self._own_field(node):
                own_fields[node.path] = None
        references: dict[UnitReference, None] = {}
        for node in referencing:
            lists = self._unit_lists(node, {unit.path: unit.identifier for unit in units})
            if lists is not None:
                assert node.path is not None
                references[UnitReference(node.path, lists)] = None
        return ContractSchema(
            contract,
            identifier,
            tuple(units),
            tuple(
                TargetField(path, conditional, tuple(contracts.get(path, ())))
                for path, conditional in targets.items()
            ),
            tuple(implements),
            tuple(references),
            tuple(own_fields),
        )

    def _own_field(self, node: SchemaNode) -> bool:
        """Whether the ``x-own-field`` of a node is valid, after recording why it is not."""
        value: Any = node.value[OWN_FIELD]
        if value is True:
            return True
        self._problem(
            INVALID_OWN_FIELD_DECLARATION,
            node,
            node.at + pointer(OWN_FIELD),
            f"{OWN_FIELD} must be true, not {value!r}",
        )
        return False

    def _identifier(
        self, node: SchemaNode, paths: set[tuple[Step, ...] | None]
    ) -> tuple[str, ...] | None:
        """Return the field named by the ``x-identifier`` of a node, None after recording why the
        declaration is invalid."""
        value: Any = node.value[IDENTIFIER]
        at = node.at + pointer(IDENTIFIER)
        if not matches("property-path", value):
            self._problem(
                INVALID_IDENTIFIER_DECLARATION,
                node,
                at,
                f"{IDENTIFIER} {value!r} is not a dotted path of property names, such as "
                "about.id",
            )
            return None
        segments = tuple(value.split("."))
        assert node.path is not None
        if (*node.path, *(Property(name) for name in segments)) not in paths:
            self._problem(
                INVALID_IDENTIFIER_DECLARATION,
                node,
                at,
                f"{IDENTIFIER} {value} names no property of its schema",
            )
            return None
        return segments

    def _unit_lists(
        self, node: SchemaNode, units: dict[tuple[Step, ...], tuple[str, ...]]
    ) -> tuple[UnitList, ...] | None:
        """Return the units named by the ``x-units`` of a node, None after recording why the
        declaration is invalid.

        Each entry is a field path from the root of the record. A key of the path steps into a
        property, and a position or the wildcard ``[*]`` into the items of an array. The path names
        an array whose items a declaration of units covers, else, when its last segment is a key, an
        object that a declaration of units makes a single unit. The wildcard ``*`` is invalid, since
        the values of a mapping under undeclared keys are no units.
        """
        value: Any = node.value[UNITS]
        at = node.at + pointer(UNITS)
        if not isinstance(value, list) or not value:
            self._problem(
                INVALID_UNITS_DECLARATION,
                node,
                at,
                f"{UNITS} must be a non-empty list of field paths, not {value!r}",
            )
            return None
        lists: list[UnitList] = []
        for entry in value:
            try:
                path = parse_field_path_pattern(entry) if isinstance(entry, str) else None
            except FieldPathError as error:
                self._problem(
                    INVALID_UNITS_DECLARATION, node, at, f"{UNITS} entry {entry!r}: {error}"
                )
                return None
            if path is None:
                self._problem(
                    INVALID_UNITS_DECLARATION,
                    node,
                    at,
                    f"{UNITS} entry {entry!r} is not a field path",
                )
                return None
            if ANY_KEY in path:
                self._problem(
                    INVALID_UNITS_DECLARATION,
                    node,
                    at,
                    f"{UNITS} entry {entry!r} holds the wildcard *, and admits only [*]",
                )
                return None
            steps = tuple(Property(part) if isinstance(part, str) else Items() for part in path)
            identifier = units.get((*steps, Items()))
            single = identifier is None and bool(path) and isinstance(path[-1], str)
            if single:
                identifier = units.get(steps)
            if identifier is None:
                self._problem(
                    INVALID_UNITS_DECLARATION,
                    node,
                    at,
                    f"{UNITS} entry {entry} names neither an array of the record whose items "
                    f"declare {IDENTIFIER} nor an object that declares it",
                )
                return None
            lists.append(UnitList(entry, path, identifier, single))
        return tuple(lists)

    def _contracts(self, node: SchemaNode) -> tuple[str, ...] | None:
        """Return the entries of the ``x-target-contract`` of a node, None after recording why the
        declaration is invalid."""
        try:
            return parse_contracts(node.value[TARGET_CONTRACT])
        except ValueError as error:
            self._problem(
                INVALID_TARGET_CONTRACT, node, node.at + pointer(TARGET_CONTRACT), str(error)
            )
            return None

    def _problem(self, kind: str, node: SchemaNode, at: str, detail: str) -> None:
        """Record an invalid declaration, once."""
        problem = SchemaProblem(kind, node.rel, at, detail)
        if problem not in self.problems:
            self.problems.append(problem)


def _names(value: Any) -> tuple[str, ...]:
    """Return the contracts named by ``x-implements``: a string, or a list of strings."""
    items = [value] if isinstance(value, str) else value if isinstance(value, list) else []
    return tuple(item for item in items if isinstance(item, str))
