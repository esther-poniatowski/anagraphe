"""
The index-type schemas of a repository, and the resolution of the type of one index.

A repository declares its index types as JSON Schemas in the folder ``indexes.index_types``: a
schema declaring ``x-default-mode`` is a type, and a schema without it is a part that types
compose through ``allOf``. The read side loads the schemas and resolves the type of an index; the
command line reads the content of each type, its mode, its keys and its control files, from the
same schemas.

The type of an index is the type that the first matching glob of ``indexes.index_type_locations``
fixes, else its declared ``index_type`` when that names a loaded type, else
``indexes.default_index_type``, else the built-in type ``plain``. A declaration that disagrees with
its location, or names no loaded type, is a problem that the command line reports; the resolved
type does not change.

Examples
--------
>>> placement = TypePlacement(
...     frozenset({"plain", "module", "event"}),
...     (TypeLocation("events/*/_index.md", "event"),),
...     "module",
... )
>>> placement.resolve("events/2001_meeting/_index.md", None)
TypeResolution(name='event', problem=None)
>>> placement.resolve("events/2001_meeting/_index.md", "module")
TypeResolution(name='event', problem='the location events/*/_index.md fixes the type event')
>>> placement.resolve("notes/_index.md", "event").name, placement.resolve("notes/_index.md", None).name
('event', 'module')
"""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.yaml_text import load_yaml

#: The built-in type of an index outside every location, declaring no loaded type, when the
#: repository sets no default type: the mode ``registry``, no control file, no frontmatter schema.
PLAIN = "plain"
#: The annotation of a type schema naming its ordering mode, which marks a schema as a type.
MODE_ANNOTATION = "x-default-mode"
#: The annotation listing the control files that the control block of an index lists.
FILES_ANNOTATION = "x-expected-files"
#: The retired annotation that fixed the type of the indexes at a location.
RETIRED_LOCATION = "x-location"
#: The retired keys of an entry of ``x-expected-files``: the checks of the files that a folder
#: requires, and of their roles, belong to a layout tool (ADR 0014).
RETIRED_FILE_KEYS = ("required", "role")


def type_name(identifier: str) -> str:
    """Return the name of a type from the ``$id`` of its schema.

    Examples
    --------
    >>> type_name("index-types/event.schema.yaml")
    'event'
    """
    return Path(identifier).name.removesuffix(".schema.yaml")


def load_type_schemas(folder: Path) -> dict[str, dict[str, Any]]:
    """Read every schema of the folder of index types, keyed by its ``$id``.

    Raises
    ------
    ConfigurationError
        If the folder is absent or holds no schema, if a schema cannot be read or declares no
        ``$id``, if two schemas declare one ``$id``, if a type takes the built-in name ``plain``,
        or if a schema holds a retired annotation: ``x-location``, or ``required`` or ``role`` in
        an entry of ``x-expected-files``.
    """
    if not folder.is_dir():
        raise ConfigurationError(f"index-types directory does not exist: {folder}")
    schemas: dict[str, dict[str, Any]] = {}
    for path in sorted(folder.glob("*.schema.yaml")):
        try:
            parsed = load_yaml(path.read_text(encoding="utf-8"))
        except OSError as error:
            raise ConfigurationError(f"cannot read index-type schema {path}: {error}") from error
        except yaml.YAMLError as error:
            raise ConfigurationError(f"cannot parse index-type schema {path}: {error}") from error
        if not isinstance(parsed, dict):
            raise ConfigurationError(f"{path} must contain a YAML mapping")
        identifier = parsed.get("$id")
        if not isinstance(identifier, str) or not identifier:
            raise ConfigurationError(f"{path} must declare a non-empty $id")
        if identifier in schemas:
            raise ConfigurationError(f"duplicate index-type schema identifier: {identifier}")
        _reject_retired(path, parsed)
        if MODE_ANNOTATION in parsed and type_name(identifier) == PLAIN:
            raise ConfigurationError(f"{path}: the type {PLAIN} is built in; rename the type")
        schemas[identifier] = parsed
    if not schemas:
        raise ConfigurationError(f"index-types directory contains no schema files: {folder}")
    return schemas


def load_type_folders(folders: Sequence[Path]) -> dict[str, dict[str, Any]]:
    """Read the schemas of several folders of index types, keyed by their ``$id``.

    A schema that a later folder declares again under one ``$id`` is read once when its content
    equals the first, as Kleisis admits two copies of one ``$id`` with identical content.

    Raises
    ------
    ConfigurationError
        If a folder fails :func:`load_type_schemas`, or if two folders declare one ``$id`` with
        different content.
    """
    schemas: dict[str, dict[str, Any]] = {}
    origins: dict[str, Path] = {}
    for folder in folders:
        for identifier, schema in load_type_schemas(folder).items():
            if identifier in schemas and schemas[identifier] != schema:
                raise ConfigurationError(
                    f"the index-type schema {identifier} differs between {origins[identifier]} "
                    f"and {folder}"
                )
            schemas.setdefault(identifier, schema)
            origins.setdefault(identifier, folder)
    return schemas


