"""
The pointers of one file: each target that a syntax finds there, resolved to the file it names.

A candidate that names a file is a pointer. A candidate that names no file is a pointer only when
its syntax reports unresolved targets for that file, as ``anagraphe refs check`` decides, since a
code span or a string of code may hold a path that is an example or a command.

The mentions of a file are wider: every candidate of a syntax, whether or not it names a file,
and every bare path, each with the paths of the repository that it may name, as a move reads
them. A check that a text no longer names a path reads the mentions.
"""

from __future__ import annotations

import bisect
import posixpath
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from anagraphe_read._core.exclusions import Exemptions
from anagraphe_read._core.files import walk
from anagraphe_read._core.links import Target
from anagraphe_read._core.metadata import MetadataReader
from anagraphe_read._references.configuration import ReadReferences
from anagraphe_read._references.model import (
    BARE,
    LATEX,
    MARKDOWN,
    SHORTEST,
    WIKILINK,
    Reference,
    Region,
    Style,
    StyleKind,
)
from anagraphe_read._references.readings import readings, searched_folders
from anagraphe_read._references.resolution import FileIndex, Resolver
from anagraphe_read._references.syntaxes import BARE_PATH, BUILT_IN, references_of, shaped


@dataclass(frozen=True)
class Pointer:
    """One target written in a file, and the file of the repository that it names."""

    source: str
    """The repository-relative POSIX path of the file holding the pointer."""
    line: int
    """The line of the target, counted from 1."""
    column: int
    """The column of the first character of the target, counted from 1, in code points."""
    raw: str
    """The target as written."""
    syntax: str
    """The syntax that found it, either ``markdown``, ``wikilink``, ``code``, ``latex``, or a syntax
    declared under ``references.syntaxes``.
    """
    region: str
    """``metadata`` when the target lies where the source of the file writes its metadata, such as a
    frontmatter, ``content`` otherwise.
    """
    target: str | None
    """The repository-relative POSIX path of the file named, without fragment; None when the target
    names no file of the repository, carries a URL scheme, or lies outside it.
    """
    named: str | None = None
    """The repository-relative POSIX path that the target names under the conventions of the
    repository, whether or not a file lies there. For an existing file, it equals ``target``.
    Otherwise, it is the path read under the first admitted style that applies, such as the path
    from the folder of the citing file for a relative link, normalized, or the path from the root
    for a root link. None for a URL, a path that leaves the repository, or a shortest-path link,
    such as a wikilink, that names no existing file.
    """


@dataclass(frozen=True)
class Mention:
    """One path written in a file, in a syntax or bare, and the paths of the repository that it
    may name.

    A mention is any target that a syntax finds, whether or not a file lies there and whatever the
    strictness of the syntax, or a bare path of any text file, as ``anagraphe move`` rewrites it.
    """

    source: str
    """The repository-relative POSIX path of the file holding the mention."""
    line: int
    """The line of the mention, counted from 1."""
    column: int
    """The column of the first character of the mention, counted from 1, in code points."""
    raw: str
    """The mention as written, with its fragment."""
    syntax: str
    """The syntax that found it, as for :class:`Pointer`, or ``bare`` for a bare path."""
    region: str
    """``metadata`` or ``content``, as for :class:`Pointer`."""
    target: str | None
    """The repository-relative POSIX path of the file or the folder named, when one exists."""
    readings: tuple[str, ...]
    """The repository-relative POSIX paths that the mention may name: the target alone when it
    exists; otherwise every reading that a move tries, from the folder of the file, from the root,
    from each base folder and from each folder searched by LaTeX, without repetition. Empty for a
    mention whose every reading leaves the repository.
    """


