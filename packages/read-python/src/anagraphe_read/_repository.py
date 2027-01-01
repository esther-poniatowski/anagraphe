"""
The composition of the read side of one repository, and the facade that the interface exposes.

The composition builds, from the configuration of a repository and a state provider, the objects
that every reader of the repository needs: the identity of the repository, the walk of its records
with the declarations of their contracts, the key binding a record to its contract, the resolution
context, the record resolver and the binding resolver. Each object is built at its first use, and
once. The command line of Anagraphe and :func:`open_repository` both build their objects through
:func:`compose`, so the wiring exists once.
"""

from __future__ import annotations

import copy
import posixpath
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path, PurePosixPath
from typing import Any

from anagraphe_read._bindings.model import Binding, Role
from anagraphe_read._bindings.resolution import BindingResolver
from anagraphe_read._configuration import Configuration, load_configuration
from anagraphe_read._core.configuration import ConfigurationError, discover_configuration
from anagraphe_read._core.exclusions import Exemptions
from anagraphe_read._core.metadata import MetadataReader
from anagraphe_read._core.published import ADDRESSING_FILE, schema
from anagraphe_read._core.schemas import DEFAULT_BINDING
from anagraphe_read._indexes.configuration import IndexReading
from anagraphe_read._indexes.fields import IndexField
from anagraphe_read._resolution.context import ResolutionContext, build_context
from anagraphe_read._resolution.git import GitProvider, default_cache
from anagraphe_read._resolution.provider import StateProvider
from anagraphe_read._resolution.resolver import RecordRead, RecordResolver, Resolution
from anagraphe_read._references.configuration import ReadReferences
from anagraphe_read._references.pointers import Mention, Pointer, PointerReader
from anagraphe_read._targets.declarations import Declarations
from anagraphe_read._targets.identity import Identity, repository_identity
from anagraphe_read._targets.model import Target
from anagraphe_read._targets.positions import position
from anagraphe_read._targets.walk import RecordWalk


def git_provider(cache: Path | None = None) -> StateProvider:
    """Return the Git provider of ADR 0010, which reads the clone of each state, then the cache.

    The cache is the folder named by the variable ``ANAGRAPHE_CACHE``, else ``anagraphe/states``
    below the cache folder of the user, unless ``cache`` names another bare repository. The
    provider reads offline; ``anagraphe states fetch`` fills the cache.
    """
    return GitProvider(cache if cache is not None else default_cache())


def addressing_schema() -> dict[str, Any]:
    """Return a copy of the resource ``addressing.v1``, whose ``$id`` is ``ADDRESSING_ID``.

    A consumer registers the resource under its ``$id`` in the schema registry of its validator, so
    that a schema referencing the definition ``target`` resolves without a network access.

    Examples
    --------
    >>> addressing_schema()["$id"].endswith("addressing.v1.schema.yml")
    True
    """
    return copy.deepcopy(schema(ADDRESSING_FILE))


@dataclass(frozen=True)
class RecordFile:
    """A record of the repository read as a file: its path, the contract that it names, its data."""

    path: str
    """The path of the file, relative to the root, written with ``/``."""
    contract: str | None
    """The value of the binding key of the record, None when the record names no contract."""
    data: Mapping[str, Any]
    """The frontmatter of a note, or the top-level mapping of a document; empty when it holds none."""
    identifier: str | None = None
    """The identifier of the record when its schema declares the field by ``x-identifier`` and the
    record holds a string there, None otherwise.
    """
    problem: str | None = None
    """Why the record cannot be read, None when it can."""
    root: Path = field(default=Path("."), repr=False, compare=False)

    def position(self, path: Sequence[str | int]) -> tuple[int, int] | None:
        """Return the line and the column, from 1, where the node at a positional path opens.

        A step that leaves the data, such as the name of a missing field, stops at the closest
        existing ancestor. The data as a whole, and a file that cannot be composed, have no
        position.
        """
        return position(self.root, self.path, path)


