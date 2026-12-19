"""
The keys of the section ``indexes`` that the read side reads: the field keys, the index types and
the path of the metadata schema.

The read side resolves the type of an index and the key of a field of the index protocol, so it
reads the keys ``index_types``, ``default_index_type``, ``index_type_locations`` and
``field_keys``. It also places the file of ``metadata_schema``, whose contents it leaves unread. The command line parses the rest of the section from
:attr:`anagraphe_read._configuration.Configuration.document`, and receives this part parsed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

from anagraphe_read._core.configuration import ConfigurationError, repository_path
from anagraphe_read._indexes.fields import FieldKeys
from anagraphe_read._indexes.types import TypePlacement, load_type_folders, parse_placement

#: The keys of the section ``indexes`` that the read side parses.
READ_KEYS = frozenset(
    {
        "index_types",
        "default_index_type",
        "index_type_locations",
        "field_keys",
        "metadata_schema",
    }
)


@dataclass(frozen=True)
class IndexReading:
    """The field keys, the index types and the metadata schema that a repository declares."""

    field_keys: FieldKeys = field(default_factory=FieldKeys)
    #: The index-type schemas, keyed by their ``$id``; empty without ``index_types``.
    schemas: Mapping[str, Mapping[str, Any]] = field(default_factory=lambda: MappingProxyType({}))
    placement: TypePlacement = field(default_factory=TypePlacement)
    #: The file of the JSON Schema of the metadata of the files; None without ``metadata_schema``.
    metadata_schema: Path | None = None


def parse_section(root: Path, raw: Mapping[str, Any], field_name: str = "indexes") -> IndexReading:
    """Parse the keys of the section ``indexes`` that the read side reads.

    The key ``index_types`` names one folder of index-type schemas, or a list of folders, such as
    the folders in which a delivery places the types of each owner. A section without
    ``index_types`` loads no type schema, so each index takes the type ``plain``.

    Raises
    ------
    ConfigurationError
        If a key is invalid, as :meth:`FieldKeys.parse`, :func:`load_type_folders` and
        :func:`parse_placement` state, if ``index_types`` is neither a path nor a non-empty list of
        paths, or if ``metadata_schema`` names no path inside the repository.
    """
    schemas = load_type_folders(_type_folders(root, raw.get("index_types"), field_name))
    metadata_schema = raw.get("metadata_schema")
    return IndexReading(
        field_keys=FieldKeys.parse(raw.get("field_keys"), f"{field_name}.field_keys"),
        schemas=MappingProxyType(schemas),
        placement=parse_placement(
            schemas,
            raw.get("default_index_type"),
            raw.get("index_type_locations"),
            field_name,
        ),
        metadata_schema=(
            repository_path(root, metadata_schema, f"{field_name}.metadata_schema")
            if metadata_schema is not None
            else None
        ),
    )


def _type_folders(root: Path, value: Any, field_name: str) -> tuple[Path, ...]:
    """Return the folders of index types that ``index_types`` names, none when it is absent."""
    where = f"{field_name}.index_types"
    if value is None:
        return ()
    if isinstance(value, str):
        return (repository_path(root, value, where),)
    if not isinstance(value, list) or not value:
        raise ConfigurationError(f"{where} must name a folder, or a non-empty list of folders")
    return tuple(
        repository_path(root, item, f"{where}[{number}]") for number, item in enumerate(value, 1)
    )
