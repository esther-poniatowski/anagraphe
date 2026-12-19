"""
Rendering of the entries of one block, as Markdown list items.

Each entry opens with the title of the member, linked by its path relative to the index. The
keys named by the block follow, each rendered as the field that ``indexes.field_keys`` binds to it
(ADR 0013): the description after a colon, then the status, the blockers and any other displayed
key inside parentheses, in the order of the block, then one nested item per clause of the details.
A key bound to no field keeps the generic rendering. A field path displays the values held below a
key, such as ``authors[*].name``. A displayed value written as one link names its
file from the repository root, as every frontmatter link does, so the region writes its path
relative to the index, as it writes the link of each entry. The rendering is a pure function of the
members and of the block, so a second run writes the same text.
"""

from __future__ import annotations

import posixpath
import urllib.parse
from pathlib import PurePosixPath
from typing import Any, Sequence

from anagraphe_read._core.links import SCHEME, VALUE_LINK
from anagraphe_read._indexes.fields import FieldKeys, IndexField
from anagraphe_read._targets.field_paths import (
    Wildcard,
    is_field_path_pattern,
    match_nodes,
    parse_field_path_pattern,
)

from anagraphe.indexes.notes import Note


def title_of(note: Note) -> str:
    """Return the title of a file: its first alias, else its file name without suffix.

    Examples
    --------
    >>> title_of(Note("notes/lemma.md"))
    'lemma'
    """
    if note.title:
        return note.title
    path = PurePosixPath(note.rel)
    return path.parent.name if path.name == "_index.md" and path.parent.name else path.stem


def link_to(note: Note, index_dir: str) -> str:
    """Return the path of a file relative to the folder of an index, encoded for a link.

    A link destination admits ``!`` as written, so a file named ``!index.md`` keeps its name, as
    the rewriting of the pointers spells it.

    Examples
    --------
    >>> link_to(Note("persons/Jane Doe.md"), "persons")
    'Jane%20Doe.md'
    >>> link_to(Note("m/sub/!index.md"), "m")
    'sub/!index.md'
    """
    return urllib.parse.quote(posixpath.relpath(note.rel, index_dir or "."), safe="/#^!")


def render_entry(
    note: Note, index_dir: str, show: Sequence[str], keys: FieldKeys | None = None
) -> list[str]:
    """Return the lines of one entry, the nested clauses of its details included.

    ``show`` names keys of the members, or field paths into them; ``keys`` binds the keys to the
    fields, by default under the default keys.

    Examples
    --------
    >>> note = Note("notes/lemma.md", status="new", title="Lemma", description="derives the bound",
    ...             details=("the value is finite",), blocked_by=("first-draft",))
    >>> render_entry(note, "notes", ("description", "status", "blocked_by", "details"))
    ['- [Lemma](lemma.md): derives the bound (new, blocked by first-draft)', '  - the value is finite']
    >>> vault = FieldKeys.parse({"description": "purpose"}, "field_keys")
    >>> render_entry(note, "notes", ("purpose",), vault)
    ['- [Lemma](lemma.md): derives the bound']
    >>> render_entry(Note("s.md", title="Item", status="open",
    ...                   data={"authors": ["Ann Lee", "Bo Wu"], "done": False}),
    ...              "", ("authors", "done", "status"))
    ['- [Item](s.md) (Ann Lee, Bo Wu, not done, open)']
    >>> render_entry(Note("m/archive/old.md", title="Old",
    ...                   data={"superseded_by": "[New](m/new.md#^claim)"}),
    ...              "m/archive", ("superseded_by",))
    ['- [Old](old.md) ([New](../new.md#^claim))']
    """
    keys = keys or FieldKeys()
    fields = {name: keys.field_of(name) for name in show}
    line = f"- [{title_of(note)}]({link_to(note, index_dir)})"
    if IndexField.DESCRIPTION in fields.values() and note.description:
        line += f": {note.description}"
    shown: list[str] = []
    # The parenthesis follows the order of the shown keys; any other key is shown when scalar.
    for name, item in fields.items():
        if item in (IndexField.DESCRIPTION, IndexField.DETAILS):
            continue
        if item is IndexField.STATUS:
            shown.extend([note.status] if note.status else [])
        elif item is IndexField.BLOCKED_BY:
            shown.extend(["blocked by " + ", ".join(note.blocked_by)] if note.blocked_by else [])
        else:
            shown.extend(_display(name, _shown_value(note, name), index_dir))
    if shown:
        line += f" ({', '.join(shown)})"
    lines = [line]
    if IndexField.DETAILS in fields.values():
        lines.extend(f"  - {clause}" for clause in note.details)
    return lines


