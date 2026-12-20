"""
The closure of the metadata of an index: the keys that neither Anagraphe, nor its type, nor the
metadata schema declares.

When the section ``indexes`` sets ``closed_metadata``, an index may hold only the common keys that
Anagraphe reads in every index, and the keys that the schema of its type or the metadata schema
declares. Both schemas declare keys by one rule, the walk
of :mod:`anagraphe.indexes.keywalk`: ``properties``, ``allOf`` and ``$ref`` declare their keys
whatever the values of the index, whereas ``anyOf``, ``oneOf`` and ``if`` select their subschemas
by matching the index. A schema of the frontmatter of every file can therefore declare the keys of
each role under a branch selected by the role.

The closure reports the undeclared keys alone. It matches the index against a subschema only to
select it, and reports no error of the metadata schema, since the validator of the repository
checks the values of the metadata.

A ``$ref`` of the metadata schema resolves as the reader of the categorical values resolves it: by
a path of the repository, relative to the file holding it or, when it opens on ``/``, to the root,
and by an absolute ``$id`` through the schema registry of the records.

Examples
--------
>>> from anagraphe.indexes.types import IndexType, IndexTypes
>>> schema = {"type": "object", "properties": {"role": {}, "tags": {}},
...           "anyOf": [{"required": ["role"], "properties": {"role": {"const": "index"}}},
...                     {"required": ["role"],
...                      "properties": {"role": {"const": "talk"}, "day": {}}}]}
>>> closure = MetadataClosure(schema, "metadata.schema.yml", SchemaReader(Path("."), None))
>>> types = IndexTypes({})
>>> closure.undeclared(types, types.types["plain"], {"role": "index", "day": 1, "groups": []})
('day',)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
from jsonschema.exceptions import SchemaError, UnknownType  # type: ignore[import-untyped]
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource, Unresolvable
from referencing.jsonschema import DRAFT202012

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.schemas import SCHEME, SchemaReader

from anagraphe.indexes.keywalk import KeyWalk, normalized
from anagraphe.indexes.slots import COMMON_KEYS
from anagraphe.indexes.types import IndexType, IndexTypes

#: The scheme and authority of the URI under which a schema file of the repository is registered
#: for matching. The path of the file becomes the path of the URI, so that the validator resolves a
#: relative ``$ref`` against the file holding it, and a ``$ref`` opening on ``/`` against the root of
#: the repository, as the schema reader resolves them.
REPOSITORY_URI = "file://"
#: The errors of a malformed schema met while matching an index against a subschema.
SCHEMA_ERRORS = (LookupError, Unresolvable, SchemaError, UnknownType, re.error, TypeError)


def _repository_uri(rel: str) -> str:
    """Return the URI of a schema file of the repository."""
    return f"{REPOSITORY_URI}/{rel}"


class MetadataClosure:
    """The keys that the metadata schema and the type of an index declare, and the keys that they
    leave undeclared.

    Parameters
    ----------
    document
        The parsed metadata schema.
    rel
        The path of the metadata schema, relative to the root of the repository.
    reader
        The reader that resolves the references of the schema.
    """

    def __init__(self, document: Mapping[str, Any], rel: str, reader: SchemaReader) -> None:
        self.document = document
        self.rel = rel
        self.reader = reader
        # referencing wraps its attrs classes in its own decorators, which hide from mypy the
        # keyword arguments of their constructors, ``retrieve`` here and ``ref`` below.
        self.registry: Registry = Registry(retrieve=self._retrieve)  # type: ignore[call-arg]
        self.walk = KeyWalk(self._resolve, self._validator)
        self._validators: dict[str, Draft202012Validator] = {}

    def _resolve(self, reference: str, base: str) -> tuple[Any, str] | None:
        """Return the node that a ``$ref`` of the schema file ``base`` names, with its file."""
        target = self.reader.resolve(reference, base, "")
        return None if target is None else (target[0], target[1])

    def _contents(self, rel: str) -> Any:
        """Return a schema file of the repository, its ``$id`` replaced by the URI of the file."""
        document = self.document if rel == self.rel else self.reader.document(rel)
        if isinstance(document, Mapping):
            return {**document, "$id": _repository_uri(rel)}
        return document

    def _retrieve(self, uri: str) -> Resource:
        """Return the schema file named by a URI that the registry does not yet hold."""
        rel = uri.removeprefix(f"{REPOSITORY_URI}/") if uri.startswith(REPOSITORY_URI) else None
        if rel is None and SCHEME.match(uri):
            target = self.reader.resolve(uri, self.rel, "")
            rel = target[1] if target is not None else None
        contents = self._contents(rel) if rel is not None else None
        if contents is None:
            raise NoSuchResource(ref=uri)  # type: ignore[call-arg]
        return Resource.from_contents(contents, default_specification=DRAFT202012)

    def _validator(self, rel: str) -> Draft202012Validator:
        """Return the validator rooted at a schema file of the repository."""
        if rel not in self._validators:
            self._validators[rel] = Draft202012Validator(
                self._contents(rel), registry=self.registry
            )
        return self._validators[rel]

    def undeclared(
        self, types: IndexTypes, kind: IndexType, data: Mapping[str, Any]
    ) -> tuple[str, ...]:
        """Return the keys of the metadata of an index that are no common key, and that neither its
        type nor the metadata schema declares, in the order of the metadata.

        Raises
        ------
        ConfigurationError
            If a schema is malformed, or a ``$ref`` names no node.
        """
        values = normalized(data)
        try:
            declared = (
                COMMON_KEYS
                | types.declared_keys(kind, values)
                | self.walk.declared(self._contents(self.rel), self.rel, values)
            )
        except SCHEMA_ERRORS as error:
            raise ConfigurationError(
                f"the keys of an index cannot be read from the schema of the type {kind.name} or"
                f" from the metadata schema {self.rel}: {error}"
            ) from error
        return tuple(key for key in values if key not in declared)


def read_closure(root: Path, path: Path, registry: Path | None = None) -> MetadataClosure:
    """Read the closure of the metadata schema at ``path``, inside the repository at ``root``, its
    absolute references resolved through the schema registry when one is given.

    Raises
    ------
    ConfigurationError
        If the schema cannot be read, is not a mapping, or breaks the metaschema of its dialect.
    """
    rel = path.relative_to(root).as_posix()
    reader = SchemaReader(root, registry)
    document = reader.document(rel)
    if not isinstance(document, Mapping):
        raise ConfigurationError(f"the metadata schema {rel} cannot be read as a mapping")
    try:
        Draft202012Validator.check_schema(document)
    except SchemaError as error:
        raise ConfigurationError(
            f"the metadata schema {rel} is malformed: {error.message}"
        ) from error
    return MetadataClosure(document, rel, reader)
