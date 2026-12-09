"""
The keys of the section ``indexes`` that the read side reads: the field keys and the index types.

The read side resolves the type of an index and the key of a field of the index protocol, so it
reads the keys ``index_types``, ``default_index_type``, ``index_type_locations`` and
``field_keys``. The command line parses the rest of the section from
:attr:`anagraphe_read._configuration.Configuration.document`, and receives this part parsed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

from anagraphe_read._core.configuration import repository_path
from anagraphe_read._indexes.fields import FieldKeys
from anagraphe_read._indexes.types import TypePlacement, load_type_schemas, parse_placement

#: The keys of the section ``indexes`` that the read side parses.
READ_KEYS = frozenset({"index_types", "default_index_type", "index_type_locations", "field_keys"})


@dataclass(frozen=True)
class IndexReading:
    """The field keys, the index-type schemas and the placement of the types of a repository."""

    field_keys: FieldKeys = field(default_factory=FieldKeys)
    #: The index-type schemas, keyed by their ``$id``; empty without ``index_types``.
    schemas: Mapping[str, Mapping[str, Any]] = field(
        default_factory=lambda: MappingProxyType({})
    )
    placement: TypePlacement = field(default_factory=TypePlacement)


def parse_section(root: Path, raw: Mapping[str, Any], field_name: str = "indexes") -> IndexReading:
    """Parse the keys of the section ``indexes`` that the read side reads.

    A section without ``index_types`` loads no type schema, so each index takes the type
    ``plain``.

    Raises
    ------
    ConfigurationError
        If a key is invalid, as :meth:`FieldKeys.parse`, :func:`load_type_schemas` and
        :func:`parse_placement` state.
    """
    schemas = (
        load_type_schemas(
            repository_path(root, raw["index_types"], f"{field_name}.index_types")
        )
        if raw.get("index_types") is not None
        else {}
    )
    return IndexReading(
        field_keys=FieldKeys.parse(raw.get("field_keys"), f"{field_name}.field_keys"),
        schemas=MappingProxyType(schemas),
        placement=parse_placement(
            schemas,
            raw.get("default_index_type"),
            raw.get("index_type_locations"),
            field_name,
        ),
    )
