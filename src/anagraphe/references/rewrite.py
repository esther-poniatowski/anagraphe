"""
Rewriting of the pointers to moved files, found by their syntax and by their resolution (ADR 0003).

A Markdown link is a pointer by its syntax. A bare path is a pointer to a moved file when it
resolves to that file, from the folder of its holder or from the root, in the tree before the
move. A value of a field that the schema of its record marks by ``x-path`` names its file under
the styles of its mark first, as the check resolves it, so that it keeps the style of its mark. A
rewritten path keeps its base, its fragment, a leading ``./`` and, in a link, its percent-encoding.
A pointer held by a moved file, and written relative to that file, is recomputed from the new
folder of the file.
"""

from __future__ import annotations

import bisect
import posixpath
import re
import urllib.parse
from dataclasses import dataclass, field
from typing import Callable, Iterator, Mapping

from anagraphe_read._core.links import SCHEME
from anagraphe.core.structured import Edit
from anagraphe_read._references.latex import LatexDocuments
from anagraphe_read._references.model import (
    ABSOLUTE,
    BARE,
    LATEX,
    MARKDOWN,
    RELATIVE,
    ROOT,
    SHORTEST,
    WIKILINK,
    Style,
    StyleKind,
)
from anagraphe_read._references.resolution import FileIndex
from anagraphe_read._references.syntaxes import (
    BUILT_IN,
    ExtractionError,
    Syntaxes,
    references_of,
    shaped,
)

#: A bare path, opening on no character of a path or of a URL, with an optional fragment. Each
#: segment closes on no period, so that a path closing a sentence leaves its period out.
SEGMENT = r"[\w~@+%-](?:[\w.~@+%-]*[\w~@+%-])?"
BARE_PATH = re.compile(
    rf"(?<![\w./~:%@+\\-])(?P<path>(?:\.{{1,2}}/)*{SEGMENT}(?:/{SEGMENT})*/?)"
    r"(?P<fragment>#[\w^%-]+)?"
)
#: The characters of a path written unencoded in a link.
SAFE = "/~@+-._"


@dataclass(frozen=True)
class Relocation:
    """The new path of each moved file and of each moved folder, relative to the root.

    Examples
    --------
    >>> relocation = Relocation({"m/a.md": "n/b.md"}, {"old": "new/old"})
    >>> relocation.new_path("m/a.md"), relocation.new_path("old/x/y.md"), relocation.new_path("z.md")
    ('n/b.md', 'new/old/x/y.md', 'z.md')
    """

    files: Mapping[str, str]
    folders: Mapping[str, str] = field(default_factory=dict)

    def new_path(self, rel: str) -> str:
        """Return the path of a file or a folder after the move."""
        if rel in self.files:
            return self.files[rel]
        for old, new in self.folders.items():
            if rel == old:
                return new
            if rel.startswith(f"{old}/"):
                return new + rel[len(old) :]
        return rel

    def moved(self, rel: str) -> bool:
        """Whether a file or a folder changes its path."""
        return self.new_path(rel) != rel


@dataclass(frozen=True)
class PointerEdit:
    """The rewrite of one pointer: its holder before the move, its line, and its two spellings."""

    holder: str
    line: int
    old: str
    new: str
    edit: Edit


def join(folder: str, path: str) -> str | None:
    """Return a repository-relative path joined to a folder, None when it leaves the root.

    Examples
    --------
    >>> join("a/b", "../c.md"), join("a", "../../c.md"), join("", "./c.md")
    ('a/c.md', None, 'c.md')
    """
    parts = [part for part in folder.split("/") if part]
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