def _reject_retired(path: Path, schema: Mapping[str, Any]) -> None:
    """Raise on a retired annotation of a schema, naming the construction that replaces it."""
    if RETIRED_LOCATION in schema:
        name = type_name(str(schema.get("$id", path.name)))
        raise ConfigurationError(
            f"{path}: {RETIRED_LOCATION} is retired: write "
            f"'{schema[RETIRED_LOCATION]}': {name} under indexes.index_type_locations"
        )
    for entry in schema.get(FILES_ANNOTATION) or ():
        retired = [key for key in RETIRED_FILE_KEYS if isinstance(entry, Mapping) and key in entry]
        if retired:
            raise ConfigurationError(
                f"{path}: the entry {entry.get('name')} of {FILES_ANNOTATION} holds "
                f"{' and '.join(retired)}, which are retired: an entry names a control file "
                "alone, and a layout tool checks the files that a folder requires and their roles"
            )


@dataclass(frozen=True)
class TypeLocation:
    """A glob of index paths, and the type that it fixes for the indexes that it matches."""

    glob: str
    type: str

    def holds(self, rel: str) -> bool:
        """Whether the glob matches an index path, ``*`` matching within one folder name.

        Examples
        --------
        >>> location = TypeLocation("bundles/*/_index.md", "bundle")
        >>> location.holds("bundles/one/_index.md"), location.holds("bundles/one/md/_index.md")
        (True, False)
        """
        parts, pattern = rel.split("/"), self.glob.split("/")
        return len(parts) == len(pattern) and all(
            fnmatch.fnmatchcase(part, segment) for part, segment in zip(parts, pattern)
        )


@dataclass(frozen=True)
class TypeResolution:
    """The type of one index, and the problem of its declaration, None without one."""

    name: str
    problem: str | None = None


@dataclass(frozen=True)
class TypePlacement:
    """The loaded types of a repository, the locations that fix a type, and the default type."""

    #: The names of the loaded types, the built-in type ``plain`` included.
    names: frozenset[str] = frozenset({PLAIN})
    locations: tuple[TypeLocation, ...] = ()
    default: str = PLAIN

    def located(self, rel: str) -> TypeLocation | None:
        """Return the first location whose glob matches an index path, None outside all."""
        return next((location for location in self.locations if location.holds(rel)), None)

    def resolve(self, rel: str, declared: str | None) -> TypeResolution:
        """Return the type of the index at a repository-relative path, and its problem."""
        located = self.located(rel)
        fallback = located.type if located is not None else self.default
        if declared is not None and declared not in self.names:
            return TypeResolution(fallback, f"unknown index type: {declared}")
        if declared is not None and located is not None and declared != located.type:
            return TypeResolution(
                located.type, f"the location {located.glob} fixes the type {located.type}"
            )
        return TypeResolution(declared if declared is not None else fallback)


def parse_placement(
    schemas: Mapping[str, Mapping[str, Any]],
    default: Any,
    locations: Any,
    field_name: str,
) -> TypePlacement:
    """Return the placement of the types that ``default_index_type`` and
    ``index_type_locations`` declare, over the loaded type schemas.

    Raises
    ------
    ConfigurationError
        If the default type or a type of the locations names no loaded type, or if the locations
        are not a mapping from a glob to a type name.

    Examples
    --------
    >>> schemas = {"event.schema.yaml": {"x-default-mode": "sequence"}, "part.schema.yaml": {}}
    >>> placement = parse_placement(schemas, None, {"events/*/_index.md": "event"}, "indexes")
    >>> sorted(placement.names), placement.default
    (['event', 'plain'], 'plain')
    >>> try:
    ...     parse_placement(schemas, "part", None, "indexes")
    ... except ConfigurationError as error:
    ...     print(error)
    indexes.default_index_type names no loaded type: part; the types are event, plain
    """
    names = frozenset(
        type_name(identifier) for identifier, schema in schemas.items() if MODE_ANNOTATION in schema
    ) | {PLAIN}

    def loaded(name: Any, where: str) -> str:
        if not isinstance(name, str) or name not in names:
            raise ConfigurationError(
                f"{where} names no loaded type: {name}; the types are {', '.join(sorted(names))}"
            )
        return name

    if locations is not None and not isinstance(locations, Mapping):
        raise ConfigurationError(
            f"{field_name}.index_type_locations must map a glob of index paths to a type"
        )
    parsed = tuple(
        TypeLocation(str(glob), loaded(name, f"{field_name}.index_type_locations.{glob}"))
        for glob, name in (locations or {}).items()
    )
    return TypePlacement(
        names,
        parsed,
        loaded(default, f"{field_name}.default_index_type") if default is not None else PLAIN,
    )