@dataclass
class Composition:
    """The objects of the read side of one repository, each built at its first use.

    Parameters
    ----------
    root : Path
        The root of the repository, resolved.
    configuration : Configuration
        The sections of ``anagraphe.yml`` that the read side reads.
    provider : StateProvider
        The reader of the selected states of other repositories.
    """

    root: Path
    configuration: Configuration
    provider: StateProvider

    @cached_property
    def identity(self) -> Identity:
        """Return the identity of the repository, derived from the section ``repository``, the
        remote ``origin`` and the folder of the root.

        Raises
        ------
        ConfigurationError
            If the former identifiers list the derived identifier.
        """
        return repository_identity(self.root, self.configuration.repository)

    @cached_property
    def walk(self) -> RecordWalk | None:
        """Return the walk of the records of the section ``targets``, None without the section.

        The record registry named by the section ``records`` is no record of the walk.
        """
        targets = self.configuration.targets
        if targets is None:
            return None
        registry = self.configuration.records
        reserved = frozenset({registry.rel}) if registry is not None else frozenset()
        return RecordWalk(self.root, targets, reserved)

    @property
    def declarations(self) -> Declarations | None:
        """Return the declarations of the contracts of the schema registry of the section
        ``targets``, None when the section declares no schema registry."""
        return self.walk.declarations if self.walk is not None else None

    @property
    def binding(self) -> str:
        """Return the key of a record naming its contract, ``_schema`` by default."""
        targets = self.configuration.targets
        if targets is not None and targets.records is not None:
            return targets.records.binding
        return DEFAULT_BINDING

    @cached_property
    def context(self) -> ResolutionContext:
        """Return the resolution context of the root: its submodules, named through the provider,
        and the repositories of the section ``resolution``.

        Raises
        ------
        ConfigurationError
            If two entries select states of one repository, or an entry names the root itself.
        """
        return build_context(self.root, self.identity, self.configuration.resolution, self.provider)

    @cached_property
    def resolver(self) -> RecordResolver:
        """Return the record resolver of the root, its context built at the first call."""
        return RecordResolver(self.context, self.provider, self.declarations, self.binding)

    @cached_property
    def metadata(self) -> MetadataReader:
        """Return the reader of the metadata of the files, the built-in sources without a file."""
        return self.configuration.metadata or MetadataReader(self.root)

    @cached_property
    def exclusions(self) -> Exemptions:
        """Return the shared exclusions of the files, the hidden paths alone without a file."""
        return self.configuration.exclusions or Exemptions()

    @cached_property
    def pointer_reader(self) -> PointerReader:
        """Return the reader of the pointers of the files, the built-in syntaxes without a
        section ``references``."""
        section = self.configuration.references or ReadReferences(
            exemptions=self.exclusions, metadata=self.metadata
        )
        return PointerReader(self.root, section)

    @cached_property
    def binding_resolver(self) -> BindingResolver:
        """Return the resolver of the bindings of the texts.

        Raises
        ------
        ConfigurationError
            If the configuration declares no section ``bindings``.
        """
        if self.configuration.bindings is None:
            raise ConfigurationError("anagraphe.yml declares no section bindings")
        return BindingResolver(self.root, self.configuration.bindings)


def compose(
    root: Path, configuration: Configuration, provider: StateProvider | None = None
) -> Composition:
    """Return the composition of the read side of the repository at ``root``.

    Without a provider, the composition reads the states of other repositories through
    :func:`git_provider`.
    """
    return Composition(
        root.resolve(), configuration, provider if provider is not None else git_provider()
    )


