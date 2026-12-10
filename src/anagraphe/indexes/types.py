"""
Types of index, read from their JSON Schemas, and the type of one index.

The decision on index types composes each type from parts with ``allOf``. A part declares the keys
that it adds to the frontmatter of an index, and a type schema adds two annotations: its default
ordering mode (``x-default-mode``) and the control files that the control block of its index lists
(``x-expected-files``), each named by ``name`` alone. The read side loads the schemas and resolves
the type of an index, as :mod:`anagraphe_read._indexes.types` states; this module reads the content
of each type from the same schemas, and the index check validates the metadata of each index
against the schema of its type.

The built-in type ``plain`` lists no control file and checks no frontmatter, under the mode
``registry``. An index takes it when the repository sets no default type, outside every location,
without a declaration naming a loaded type.

Examples
--------
>>> from anagraphe_read._indexes.types import TypeLocation, TypePlacement
>>> schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
...           "type": "object", "properties": {}}
>>> schemas = {
...     "series.schema.yaml": {**schema, "$id": "series.schema.yaml",
...                            "x-default-mode": "sequence",
...                            "x-expected-files": [{"name": "plan.md"}]},
... }
>>> placement = TypePlacement(frozenset({"plain", "series"}),
...                           (TypeLocation("series/*/_index.md", "series"),))
>>> types = IndexTypes(schemas, placement)
>>> kind, problems = types.resolve("series/2001-02-meeting/_index.md", None)
>>> kind.name, kind.expected, problems
('series', ('plan.md',), [])
>>> types.resolve("notes/_index.md", None)[0].name
'plain'
"""

from __future__ import annotations

import urllib.parse

import datetime
from dataclasses import dataclass
from typing import Any, Mapping

from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from referencing import Registry, Resource
from referencing.exceptions import CannotDetermineSpecification

from anagraphe_read._indexes.types import (
    FILES_ANNOTATION,
    MODE_ANNOTATION,
    PLAIN,
    TypePlacement,
    type_name,
)

from anagraphe.indexes.keywalk import KeyWalk
from anagraphe.indexes.retired import RETIRED_MODES, retired_mode
from anagraphe.indexes.slots import MODES


def iso_values(data: Mapping[str, Any]) -> dict[str, Any]:
    """Return frontmatter values with each date written in ISO form, as the schemas expect."""
    return {
        key: (value.isoformat() if isinstance(value, (datetime.date, datetime.datetime)) else value)
        for key, value in data.items()
    }


@dataclass(frozen=True)
class SchemaViolation:
    """One error of the schema of a type on the metadata of an index, located by its key path."""

    #: The keys and items leading from the root of the metadata to the value in error.
    path: tuple[str | int, ...]
    message: str

    @property
    def detail(self) -> str:
        """Return the message prefixed by the dotted path, or by ``frontmatter`` at the root."""
        return f"{'.'.join(str(step) for step in self.path) or 'frontmatter'}: {self.message}"


@dataclass(frozen=True)
class IndexType:
    """One type of index: its keys, its default mode and the control files that it lists."""

    name: str
    version: int
    default_mode: str
    #: The keys that the parts of the type add to the frontmatter of an index.
    keys: frozenset[str]
    #: The names of the control files that the control block lists, in their order.
    expected: tuple[str, ...] = ()


#: The built-in type: the mode registry, no key, no control file and no frontmatter schema.
PLAIN_TYPE = IndexType(PLAIN, 1, "registry", frozenset())


