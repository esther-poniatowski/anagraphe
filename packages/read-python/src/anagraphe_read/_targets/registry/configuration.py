"""
The section ``records`` of ``anagraphe.yml``, which enables the commands of the record registry.

The section declares one optional key, ``path``, the file of the registry relative to the root,
``.record-registry.yml`` by default. The walk of the records is that of the section ``targets``,
with its exclusions and its schema registry, so the section ``records`` requires that section.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from anagraphe_read._core.configuration import ConfigurationError, known_keys, repository_path

#: The keys of the section ``records``.
SECTION_KEYS = frozenset({"path"})
#: The file of the registry when the section names none, at the root. The name is hidden, since
#: only tools read and write the file.
DEFAULT_PATH = ".record-registry.yml"
#: The default before the hidden one. A commit that holds it cannot be renamed, so the resolver
#: still reads it in a selected state; the root of a repository must rename it or declare it.
FORMER_DEFAULT_PATH = "record-registry.yml"


@dataclass(frozen=True)
class RecordsConfig:
    """The resolved declaration of the record registry of one repository."""

    #: The file of the registry, resolved below the root.
    path: Path
    #: The same file, relative to the root, as the findings name it.
    rel: str


def parse_section(root: Path, raw: Mapping[str, Any], field_name: str = "records") -> RecordsConfig:
    """Validate and resolve the section ``records``.

    Raises
    ------
    ConfigurationError
        If the section declares another key, or a path that is empty, absolute or outside the
        repository, or if it declares no path while only the former default file exists.
    """
    known_keys(raw, SECTION_KEYS, field_name)
    if "path" not in raw:
        _refuse_former_default(root, field_name)
    path = repository_path(root, raw.get("path", DEFAULT_PATH), f"{field_name}.path")
    if path == root or path.is_dir():
        raise ConfigurationError(f"{field_name}.path must name a file, not a folder")
    return RecordsConfig(path, path.relative_to(root).as_posix())


def _refuse_former_default(root: Path, field_name: str) -> None:
    """Refuse a root whose registry still has the former default name.

    Read as absent, that registry would be generated again without its retired identifiers,
    which no walk can recover.
    """
    if (root / FORMER_DEFAULT_PATH).is_file() and not (root / DEFAULT_PATH).exists():
        raise ConfigurationError(
            f"{field_name} declares no path, and the default registry is {DEFAULT_PATH}: rename "
            f"{FORMER_DEFAULT_PATH} to {DEFAULT_PATH}, or declare {field_name}: "
            f"{{path: {FORMER_DEFAULT_PATH}}}"
        )
