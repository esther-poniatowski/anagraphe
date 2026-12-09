"""
Reading of the files that an index lists: their entry fields, their title and their slots.

A file carries its fields where its declared metadata source writes them: by default, a Markdown
note in its frontmatter, and a YAML record at its top level overridden by its block ``metadata``.
Every member is read into one record, :class:`Note`, so the ordering, the rendering and the checks
treat them alike. A file without a metadata source, such as a PDF, is read from its path alone. A note
holds only its intrinsic properties (ADR 0002): the order, the nesting and the grouping of the
members are read from the index of their collection. A :class:`NoteReader` reads each file once
and caches the record, since a child index is read both as a member and as an index.

Each field of the index protocol is read under the key that ``indexes.field_keys`` binds to it
(ADR 0013), so a :class:`Note` names the fields, not the keys of one repository.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from anagraphe_read._core.metadata import MetadataReader, SourceKind, split_frontmatter
from anagraphe_read._indexes.fields import FieldKeys, IndexField

from anagraphe_read._core.links import value_link
from anagraphe.indexes.slots import (
    ContextRelation,
    ExternalSpec,
    FileSpec,
    GroupSpec,
    parse_context_relations,
    parse_external,
    parse_files,
    parse_groups,
)

#: An H1 heading.
HEADING = re.compile(r"^# (.+?)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Note:
    """The fields of one file that an index entry displays or that a check reads."""

    #: Vault-relative path, in POSIX form.
    rel: str
    role: str | None = None
    status: str | None = None
    #: The field ``title``, by default the first alias.
    title: str | None = None
    #: H1 heading of a Markdown note, None for a YAML specification.
    heading: str | None = None
    #: Vault-relative path named by the field ``index``.
    index: str | None = None
    #: The field ``description``, displayed after the title.
    description: str | None = None
    #: The field ``details``, each clause displayed on a line below the entry.
    details: tuple[str, ...] = ()
    blocked_by: tuple[str, ...] = ()
    #: The value of the field ``superseded_by``, None when the file declares none.
    superseded_by: Any = None
    #: The type declared by an index in ``index_type``.
    index_type: str | None = None
    #: The field ``date`` in ISO form, read by a group sorted by the key of that field.
    date: str | None = None
    #: The groups declared by an index, rendered in its region ``<!-- index groups -->``.
    groups: tuple[GroupSpec, ...] = ()
    #: The relations declared by an index between two of its members.
    context_relations: tuple[ContextRelation, ...] = ()
    #: The files that an index lists without reading them, each with its declared entry.
    files: tuple[FileSpec, ...] = ()
    #: The files outside its folder on which an index depends.
    external: tuple[ExternalSpec, ...] = ()
    #: The problems of the keys ``groups``, ``context_relations``, ``files`` and ``external``.
    slot_problems: tuple[str, ...] = ()
    #: The whole frontmatter, read by a group filtering its members or displaying a key.
    data: Mapping[str, Any] = field(default_factory=dict, compare=False)
    #: Whether a metadata source is declared for the file, so that it can declare its entry fields.
    reads_metadata: bool = True
    #: Why the metadata of the file cannot be parsed, None when it can; its fields are then empty.
    metadata_problem: str | None = None


def iso_date(value: Any) -> str | None:
    """Return a date value in ISO form, as YAML parses it or as written, and None when absent.

    Examples
    --------
    >>> import datetime
    >>> iso_date(datetime.date(2001, 2, 3)), iso_date("2001-02"), iso_date(None)
    ('2001-02-03', '2001-02', None)
    """
    if value is None or value == "":
        return None
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


def as_tuple(value: Any) -> tuple[str, ...]:
    """Return a list value as a tuple of strings, and an absent value as an empty tuple."""
    if value is None:
        return ()
    if isinstance(value, list):
        return tuple(str(item) for item in value if item is not None)
    return (str(value),)


class NoteReader:
    """Read repository files into :class:`Note` records, each file once, through their sources."""

    def __init__(
        self, root: Path, metadata: MetadataReader | None = None, keys: FieldKeys | None = None
    ) -> None:
        self.root = root
        self.metadata = metadata or MetadataReader(root)
        self.keys = keys or FieldKeys()
        self._cache: dict[str, Note | None] = {}

    def read(self, rel: str) -> Note | None:
        """Return a repository-relative record, or none when the file does not exist."""
        if rel not in self._cache:
            path = self.root / rel
            self._cache[rel] = self._load(rel, path) if path.is_file() else None
        return self._cache[rel]

    def _load(self, rel: str, path: Path) -> Note:
        source = self.metadata.source_of(rel)
        if source.kind is SourceKind.NONE:
            # A file holding no metadata, such as a PDF, is never read.
            return self._record(rel, {}, None, reads_metadata=False)
        text = path.read_text(encoding="utf-8", errors="replace")
        heading = None
        if source.kind is SourceKind.FRONTMATTER:
            found = HEADING.search(split_frontmatter(text)[1])
            heading = found.group(1) if found else None
        data, problem = source.parse(text)
        return self._record(rel, data, heading, problem=problem)

    def _record(
        self,
        rel: str,
        data: dict[str, Any],
        heading: str | None,
        reads_metadata: bool = True,
        problem: str | None = None,
    ) -> Note:
        keys = self.keys
        groups, group_problems = parse_groups(data.get("groups"))
        relations, relation_problems = parse_context_relations(data.get("context_relations"))
        files, file_problems = parse_files(data.get("files"), keys.key(IndexField.DESCRIPTION))
        external, external_problems = parse_external(data.get("external"))
        role, status = keys.value(IndexField.ROLE, data), keys.value(IndexField.STATUS, data)
        description = keys.value(IndexField.DESCRIPTION, data)
        return Note(
            rel=rel,
            role=str(role) if role is not None else None,
            status=str(status) if status is not None else None,
            title=keys.title(data),
            heading=heading,
            index=value_link(keys.value(IndexField.INDEX, data)),
            description=description if isinstance(description, str) else None,
            details=as_tuple(keys.value(IndexField.DETAILS, data)),
            blocked_by=as_tuple(keys.value(IndexField.BLOCKED_BY, data)),
            superseded_by=keys.value(IndexField.SUPERSEDED_BY, data),
            index_type=(str(data["index_type"]) if data.get("index_type") is not None else None),
            date=iso_date(keys.value(IndexField.DATE, data)),
            groups=groups,
            context_relations=relations,
            files=files,
            external=external,
            slot_problems=tuple(
                group_problems + relation_problems + file_problems + external_problems
            ),
            data=data,
            reads_metadata=reads_metadata,
            metadata_problem=problem,
        )