class IndexTypes:
    """The types of index declared by the schemas of one folder, and their placement.

    Raises
    ------
    ValueError
        If a schema declares no dialect, or a type names an unknown or retired mode.
    """

    def __init__(
        self, schemas: Mapping[str, Mapping[str, Any]], placement: TypePlacement | None = None
    ) -> None:
        self.schemas = {identifier: dict(schema) for identifier, schema in schemas.items()}
        self.placement = placement or TypePlacement()
        try:
            self.registry: Registry = Registry().with_resources(
                [
                    (identifier, Resource.from_contents(schema))
                    for identifier, schema in self.schemas.items()
                ]
            )
        except CannotDetermineSpecification as error:
            undeclared = sorted(
                identifier for identifier, schema in self.schemas.items() if "$schema" not in schema
            )
            raise ValueError(
                f"invalid index-type schemas: {', '.join(undeclared)} declare no $schema dialect"
            ) from error
        self.types = {PLAIN: PLAIN_TYPE} | {
            type_name(identifier): self._type(identifier)
            for identifier, schema in self.schemas.items()
            if MODE_ANNOTATION in schema
        }

    def _parts(self, identifier: str) -> list[dict[str, Any]]:
        """Return a schema and the parts that it references through ``allOf``, recursively.

        A relative ``$ref`` resolves against the ``$id`` of its schema, and an absolute one names
        the ``$id`` of a part, which may come from another folder of ``index_types``.

        Examples
        --------
        >>> dialect = "https://json-schema.org/draft/2020-12/schema"
        >>> types = IndexTypes({
        ...     "https://a.org/base.schema.yaml": {
        ...         "$schema": dialect, "x-expected-files": [{"name": "TODO.md"}]},
        ...     "t/kind.schema.yaml": {
        ...         "$schema": dialect, "x-default-mode": "registry",
        ...         "allOf": [{"$ref": "https://a.org/base.schema.yaml"}]}})
        >>> types.types["kind"].expected
        ('TODO.md',)
        """
        schema = self.schemas[identifier]
        found = [schema]
        for entry in schema.get("allOf", ()):
            if "$ref" in entry:
                part = urllib.parse.urljoin(identifier, str(entry["$ref"])).split("#", 1)[0]
                if part not in self.schemas:
                    raise ValueError(f"{identifier}: allOf names no loaded schema: {part}")
                found.extend(self._parts(part))
        return found

    def _type(self, identifier: str) -> IndexType:
        parts = self._parts(identifier)
        schema = parts[0]
        mode = str(schema[MODE_ANNOTATION])
        if mode in RETIRED_MODES:
            raise ValueError(f"{identifier}: {MODE_ANNOTATION}: {retired_mode(mode)}")
        if mode not in MODES:
            raise ValueError(
                f"{identifier}: {MODE_ANNOTATION} must be one of {', '.join(MODES)}, not {mode}"
            )
        return IndexType(
            name=type_name(identifier),
            version=int(schema.get("schema_version", 1)),
            default_mode=mode,
            keys=frozenset(key for part in parts for key in part.get("properties", {})),
            expected=tuple(
                str(spec["name"]) for part in parts for spec in part.get(FILES_ANNOTATION, ())
            ),
        )

    @property
    def keys(self) -> frozenset[str]:
        """The keys added by any type, admitted on an index whose type is not yet settled."""
        return frozenset(key for kind in self.types.values() for key in kind.keys)

    def resolve(self, rel: str, declared: str | None) -> tuple[IndexType, list[str]]:
        """Return the type of an index, and the problems of its declaration.

        The read side resolves the type, so the type of an index is the same for every tool.
        """
        resolution = self.placement.resolve(rel, declared)
        problems = [resolution.problem] if resolution.problem is not None else []
        return (self.types[resolution.name], problems)

    def identifier(self, kind: IndexType) -> str | None:
        """Return the identifier of the schema of a type; None for the built-in type ``plain``."""
        return next(
            (identifier for identifier in self.schemas if type_name(identifier) == kind.name),
            None,
        )

    def _resolve(self, reference: str, base: str) -> tuple[Any, str] | None:
        """Return the node that a ``$ref`` of the schema ``base`` names, with its schema."""
        address, _, fragment = urllib.parse.urljoin(base, reference).partition("#")
        address = address or base
        if address not in self.schemas:
            return None
        node: Any = self.schemas[address]
        for part in [part for part in urllib.parse.unquote(fragment).split("/") if part]:
            key = part.replace("~1", "/").replace("~0", "~")
            if isinstance(node, Mapping) and key in node:
                node = node[key]
            elif isinstance(node, list) and key.isdigit() and int(key) < len(node):
                node = node[int(key)]
            else:
                return None
        return node, address

    def declared_keys(self, kind: IndexType, data: Mapping[str, Any]) -> frozenset[str]:
        """Return the keys of the metadata of an index that the schema of its type declares, as
        :class:`~anagraphe.indexes.keywalk.KeyWalk` reads them.

        The built-in type ``plain`` declares no key.

        Raises
        ------
        LookupError
            If a ``$ref`` of the schema names no loaded node.
        """
        identifier = self.identifier(kind)
        if identifier is None:
            return frozenset()
        walk = KeyWalk(
            self._resolve,
            lambda base: Draft202012Validator(self.schemas[base], registry=self.registry),
        )
        return walk.declared(self.schemas[identifier], identifier, data)

    def validate(self, kind: IndexType, data: Mapping[str, Any]) -> list[SchemaViolation]:
        """Return the errors of the schema of a type, applied to a frontmatter, in key order.

        The built-in type ``plain`` holds no schema, so it returns no error.

        Examples
        --------
        >>> series = {"$schema": "https://json-schema.org/draft/2020-12/schema",
        ...           "$id": "series.schema.yaml", "type": "object",
        ...           "x-default-mode": "sequence",
        ...           "properties": {"url": {"type": "string",
        ...                                  "pattern": "^https?://\\\\S+$"}}}
        >>> types = IndexTypes({"series.schema.yaml": series})
        >>> [violation.detail for violation in types.validate(
        ...     types.types["series"], {"date": datetime.date(2001, 2, 3), "url": "example.org"})]
        ["url: 'example.org' does not match '^https?://\\\\\\\\S+$'"]
        >>> types.validate(types.types["plain"], {"url": 1})
        []
        """
        identifier = self.identifier(kind)
        if identifier is None:
            return []
        validator = Draft202012Validator(self.schemas[identifier], registry=self.registry)
        return [
            SchemaViolation(tuple(error.absolute_path), error.message)
            for error in sorted(
                validator.iter_errors(iso_values(data)),
                key=lambda error: list(error.absolute_path),
            )
        ]