class PointerRewriter:
    """Find the pointers to moved files in the text of one holder, and spell them anew.

    ``exists`` answers whether a repository-relative path names a file or a folder before the move.
    ``syntaxes`` finds the pointers of each holder; the links, Markdown or wikilink, are read in every
    text file, since a YAML value may hold a Markdown paragraph. ``before`` and ``after`` index the
    files before and after the move, for the style ``shortest`` of a wikilink, and ``bases`` lists
    the folders of the declared styles ``base``.
    """

    def __init__(
        self,
        relocation: Relocation,
        exists: Callable[[str], bool],
        syntaxes: Syntaxes = Syntaxes(),
        before: FileIndex | None = None,
        after: FileIndex | None = None,
        bases: tuple[str, ...] = (),
        documents: LatexDocuments | None = None,
    ) -> None:
        self.relocation = relocation
        self.exists = exists
        self.syntaxes = syntaxes
        self.before = before
        self.after = after
        self.bases = bases
        self.documents = documents

    def _searched(self, holder: str, line: int, column: int) -> tuple[str, ...]:
        """Return the folders from which LaTeX resolves the target at a line and a column of a
        holder: the folder of each main document compiling it, and for a graphic the folders of
        its ``\\graphicspath``."""
        if self.documents is None:
            return ()
        graphic = self.documents.graphic(holder, line, column)
        folders: list[str] = []
        for compile in self.documents.compiles(holder):
            folders.append(compile.folder)
            if graphic:
                folders.extend(
                    folder
                    for entry in compile.search
                    if (folder := join(compile.folder, entry)) is not None
                )
        return tuple(dict.fromkeys(folders))

    def edits(self, holder: str, text: str, reserved: tuple[Edit, ...] = ()) -> list[PointerEdit]:
        """Return the rewrites of the pointers of one holder, outside the reserved spans."""
        starts = [0, *(index + 1 for index, char in enumerate(text) if char == "\n")]
        taken = [(edit.start, edit.end) for edit in reserved]
        found: list[PointerEdit] = []
        for start, raw, fmt, omit, styles in self._pointers(holder, text, starts):
            path = raw.split("#", 1)[0]
            if not path or SCHEME.match(path) or self._overlaps(taken, start, start + len(path)):
                continue
            # A value located inexactly, such as a JSON string spelled with an escape, is not
            # spelled at its offset, so an edit there would overwrite other characters.
            if not text.startswith(path, start):
                continue
            taken.append((start, start + len(path)))
            encoded = fmt == MARKDOWN
            decoded = urllib.parse.unquote(path) if encoded else path
            searched: tuple[str, ...] = ()
            if fmt == LATEX:
                line = bisect.bisect_right(starts, start)
                searched = self._searched(holder, line, start - starts[line - 1] + 1)
            new = self._respell(holder, decoded, fmt, omit, searched, styles)
            if new is None:
                continue
            if encoded and (decoded != path or any(char in new for char in " ()<>")):
                new = urllib.parse.quote(new, safe=SAFE)
            found.append(self._edit(holder, text, start, path, new))
        for match in BARE_PATH.finditer(text):
            start, path = match.start("path"), match["path"]
            if not shaped(path) or self._overlaps(taken, start, match.end("path")):
                continue
            new = self._respell(holder, path, BARE, ())
            if new is not None:
                found.append(self._edit(holder, text, start, path, new))
        return sorted(found, key=lambda pointer: pointer.edit.start)

    def _pointers(
        self, holder: str, text: str, starts: list[int]
    ) -> Iterator[tuple[int, str, str, tuple[str, ...], tuple[Style, ...]]]:
        """Yield the offset, the raw target, the syntax, the omitted suffixes and the path styles
        that the schema of a record fixes, of each candidate."""
        covering = self.syntaxes.covering(holder)
        names = {syntax.name for syntax in covering}
        syntaxes = [
            *covering,
            *(BUILT_IN[name] for name in (MARKDOWN, WIKILINK) if name not in names),
        ]
        for syntax in syntaxes:
            try:
                found = list(references_of(holder, text, [syntax], []))
            except ExtractionError:
                continue
            for item in found:
                reference = item.reference
                yield (
                    starts[reference.line - 1] + reference.column - 1,
                    reference.raw,
                    reference.format,
                    reference.omit,
                    reference.styles,
                )

    def _resolve(
        self,
        holder: str,
        stem: str,
        omit: tuple[str, ...],
        fmt: str,
        searched: tuple[str, ...] = (),
        styles: tuple[Style, ...] = (),
    ) -> tuple[str, Style, str] | None:
        """Return the file that a path names before the move, the style naming it, and the suffix
        added to the path to name it. A LaTeX path is also tried from each searched folder, under
        the style ``document`` carrying that folder.

        ``styles`` holds the styles that the mark of a record field fixes. As the check resolves
        such a value, each base folder of the mark is tried besides the declared ones, the style
        ``shortest`` is tried when the mark names it, and the first style of the mark naming a file
        prevails over the order of the styles; a value naming its file under no style of its mark
        keeps the first style naming it.
        """
        found = self._resolutions(holder, stem, omit, fmt, searched, styles)
        marked = (item for style in styles for item in found if item[1] == style)
        return next(marked, found[0] if found else None)

    def _resolutions(
        self,
        holder: str,
        stem: str,
        omit: tuple[str, ...],
        fmt: str,
        searched: tuple[str, ...],
        styles: tuple[Style, ...],
    ) -> list[tuple[str, Style, str]]:
        """Return every file that a path names before the move, with its style and its added
        suffix, in the order of the styles tried; the style ``shortest`` only when no other style
        names a file, or when the mark of the field names it."""
        bases = dict.fromkeys(
            (*self.bases, *(style.folder for style in styles if style.kind is StyleKind.BASE))
        )
        candidates: list[tuple[str | None, Style]] = [
            (join(posixpath.dirname(holder), stem), RELATIVE)
        ]
        if stem.startswith("/"):
            candidates.append((stem.lstrip("/"), ABSOLUTE))
        elif not stem.startswith("../"):
            rooted = stem[2:] if stem.startswith("./") else stem
            candidates.append((rooted, ROOT))
            candidates.extend(
                (posixpath.join(base, rooted), Style(StyleKind.BASE, base)) for base in bases
            )
        if not stem.startswith("/"):
            candidates.extend(
                (join(folder, stem), Style(StyleKind.DOCUMENT, folder)) for folder in searched
            )
        found: list[tuple[str, Style, str]] = []
        for rel, style in candidates:
            if not rel:
                continue
            named = next(
                (suffix for suffix in ("", *omit) if self.exists(rel + suffix)),
                None,
            )
            if named is not None:
                found.append((rel + named, style, named))
        shortest = (fmt == WIKILINK and not found) or SHORTEST in styles
        if shortest and self.before is not None and not stem.startswith(("../", "./", "/")):
            ends = self.before.ending(stem)
            if len(ends) == 1:
                added = "" if ends[0].endswith(stem) else posixpath.splitext(ends[0])[1]
                found.append((ends[0], SHORTEST, added))
        return found

    def _respell(
        self,
        holder: str,
        path: str,
        fmt: str,
        omit: tuple[str, ...],
        searched: tuple[str, ...] = (),
        styles: tuple[Style, ...] = (),
    ) -> str | None:
        """Return the new spelling of a path held by a holder, None when it needs none.

        The new spelling keeps the style by which the path named its file, the style of the mark of
        a record field first, a leading ``./``, a final slash, and a suffix omitted by the syntax.
        """
        trailing = "/" if path.endswith("/") and len(path) > 1 else ""
        stem = path.rstrip("/") or path
        resolved = self._resolve(holder, stem, omit, fmt, searched, styles)
        if resolved is None:
            return None
        target, style, added = resolved
        moved_target = self.relocation.moved(target)
        if not moved_target and (
            style.kind is not StyleKind.RELATIVE or not self.relocation.moved(holder)
        ):
            return None
        new = self._spell(self.relocation.new_path(target), style, holder)
        if added and new.endswith(added):
            new = new[: -len(added)]
        if stem.startswith("./") and not new.startswith(("../", "./")):
            new = f"./{new}"
        new += trailing
        return None if new == path else new

    def _spell(self, target: str, style: Style, holder: str) -> str:
        """Return the path of a file after the move, written in one style."""
        if style.kind is StyleKind.RELATIVE:
            new_folder = posixpath.dirname(self.relocation.new_path(holder)) or "."
            return posixpath.relpath(target, new_folder)
        if style.kind is StyleKind.ABSOLUTE:
            return f"/{target}"
        if style.kind is StyleKind.BASE and target.startswith(f"{style.folder}/"):
            return target[len(style.folder) + 1 :]
        if style.kind is StyleKind.DOCUMENT:
            return posixpath.relpath(target, self.relocation.new_path(style.folder) or ".")
        if style.kind is StyleKind.SHORTEST and self.after is not None:
            parts = target.split("/")
            for start in range(len(parts) - 1, -1, -1):
                end = "/".join(parts[start:])
                if self.after.ending(end) == (target,):
                    return end
        return target

    @staticmethod
    def _overlaps(taken: list[tuple[int, int]], start: int, end: int) -> bool:
        """Whether a span overlaps one span already taken."""
        return any(start < other_end and other_start < end for other_start, other_end in taken)

    @staticmethod
    def _edit(holder: str, text: str, start: int, old: str, new: str) -> PointerEdit:
        """Return the edit replacing the characters of one path."""
        return PointerEdit(
            holder, text.count("\n", 0, start) + 1, old, new, Edit(start, start + len(old), new)
        )