class RepositoryReader:
    """Read the identity, targets, records and bindings of one repository.

    :func:`open_repository` creates a reader for the repository. Each operation reads local files or
    the selected states of other repositories through the provider; none writes a file.
    """

    def __init__(self, composition: Composition) -> None:
        self._composition = composition

    @property
    def root(self) -> Path:
        """Return the root of the repository, resolved."""
        return self._composition.root

    @property
    def identity(self) -> Identity:
        """Return the identity of the repository: its identifier, its former identifiers, the
        source of the identifier and its problems.

        Raises
        ------
        ConfigurationError
            If the former identifiers list the derived identifier.
        """
        return self._composition.identity

    @property
    def configuration(self) -> Configuration:
        """Return the sections of ``anagraphe.yml`` that the read side reads."""
        return self._composition.configuration

    @property
    def roles(self) -> tuple[str, ...]:
        """Return the roles that the section ``bindings`` declares, none without the section."""
        bindings = self._composition.configuration.bindings
        return tuple(bindings.roles) if bindings is not None else ()

    def resolve(self, target: Target) -> Resolution:
        """Return the state, and the registered record, of a target.

        A target of the repository itself, or of one of its former identifiers, resolves to the
        outcome ``local``, which the reader resolves in its own working tree.

        Raises
        ------
        ConfigurationError
            If the resolution context selects two states of one repository, or names the root.
        """
        return self._composition.resolver.resolve(target)

    def read(
        self, resolution: Resolution, contracts: tuple[tuple[str, ...], ...] = ()
    ) -> RecordRead:
        """Return the verified bytes of the record of a resolved target.

        Parameters
        ----------
        resolution : anagraphe_read.Resolution
            The resolution of the target, whose outcome is ``record``.
        contracts : tuple of tuple of str
            The entries of each ``x-target-contract`` declared on the citing field; none admits
            every contract.

        Raises
        ------
        ValueError
            If the resolution places no record.
        """
        return self._composition.resolver.read(resolution, contracts)

    def bindings(self, path: str, role: Role) -> Binding:
        """Return the values bound to a text for a role, resolved along the directory chain.

        Parameters
        ----------
        path : str
            The path of the text, relative to the root, written with ``/``.
        role : Role
            The role, with its merge rule.

        Raises
        ------
        ConfigurationError
            If the configuration declares no section ``bindings``, or no key for the role.
        ValueError
            If the path is absolute, or leaves the repository.
        """
        return self._composition.binding_resolver.resolve(path, role)

    def references(self, path: str) -> tuple[Pointer, ...]:
        """Return the pointers written in one file, each resolved to the file that it names.

        The syntaxes and the conventions are those of the section ``references``, the built-in
        ones without it. A candidate naming no file is a pointer only when its syntax reports
        unresolved targets, as ``anagraphe refs check`` decides.

        Parameters
        ----------
        path : str
            The path of the file, relative to the root, written with ``/``.

        Raises
        ------
        ValueError
            If the path is absolute, or leaves the repository.
        """
        return self._composition.pointer_reader.pointers(_inside(path))

    def mentions(self, path: str) -> tuple[Mention, ...]:
        """Return the paths written in one file, each with the paths that it may name.

        A mention is every candidate of the syntaxes of the section ``references``, the built-in
        ones without it, and of the Markdown links and wikilinks, whether or not it names a file
        and whatever the strictness of its syntax, and every bare path where no syntax took its
        span, as ``anagraphe move`` reads them. A mention naming an existing file or folder names
        it alone; otherwise its readings are every path that a move tries for it.

        Parameters
        ----------
        path : str
            The path of the file, relative to the root, written with ``/``.

        Raises
        ------
        ValueError
            If the path is absolute, or leaves the repository.
        """
        return self._composition.pointer_reader.mentions(_inside(path))

    def metadata(self, path: str) -> Mapping[str, Any]:
        """Return the metadata of one file, read from the source that the configuration declares.

        The source is the frontmatter of a note, the top-level mapping or the declared key paths
        of a document, the built-in sources without a declaration. A file that holds no metadata,
        or cannot be read, yields an empty mapping.

        Raises
        ------
        ValueError
            If the path is absolute, or leaves the repository.
        """
        return self._composition.metadata(_inside(path))

    def index_type(self, path: str) -> str:
        """Return the name of the type of the index at a repository-relative path.

        The type is the one that the first matching glob of ``indexes.index_type_locations``
        fixes, else the ``index_type`` that the index declares when it names a loaded type, else
        ``indexes.default_index_type``, else the built-in type ``plain``. A repository without the
        section ``indexes`` loads no type, so each index takes ``plain``. The key ``index_type``
        belongs to the index itself, so no field key rebinds it.

        Raises
        ------
        ValueError
            If the path is absolute, or leaves the repository.
        """
        rel = _inside(path)
        declared = self.metadata(rel).get("index_type")
        return self._indexes.placement.resolve(
            rel, str(declared) if declared is not None else None
        ).name

    def field_key(self, name: str) -> str | None:
        """Return the key of the members that holds a field of the index protocol.

        The key is the one that ``indexes.field_keys`` binds, else the name of the field, and
        ``aliases`` for the field ``title``. A field that the configuration removes has no key.

        Raises
        ------
        ValueError
            If the name is no field of the index protocol.
        """
        try:
            item = IndexField(name)
        except ValueError as error:
            fields = ", ".join(item.value for item in IndexField)
            raise ValueError(
                f"no field of the index protocol: {name}; the fields are {fields}"
            ) from error
        return self._indexes.field_keys.key(item)

    @property
    def metadata_schema(self) -> Path | None:
        """Return the file of the JSON Schema of the metadata of the files, which
        ``indexes.metadata_schema`` names, None without the key."""
        return self._indexes.metadata_schema

    @property
    def _indexes(self) -> IndexReading:
        """Return the part of the section ``indexes`` that the read side parses, the defaults
        without the section."""
        return self._composition.configuration.indexes or IndexReading()

    def exempt(self, path: str) -> bool:
        """Return whether the shared exclusions leave a repository-relative file out.

        The shared exclusions are the hidden paths, the top-level ``exclude`` of the
        configuration, and the paths that Git ignores when the configuration says so.

        Raises
        ------
        ValueError
            If the path is absolute, or leaves the repository.
        """
        return self._composition.exclusions.contains(PurePosixPath(_inside(path)))

    @property
    def binding(self) -> str:
        """Return the key of a record naming its contract, ``_schema`` by default."""
        return self._composition.binding

    @property
    def schema_registry(self) -> Path | None:
        """Return the schema registry through which a record reaches the schema of its contract,
        None when the section ``targets`` declares none."""
        targets = self._composition.configuration.targets
        if targets is None or targets.records is None:
            return None
        return targets.records.registry

    def records(self) -> tuple[RecordFile, ...]:
        """Return every record of the repository, in the sorted order of the walk.

        The walk excludes the files that the configuration exempts, the record registry, and the
        files of nested repositories.

        Raises
        ------
        ConfigurationError
            If the configuration declares no section ``targets``.
        """
        walk = self._composition.walk
        if walk is None:
            raise ConfigurationError("anagraphe.yml declares no section targets")
        return tuple(
            RecordFile(
                record.rel,
                record.contract if isinstance(record.contract, str) else None,
                record.data,
                (
                    record.identifier
                    if record.declared and isinstance(record.identifier, str) and record.identifier
                    else None
                ),
                record.problem,
                self.root,
            )
            for record in walk.records()
        )


def _inside(rel: str) -> str:
    """Return a repository-relative path in its normal form, or raise ``ValueError`` for an
    absolute path or one that leaves the repository."""
    path = posixpath.normpath(rel)
    if PurePosixPath(rel).is_absolute() or path == "." or path.split("/")[0] == "..":
        raise ValueError(f"the path must name a file inside the repository: {rel}")
    return path


def open_repository(
    root: Path, *, config: Path | None = None, provider: StateProvider | None = None
) -> RepositoryReader:
    """Return a reader for the repository at ``root``.

    The configuration is the file ``config``, read from the current folder, else the file
    ``anagraphe.yml`` that Hodegos locates at one place of the root: the root itself, its subfolder
    ``.config/``, or its subfolder ``config/``. A root holding no file
    at these places opens with the empty configuration, so that its submodules still resolve. The
    provider reads the selected states of other repositories, :func:`git_provider` by default.

    Raises
    ------
    ConfigurationError
        If the configuration is invalid, if ``config`` names no file, or if two places of the root
        hold a file.
    """
    resolved, path = discover_configuration(root, config)
    configuration = Configuration() if path is None else load_configuration(resolved, path)
    return RepositoryReader(compose(resolved, configuration, provider))