def render_body(
    notes: Sequence[Note],
    index_dir: str,
    show: Sequence[str],
    depths: Sequence[int] | None = None,
    keys: FieldKeys | None = None,
) -> str:
    """Return the text written between the two markers of a block, one entry per member.

    A member of depth ``d`` is indented by ``d`` levels, beneath the member before it.
    """
    levels = depths if depths is not None else [0] * len(notes)
    lines = [
        "  " * level + line
        for note, level in zip(notes, levels)
        for line in render_entry(note, index_dir, show, keys)
    ]
    return "".join(f"{line}\n" for line in lines)


def _shown_value(note: Note, name: str) -> Any:
    """Return the value that a displayed name selects in the data of a member.

    A key of the member prevails, so a key holding a dot keeps its value. Any other name is a
    field-path pattern: with a wildcard, it selects the list of the values that it names; without
    one, it selects the value of its node. None stands for a name that selects nothing.

    Examples
    --------
    >>> note = Note("s.yml", data={"authors": [{"name": "Ann Lee"}, {"name": "Bo Wu"}],
    ...                            "venue": {"city": "Oslo"}, "a.b": 1})
    >>> _shown_value(note, "authors[*].name"), _shown_value(note, "venue.city")
    (['Ann Lee', 'Bo Wu'], 'Oslo')
    >>> _shown_value(note, "a.b"), _shown_value(note, "editors[*].name"), _shown_value(note, "x.y")
    (1, [], None)
    """
    if name in note.data or not is_field_path_pattern(name):
        return note.data.get(name)
    pattern = parse_field_path_pattern(name)
    values = [value for _path, value in match_nodes(pattern, note.data)]
    if any(isinstance(segment, Wildcard) for segment in pattern):
        return values
    return values[0] if values else None


def _display(name: str, value: Any, index_dir: str = "") -> list[str]:
    """Return the displayed form of one key: a boolean by its name, a list joined by commas.

    A link to a file of the repository is written relative to the folder of the index.

    >>> _display("done", True), _display("done", False), _display("day", None)
    (['done'], ['not done'], [])
    >>> _display("see", ["[A](m/a.md)", "[Site](https://example.org)"], "m/sub")
    ['[A](../a.md), [Site](https://example.org)']
    """
    if isinstance(value, bool):
        return [name if value else f"not {name}"]
    values = value if isinstance(value, list) else [value]
    shown = [
        item.isoformat() if hasattr(item, "isoformat") else _relative_link(str(item), index_dir)
        for item in values
        if item not in (None, "") and not isinstance(item, (list, dict))
    ]
    return [", ".join(shown)] if shown else []


def _relative_link(text: str, index_dir: str) -> str:
    """Return a value written as one link to a repository file, its path relative to the index.

    A frontmatter link names its file from the repository root, whereas a link of the body names it
    from the folder that holds the index. The fragment and the title of the link are kept; a value
    that is not one link, a URL or a fragment alone is returned unchanged.

    >>> _relative_link("[B](m/a%20b.md#^c)", "m/sub"), _relative_link("plain", "m")
    ('[B](../a%20b.md#^c)', 'plain')
    >>> _relative_link("[Top](!index.md)", "m"), _relative_link("[Here](#^c)", "m")
    ('[Top](../!index.md)', '[Here](#^c)')
    """
    match = VALUE_LINK.match(text)
    if match is None or SCHEME.match(match.group(1)):
        return text
    path, hash_, fragment = match.group(1).partition("#")
    if not path:
        return text
    rel = posixpath.relpath(urllib.parse.unquote(path), index_dir or ".")
    target = urllib.parse.quote(rel, safe="/!") + hash_ + fragment
    return text[: match.start(1)] + target + text[match.end(1) :]