class PointerReader:
    """Find and resolve the pointers of the files of one repository, the file index built once."""

    def __init__(self, root: Path, section: ReadReferences) -> None:
        self.root = root.resolve()
        self.section = section
        self.metadata = section.metadata or MetadataReader(self.root)
        self.resolver = Resolver(self.root, section.conventions.bases())
        # The readings of a path are kept for its file, so that a drawing repeating one number
        # thousands of times examines its paths once.
        self._read: dict[
            tuple[str, str, tuple[str, ...], tuple[Style, ...]], tuple[str | None, tuple[str, ...]]
        ] = {}
        self._walked: list[str] | None = None
        self._present: frozenset[str] | None = None

    def _index(self) -> None:
        """Build the index of the ends of the paths, for the first pointer that needs it."""
        if self.resolver.index is None:
            self.resolver.index = FileIndex(self._walk())

    def _walk(self) -> list[str]:
        """Return the files of the repository, walked once."""
        if self._walked is None:
            self._walked = list(walk(self.root, self.root, Exemptions()))
        return self._walked

    def _exists(self, rel: str) -> bool:
        """Whether a file or a folder of the walk lies at a repository path.

        Existence is answered from the walk, as for a move, since a token may be no valid file
        name at all.
        """
        if self._present is None:
            files = self._walk()
            self._present = frozenset(files) | {parent for rel in files for parent in _parents(rel)}
        return rel in self._present

    def pointers(self, rel: str) -> tuple[Pointer, ...]:
        """Return the pointers of one repository-relative file, in the order of its syntaxes.

        A file that cannot be read, or that a syntax of keys cannot parse, holds no pointer of
        that syntax.
        """
        try:
            text = (self.root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ()
        regions = self.metadata.region(rel, text)
        found: list[Pointer] = []
        for syntax in self.section.syntaxes.covering(rel):
            try:
                items = list(references_of(rel, text, [syntax], regions))
            except ValueError:
                continue
            for item in items:
                pointer = self._pointer(item.reference, item.syntax, item.reports_unresolved)
                if pointer is not None:
                    found.append(pointer)
        return tuple(found)

    def mentions(self, rel: str) -> tuple[Mention, ...]:
        """Return the mentions of one repository-relative file, in the order of their positions.

        The syntaxes are those covering the file, and the Markdown links and wikilinks in every
        text file, as a move reads them; a bare path then counts where no syntax took its span, so
        each written path is one mention. A file that cannot be read holds no mention, and a syntax
        that cannot parse the file finds none there.
        """
        try:
            text = (self.root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ()
        regions = self.metadata.region(rel, text)
        starts = [0, *(index + 1 for index, char in enumerate(text) if char == "\n")]
        covering = self.section.syntaxes.covering(rel)
        names = {syntax.name for syntax in covering}
        syntaxes = [
            *covering,
            *(BUILT_IN[name] for name in (MARKDOWN, WIKILINK) if name not in names),
        ]
        taken: list[tuple[int, int]] = []
        found: list[Mention] = []
        for syntax in syntaxes:
            try:
                items = list(references_of(rel, text, [syntax], regions))
            except ValueError:
                continue
            for item in items:
                reference = item.reference
                start = starts[reference.line - 1] + reference.column - 1
                path = reference.raw.split("#", 1)[0]
                if not path or _overlaps(taken, start, start + len(path)):
                    continue
                mention = self._mention(reference, item.syntax)
                if mention is not None:
                    taken.append((start, start + len(path)))
                    found.append(mention)
        for match in BARE_PATH.finditer(text):
            start, path = match.start("path"), match["path"]
            if not shaped(path) or _overlaps(taken, start, match.end("path")):
                continue
            line = bisect.bisect_right(starts, start)
            inside = any(begin <= start < end for begin, end in regions)
            found.append(
                Mention(
                    rel,
                    line,
                    start - starts[line - 1] + 1,
                    match.group(0),
                    BARE,
                    str(Region.METADATA if inside else Region.CONTENT),
                    *self._readings(rel, path, ()),
                )
            )
        return tuple(sorted(found, key=lambda mention: (mention.line, mention.column)))

    def _mention(self, reference: Reference, syntax: str) -> Mention | None:
        """Return the mention of one candidate of a syntax, or None for a URL or an empty path."""
        target = Target.parse(reference.raw, decode=reference.encoded)
        if target.scheme or not target.path:
            return None
        convention = self.section.conventions.of_reference(reference, syntax)
        if reference.format == WIKILINK or SHORTEST in convention.styles:
            self._index()
        cited = self.resolver.resolve(reference, target, convention.styles).cited
        if cited is not None:
            named = cited.relative_to(self.root).as_posix()
            existing: tuple[str | None, tuple[str, ...]] = (named, (named,))
        else:
            searched: tuple[str, ...] = ()
            if reference.format == LATEX:
                documents = self.resolver.latex_documents()
                searched = searched_folders(
                    documents, reference.holder, reference.line, reference.column
                )
            existing = self._readings(reference.holder, target.path, searched, reference.styles)
        return Mention(
            reference.holder,
            reference.line,
            reference.column,
            reference.raw,
            syntax,
            str(reference.region),
            *existing,
        )

    def _readings(
        self,
        holder: str,
        path: str,
        searched: tuple[str, ...],
        styles: tuple[Style, ...] = (),
    ) -> tuple[str | None, tuple[str, ...]]:
        """Return the file or folder that a path names when one exists, and the readings of the
        path: that file or folder alone, else every reading that a move tries."""
        key = (holder, path, searched, styles)
        if key not in self._read:
            self._read[key] = self._examine(holder, path, searched, styles)
        return self._read[key]

    def _examine(
        self,
        holder: str,
        path: str,
        searched: tuple[str, ...],
        styles: tuple[Style, ...],
    ) -> tuple[str | None, tuple[str, ...]]:
        """Return the readings of a path, examining the repository for the first that exists."""
        stem = path.rstrip("/") or path
        bases = tuple(
            dict.fromkeys(
                (
                    *self.section.conventions.bases(),
                    *(style.folder for style in styles if style.kind is StyleKind.BASE),
                )
            )
        )
        paths = tuple(dict.fromkeys(rel for rel, _ in readings(holder, stem, bases, searched)))
        for rel in paths:
            if self._exists(rel):
                return rel, (rel,)
        return None, paths

    def _pointer(self, reference: Reference, syntax: str, default: bool) -> Pointer | None:
        """Return the pointer of one candidate, or None for a candidate that is no pointer."""
        target = Target.parse(reference.raw, decode=reference.encoded)
        convention = self.section.conventions.of_reference(reference, syntax)
        strict = default if convention.strict is None else syntax in convention.strict
        named: str | None = None
        if not target.scheme:
            if reference.format == WIKILINK or SHORTEST in convention.styles:
                self._index()
            cited = self.resolver.resolve(reference, target, convention.styles).cited
            if cited is not None:
                named = cited.relative_to(self.root).as_posix()
        if named is None and not strict:
            return None
        path = named
        if path is None and not target.scheme and reference.format != WIKILINK:
            folders: tuple[str, ...] = ()
            if reference.format == LATEX:
                compiles = self.resolver.latex_documents().compiles(reference.holder)
                folders = tuple(compile.folder for compile in compiles)
            path = _named(reference.holder, target.path, convention.styles, folders)
        return Pointer(
            reference.holder,
            reference.line,
            reference.column,
            reference.raw,
            syntax,
            str(reference.region),
            named,
            path,
        )


def _parents(rel: str) -> Iterator[str]:
    """Yield the folders holding a repository path, from the nearest.

    Examples
    --------
    >>> list(_parents("a/b/c.md"))
    ['a/b', 'a']
    """
    while "/" in rel:
        rel = rel.rsplit("/", 1)[0]
        yield rel


def _overlaps(taken: list[tuple[int, int]], start: int, end: int) -> bool:
    """Whether a span overlaps one span already taken.

    Examples
    --------
    >>> _overlaps([(4, 10)], 8, 12), _overlaps([(4, 10)], 10, 12)
    (True, False)
    """
    return any(start < other_end and other_start < end for other_start, other_end in taken)


def _inside(path: str) -> str | None:
    """Return a path normalized below the root, or None when it leaves the repository."""
    normal = posixpath.normpath(path)
    return None if normal in (".", "") or normal.split("/")[0] == ".." else normal


def _named(
    holder: str, path: str, styles: tuple[Style, ...], documents: tuple[str, ...] = ()
) -> str | None:
    """Return the path that a target naming no file names, under the first admitted style that
    applies to it; a path that no admitted style reads is read from the folder of the holder, or
    from the root when it opens on ``/``. The style ``document`` reads it from the first of the
    folders of the main documents compiling the holder, and applies when one compiles it.

    Examples
    --------
    >>> from anagraphe_read._references.model import DOCUMENT, RELATIVE, ROOT
    >>> _named("a/b/note.md", "../../c/gone.md", (RELATIVE,))
    'c/gone.md'
    >>> _named("a/note.md", "c/gone.md", (ROOT, RELATIVE)), _named("a/note.md", "/c/gone.md", (RELATIVE,))
    ('c/gone.md', 'c/gone.md')
    >>> _named("note.md", "../outside.md", (RELATIVE,)) is None
    True
    >>> _named("doc/parts/a.tex", "parts/gone", (DOCUMENT, RELATIVE), ("doc",))
    'doc/parts/gone'
    >>> _named("doc/parts/a.tex", "gone", (DOCUMENT, RELATIVE))
    'doc/parts/gone'
    """
    folder = posixpath.dirname(holder)
    rooted = path[2:] if path.startswith("./") else path
    climbs = path.startswith("../")
    for style in styles:
        if style.kind is StyleKind.DOCUMENT and documents and not path.startswith("/"):
            return _inside(posixpath.join(documents[0], path))
        if style.kind is StyleKind.RELATIVE and not path.startswith("/"):
            return _inside(posixpath.join(folder, path))
        if style.kind is StyleKind.ABSOLUTE and path.startswith("/"):
            return _inside(path.lstrip("/"))
        if style.kind is StyleKind.ROOT and not climbs and not path.startswith("/"):
            return _inside(rooted)
        if style.kind is StyleKind.BASE and not climbs and not path.startswith("/"):
            return _inside(posixpath.join(style.folder, rooted))
    if path.startswith("/"):
        return _inside(path.lstrip("/"))
    return _inside(posixpath.join(folder, path))
