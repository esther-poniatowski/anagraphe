"""
The resolution context of a root: the selected state of each repository that its targets may name.

The context belongs to the root checked by the command, so one commit of a repository resolves
alike in every clone of it. It holds two kinds of entry:

- a derived entry for each submodule of the root. The gitlink in the index selects the commit. The
  address of the submodule in ``.gitmodules`` is its remote, a relative address being resolved
  against the remote of the root. The identity of the state names the repository: the override
  ``repository.id`` of the configuration at that commit, read through the provider at the accepted
  places, else at the default place ``resolution.config``, else the name of its remote. A gitlink whose state cannot be read, or yields no identity, names no repository,
  and the context keeps it as unnamed, with its remote, so that a fetch can supply its state;
- a declared entry for each repository of the section ``resolution`` with a commit: its full
  commit, its remote address, the place of its configuration when the entry names one, and, when
  the machine file names one, its local clone.

Each entry also carries the default place ``resolution.config``, read in its state only when no
accepted place of the state holds a configuration and the entry names no place of its own.

A repository of the section ``resolution`` declared without a commit is an address: the context
names the repository and its remote, and selects no state of it, so nothing of the repository is
read, and a local clone named by the machine file is left unused.

A derived and a declared entry of one identifier, or two derived entries of one identifier, stop
the command, since the context would select two states of one repository; a derived entry and an
address of one identifier stop it too, since the address declares that no state is read.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

import yaml
from hodegos import DiscoveryError, ErrorCode, discover

from anagraphe_read._core.configuration import TOOL, ConfigurationError
from anagraphe_read._core.git_state import default_remote_url, gitlinks, submodule_urls
from anagraphe_read._resolution.configuration import ResolutionConfig, remote_problem
from anagraphe_read._resolution.provider import (
    Blob,
    Escaping,
    Missing,
    Mode,
    Reading,
    State,
    StateProvider,
    Unavailable,
)
from anagraphe_read._targets.identity import Identity, state_identity


@dataclass(frozen=True)
class Entry:
    """The selected state of one repository, and where the context found it."""

    repository: str
    state: State
    #: The origin of the entry: ``submodule <path>`` or ``resolution.repositories``.
    origin: str
    #: The path of the configuration of Anagraphe in the state, named by the key ``config`` of a
    #: declared entry and read alone; None to search the accepted places of the state.
    config: str | None = None
    #: The default place ``resolution.config`` of the root, read when no accepted place of the
    #: state holds a configuration; None when the root names none.
    fallback: str | None = None


@dataclass(frozen=True)
class Unnamed:
    """A submodule whose state at its commit names no repository, and why."""

    path: str
    commit: str
    detail: str
    #: The remote of the submodule, None when ``.gitmodules`` names no usable address.
    remote: str | None = None


@dataclass(frozen=True)
class Address:
    """A repository that the context names by its address alone, without selecting a state."""

    repository: str
    remote: str
    #: The origin of the address: ``resolution.repositories``.
    origin: str = "resolution.repositories"


@dataclass(frozen=True)
class ResolutionContext:
    """The repositories that the targets of one root may name: each with its selected state, or
    by its address alone."""

    #: The identifier of the root, None when it has no identity.
    repository: str | None = None
    #: The former identifiers of the root.
    retired: tuple[str, ...] = ()
    entries: Mapping[str, Entry] = field(default_factory=dict)
    #: The submodules naming no repository, which leave the context incomplete.
    unnamed: tuple[Unnamed, ...] = ()
    #: The repositories named by their address alone, whose state the context does not select.
    addresses: Mapping[str, Address] = field(default_factory=dict)

    def states(self) -> list[tuple[str, State]]:
        """Return every state of the context, each with the label that a report names it by: the
        entries by their identifier, then the unnamed submodules by their path."""
        labelled = [
            (f"{identifier} ({entry.origin})", entry.state)
            for identifier, entry in sorted(self.entries.items())
        ]
        labelled.extend(
            (f"submodule {item.path}", State(item.commit, item.remote, None))
            for item in self.unnamed
        )
        return labelled


def build_context(
    root: Path,
    identity: Identity | None,
    config: ResolutionConfig | None,
    provider: StateProvider,
) -> ResolutionContext:
    """Return the context of the root, its submodules named through the provider.

    The identity of the root, None for a root without identity, supplies its identifier and its
    former identifiers.

    Raises
    ------
    ConfigurationError
        If two entries select states of one repository, a submodule selects a state of a
        repository named by its address alone, or an entry or an address names the root itself.
    """
    config = config if config is not None else ResolutionConfig()
    entries: dict[str, Entry] = {}
    unnamed: list[Unnamed] = []
    own = identity.id if identity is not None else None
    addresses = {
        identifier: Address(identifier, declared.remote)
        for identifier, declared in sorted(config.repositories.items())
        if declared.commit is None
    }

    def add(entry: Entry) -> None:
        if entry.repository == own:
            raise ConfigurationError(
                f"{entry.origin} names {own}, the repository of the root itself"
            )
        if entry.repository in entries:
            raise ConfigurationError(
                f"{entries[entry.repository].origin} and {entry.origin} both select a state of "
                f"{entry.repository}; keep one"
            )
        if entry.repository in addresses:
            raise ConfigurationError(
                f"{entry.origin} selects a state of {entry.repository}, which "
                f"{addresses[entry.repository].origin} names by its address alone; keep one"
            )
        entries[entry.repository] = entry

    if own is not None and own in addresses:
        raise ConfigurationError(
            f"{addresses[own].origin} names {own}, the repository of the root itself"
        )

    links = gitlinks(root) or ()
    urls = submodule_urls(root) if links else {}
    base = default_remote_url(root) if links else None
    for link in links:
        remote = submodule_remote(urls.get(link.path), base)
        state = State(link.commit, remote, root / link.path)
        named = _state_identifier(provider, state, config.config)
        if isinstance(named, str):
            add(Entry(named, state, f"submodule {link.path}", fallback=config.config))
        else:
            unnamed.append(Unnamed(link.path, link.commit, named.detail, remote))
    for identifier, declared in sorted(config.repositories.items()):
        if declared.commit is None:
            continue
        add(
            Entry(
                identifier,
                State(declared.commit, declared.remote, config.clones.get(identifier)),
                "resolution.repositories",
                declared.config,
                config.config,
            )
        )
    return ResolutionContext(
        own,
        identity.retired if identity is not None else (),
        entries,
        tuple(unnamed),
        addresses,
    )


def submodule_remote(url: str | None, base: str | None) -> str | None:
    """Return the remote of a submodule: its address, a relative one resolved against the remote of
    the root, as Git resolves it; None when no usable address results.

    Each ``../`` removes the last component of the remote of the root, and ``./`` removes none.

    Examples
    --------
    >>> submodule_remote("../notes.git", "git@github.com:lab/vault.git")
    'git@github.com:lab/notes.git'
    >>> submodule_remote("../notes.git", "https://github.com/lab/vault.git")
    'https://github.com/lab/notes.git'
    >>> submodule_remote("./notes.git", "https://github.com/lab/vault")
    'https://github.com/lab/vault/notes.git'
    >>> submodule_remote("https://h.org/a.git", None)
    'https://h.org/a.git'
    >>> submodule_remote("../../../x.git", "https://github.com/lab/vault.git") is None
    True
    """
    if url is None:
        return None
    if url.startswith(("./", "../")):
        if base is None:
            return None
        resolved = base.rstrip("/")
        separator = "/"
        while url.startswith(("./", "../")):
            if url.startswith("./"):
                url = url[2:]
                continue
            url = url[3:]
            scheme = resolved.find("://")
            floor = scheme + 3 if scheme >= 0 else 0
            # In the scp form host:path, the colon also separates a component.
            cut = max(resolved.rfind("/"), -1 if scheme >= 0 else resolved.rfind(":"))
            if cut < floor:
                return None
            separator = resolved[cut]
            resolved = resolved[:cut]
        url = f"{resolved}{separator}{url}"
    return url if remote_problem(url) is None else None


@dataclass(frozen=True)
class Unreadable:
    """Why the configuration of a state cannot be read: the reading of an unavailable state, or a
    defect of the file."""

    detail: str
    reading: Unavailable | None = None


#: The folder at which the files of a state are presented to Hodegos. Hodegos reaches every path
#: through the port of :class:`StateFiles`, so this folder names no folder of the machine.
STATE_ROOT = Path(os.path.normpath(Path(os.sep, "anagraphe-state").absolute()))


@dataclass
class StateFiles:
    """The port ``FileSystem`` of Hodegos over the blobs of one state, read through a provider.

    A path names a regular file when the provider reads a blob of mode ``file`` at it. The bytes
    of each such file are kept in :attr:`blobs`, so that the configuration is parsed from the bytes
    that the discovery saw. A reading that the port cannot answer by a file or by no entry, an
    unavailable state, a path leaving the state, or a link, a folder or a submodule at a place, is
    recorded in :attr:`problem` and answered as no file; the first such reading is kept.
    """

    provider: StateProvider
    state: State
    #: The bytes of each file of the state that the discovery found, keyed by its path in the state.
    blobs: dict[str, bytes] = field(default_factory=dict)
    #: Why the configuration of the state cannot be read, None while every reading is answered.
    problem: Unreadable | None = None

    def is_file(self, path: Path) -> bool:
        """Return whether the state holds a regular file at ``path``, below :data:`STATE_ROOT`."""
        name = _state_path(path)
        if name is None:
            return False
        reading = self.provider.read(self.state, name)
        if isinstance(reading, Missing):
            return False
        if isinstance(reading, Blob) and reading.mode is Mode.FILE:
            self.blobs[name] = reading.data
            return True
        if self.problem is None:
            self.problem = _unreadable(name, reading)
        return False

    def read_text(self, path: Path) -> str:
        """Return the content of the file of the state at ``path``, decoded as UTF-8.

        Raises
        ------
        OSError
            If the state holds no regular file at ``path``.
        UnicodeDecodeError
            If the content is not UTF-8.
        """
        name = _state_path(path)
        if name is not None and self.is_file(path):
            return self.blobs[name].decode("utf-8")
        raise FileNotFoundError(f"the state holds no file at {path}")


def _state_path(path: Path) -> str | None:
    """Return the path of the state that a path below :data:`STATE_ROOT` names, None for a path
    outside it."""
    try:
        return path.relative_to(STATE_ROOT).as_posix()
    except ValueError:
        return None


def _unreadable(name: str, reading: Reading) -> Unreadable:
    """Return why a reading other than a file or no entry leaves the configuration unreadable."""
    if isinstance(reading, Unavailable):
        return Unreadable(reading.detail, reading)
    if isinstance(reading, Escaping):
        return Unreadable(f"{name} leaves the state")
    mode = reading.mode.value if isinstance(reading, Blob) else "entry"
    return Unreadable(f"{name} is a {mode}, not a file")


def read_configuration(
    provider: StateProvider,
    state: State,
    place: str | None = None,
    fallback: str | None = None,
) -> tuple[str, Mapping[str, Any]] | Unreadable | None:
    """Return the place and the content of the configuration of Anagraphe at a state, None when
    no place of the state holds one.

    Hodegos locates the file at the root of the state as it locates it in a working tree: at
    ``place``, a path relative to the root of the state in its normal form, when the entry of the
    state names one, as the option ``--config`` names a file; else at ``anagraphe.yml``, in
    ``.config/`` or in ``config/``, as the specification of Hodegos states; else, when none of
    these places holds a file, at ``fallback``, the default place of the root, in the same form.
    Hodegos reads the state through its port ``FileSystem``, which :class:`StateFiles` implements
    over the provider, so no file of the state is copied to disk. Two configuration files, an
    unavailable state, a link, a folder or a submodule at a place, a ``place`` naming no file, and
    a file that is not a YAML mapping in UTF-8 make the configuration unreadable. A ``fallback``
    naming no file leaves the state without configuration.
    """
    found = _read_at(provider, state, place)
    if found is None and place is None and fallback is not None:
        found = _read_at(provider, state, fallback)
        if isinstance(found, _Absent):
            return None
    return found if not isinstance(found, _Absent) else _absent(found)


@dataclass(frozen=True)
class _Absent:
    """A named place of a state holding no file."""

    place: str


def _absent(found: _Absent) -> Unreadable:
    """Return why a place named by the key ``config`` of an entry leaves the state unreadable."""
    return Unreadable(
        f"the key config names {found.place}, and the state holds no configuration there"
    )


def _read_at(
    provider: StateProvider, state: State, place: str | None
) -> tuple[str, Mapping[str, Any]] | Unreadable | _Absent | None:
    """Read the configuration of a state at a named place, or at the accepted places when
    ``place`` is None; a named place holding no file is :class:`_Absent`."""
    files = StateFiles(provider, state)
    named = STATE_ROOT / place if place is not None else None
    try:
        found = discover(
            TOOL, root=STATE_ROOT, config=named, cwd=STATE_ROOT, environ={}, files=files
        )
    except DiscoveryError as error:
        if files.problem is not None:
            return files.problem
        if error.code is ErrorCode.MISSING_CONFIG and place is not None:
            return _Absent(place)
        # Hodegos names the paths below the presented folder; the state names its own paths.
        return Unreadable(str(error).replace(f"{STATE_ROOT}{os.sep}", ""))
    if files.problem is not None:
        return files.problem
    if found.configuration is None:
        return None
    name = found.configuration.path.relative_to(STATE_ROOT).as_posix()
    data = files.blobs[name]
    try:
        parsed = yaml.safe_load(data.decode("utf-8"))
    except (ValueError, yaml.YAMLError):
        # ValueError covers bytes that are not UTF-8, and a timestamp naming an impossible date.
        parsed = None
    if not isinstance(parsed, dict):
        return Unreadable(f"{name} cannot be parsed as a mapping")
    return name, parsed


@dataclass(frozen=True)
class _Unnamed:
    """Why the state of a submodule names no repository."""

    detail: str


def _state_identifier(
    provider: StateProvider, state: State, fallback: str | None = None
) -> str | _Unnamed:
    """Return the identifier of the identity of a state, or why the state names no repository;
    ``fallback`` is the default place of the configuration of the root."""
    configuration = read_configuration(provider, state, fallback=fallback)
    if isinstance(configuration, Unreadable):
        return _Unnamed(configuration.detail)
    name, data = configuration if configuration is not None else ("", None)
    try:
        identity = state_identity(state.remote, data)
    except ConfigurationError as error:
        return _Unnamed(f"{name} of the state: {error}")
    if identity.id is None:
        return _Unnamed(
            "the configuration of the state declares no repository.id, and its remote names no "
            "repository identifier"
        )
    return identity.id
