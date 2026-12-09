"""
The fields of the index protocol, and the keys under which the members of a repository hold them.

The index generator reads a fixed set of fields from the files that an index lists, as ADR 0013
decides. Each field takes its own name as default key, except the title, which takes the key
``aliases``. A repository rebinds a key, or removes an optional field, under ``indexes.field_keys``,
a mapping from a field to a field path of the members or to null. :class:`FieldKeys` holds the
resolved keys, and every reader of a field reads it through them, so that no name of one consumer
lives in the code.

Examples
--------
>>> keys = FieldKeys.parse({"description": "purpose", "date": None}, "indexes.field_keys")
>>> keys.key(IndexField.DESCRIPTION), keys.key(IndexField.DATE), keys.key(IndexField.STATUS)
('purpose', None, 'status')
>>> keys.field_of("purpose")
<IndexField.DESCRIPTION: 'description'>
>>> keys.title({"aliases": ["Lemma", "Bound"]})
'Lemma'
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Mapping

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._targets.field_paths import (
    FieldPath,
    FieldPathError,
    parse_field_path,
    to_pointer,
)


class IndexField(StrEnum):
    """A field of the index protocol, whose role in an index holds in every domain."""

    #: The link of a member to the index that lists it.
    INDEX = "index"
    #: The text of the link of a member, and the sort key ``title``.
    TITLE = "title"
    #: The identifier of a file when the check of the targets resolves none.
    ID = "id"
    #: The class of a file, read by ``unlisted_roles``.
    ROLE = "role"
    #: The status displayed in parentheses, bounded by ``archived_statuses``.
    STATUS = "status"
    #: The link of an archived member to its successor.
    SUPERSEDED_BY = "superseded_by"
    #: The date sort key; a date opening the file name stands in for it.
    DATE = "date"
    #: The clause displayed after the title.
    DESCRIPTION = "description"
    #: The clauses displayed one per line below the entry.
    DETAILS = "details"
    #: The tasks blocking the status of a file, displayed in parentheses.
    BLOCKED_BY = "blocked_by"


#: The default key of each field: its own name, and ``aliases`` for the title.
DEFAULT_KEYS: Mapping[IndexField, str] = {
    **{item: item.value for item in IndexField},
    IndexField.TITLE: "aliases",
}
#: The fields that a repository may rebind but not remove.
REQUIRED_FIELDS = frozenset({IndexField.INDEX, IndexField.TITLE})
#: The member keys that ADR 0002 retires, which no field may read.
RETIRED_MEMBER_KEYS = frozenset({"group", "cites"})


@dataclass(frozen=True)
class FieldKeys:
    """The key of each field of the index protocol in one repository, None for a removed field."""

    keys: Mapping[IndexField, str | None] = field(default_factory=lambda: dict(DEFAULT_KEYS))

    @classmethod
    def parse(cls, value: Any, field_name: str) -> FieldKeys:
        """Return the keys that ``indexes.field_keys`` binds, over the default keys.

        Raises
        ------
        ConfigurationError
            If the value names an unknown field, removes a required field, binds a value that is
            not a field path, binds a key retired by ADR 0002, leaves two fields on one key, or
            keeps ``superseded_by`` while it removes ``status``, which bounds it.

        Examples
        --------
        >>> FieldKeys.parse(None, "field_keys") == FieldKeys()
        True
        >>> for raw in ({"tags": "t"}, {"index": None}, {"date": "status"}, {"details": "cites"},
        ...             {"status": None}):
        ...     try:
        ...         FieldKeys.parse(raw, "field_keys")
        ...     except ConfigurationError as error:
        ...         print(str(error).split(";")[0])
        field_keys names an unknown field: tags
        field_keys.index removes a required field
        field_keys binds the fields status and date to one key: status
        field_keys.details binds the key cites, which ADR 0002 retires
        field_keys.superseded_by reads the field status, which field_keys removes
        """
        if value is None:
            return cls()
        if not isinstance(value, Mapping):
            raise ConfigurationError(f"{field_name} must map a field to a key, or to null")
        known = {item.value: item for item in IndexField}
        unknown = sorted(str(name) for name in value if name not in known)
        if unknown:
            raise ConfigurationError(
                f"{field_name} names an unknown field: {', '.join(unknown)}; "
                f"the fields are {', '.join(known)}"
            )
        keys: dict[IndexField, str | None] = dict(DEFAULT_KEYS)
        for name, key in value.items():
            item = known[name]
            where = f"{field_name}.{name}"
            if key is None:
                if item in REQUIRED_FIELDS:
                    raise ConfigurationError(f"{where} removes a required field; bind it to a key")
            elif not isinstance(key, str) or not _is_path(key):
                raise ConfigurationError(f"{where} must be a field path of the members, or null")
            elif key in RETIRED_MEMBER_KEYS:
                raise ConfigurationError(f"{where} binds the key {key}, which ADR 0002 retires")
            keys[item] = key
        readers: dict[str, list[IndexField]] = {}
        for item, key in keys.items():
            if key is not None:
                readers.setdefault(key, []).append(item)
        for key, fields in readers.items():
            if len(fields) > 1:
                raise ConfigurationError(
                    f"{field_name} binds the fields {' and '.join(fields)} to one key: {key}; "
                    "rebind or remove all but one"
                )
        if keys[IndexField.SUPERSEDED_BY] is not None and keys[IndexField.STATUS] is None:
            raise ConfigurationError(
                f"{field_name}.superseded_by reads the field status, which {field_name} removes; "
                "remove superseded_by too"
            )
        return cls(keys)

    def key(self, item: IndexField) -> str | None:
        """Return the key of a field, None when the repository removes it."""
        return self.keys[item]

    def holds(self, item: IndexField) -> bool:
        """Whether the repository reads a field, which it removes otherwise."""
        return self.keys[item] is not None

    def path(self, item: IndexField) -> FieldPath | None:
        """Return the segments of the key of a field, None for a removed field.

        Examples
        --------
        >>> FieldKeys.parse({"status": "state.value"}, "field_keys").path(IndexField.STATUS)
        ('state', 'value')
        """
        key = self.keys[item]
        return parse_field_path(key) if key is not None else None

    def pointer(self, item: IndexField) -> str:
        """Return the JSON Pointer of the key of a field, the root for a removed field.

        Examples
        --------
        >>> FieldKeys.parse({"status": "state.value"}, "field_keys").pointer(IndexField.STATUS)
        '/state/value'
        """
        path = self.path(item)
        return to_pointer(path) if path is not None else ""

    def field_of(self, key: str) -> IndexField | None:
        """Return the field that a key of the members holds, None for a key bound to no field."""
        return next((item for item, bound in self.keys.items() if bound == key), None)

    def value(self, item: IndexField, data: Mapping[str, Any]) -> Any:
        """Return the value of a field in the metadata of a file, None when absent or removed.

        Examples
        --------
        >>> keys = FieldKeys.parse({"status": "state.value"}, "field_keys")
        >>> keys.value(IndexField.STATUS, {"state": {"value": "new"}})
        'new'
        >>> keys.value(IndexField.STATUS, {"state": "new"}) is None
        True
        """
        path = self.path(item)
        if path is None:
            return None
        node: Any = data
        for segment in path:
            if isinstance(segment, str) and isinstance(node, Mapping):
                node = node.get(segment)
            elif isinstance(segment, int) and isinstance(node, list) and segment < len(node):
                node = node[segment]
            else:
                return None
        return node

    def title(self, data: Mapping[str, Any]) -> str | None:
        """Return the title of a file: the first item of its title key, or its value when scalar.

        Examples
        --------
        >>> FieldKeys().title({"aliases": "Lemma"}), FieldKeys().title({"aliases": []})
        ('Lemma', None)
        """
        value = self.value(IndexField.TITLE, data)
        first = value[0] if isinstance(value, list) and value else value
        scalar = isinstance(first, (str, int, float)) and not isinstance(first, bool)
        return str(first) if scalar and first != "" else None


def _is_path(text: str) -> bool:
    """Whether a text is a field path, as ADR 0008 writes one."""
    try:
        parse_field_path(text)
    except FieldPathError:
        return False
    return True
