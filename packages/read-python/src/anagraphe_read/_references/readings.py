"""
The paths that a written target may name, before any file confirms one of them.

A target written in a file names a path under one of the path styles: from the folder of the file,
from the root, from the root with a leading ``/``, from a declared base folder, or from a folder
from which LaTeX compiles the file. The move of a file tries these readings to find the file that
a pointer names, and the mentions of a file publish them for a target that names no file.
"""

from __future__ import annotations

import posixpath

from anagraphe_read._references.latex import LatexDocuments
from anagraphe_read._references.model import ABSOLUTE, RELATIVE, ROOT, Style, StyleKind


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


def readings(
    holder: str, stem: str, bases: tuple[str, ...] = (), searched: tuple[str, ...] = ()
) -> list[tuple[str, Style]]:
    """Return each path that a target written in a holder may name, with the style reading it.

    The order is the order in which the move tries them: from the folder of the holder, then from
    the root with a leading ``/`` or from the root and each base folder, then from each folder
    searched by LaTeX. A reading that leaves the repository is left out.

    Parameters
    ----------
    holder : str
        The repository-relative path of the file holding the target.
    stem : str
        The path of the target, without fragment and without final slash.
    bases : tuple[str, ...]
        The folders of the declared styles ``base``.
    searched : tuple[str, ...]
        The folders from which LaTeX resolves the target, as :func:`searched_folders` returns them.

    Examples
    --------
    >>> [path for path, _ in readings("docs/note.md", "research/a.md")]
    ['docs/research/a.md', 'research/a.md']
    >>> [path for path, _ in readings("docs/note.md", "../research/a.md")]
    ['research/a.md']
    >>> [path for path, _ in readings("a.md", "b/c.md", bases=("notes",))]
    ['b/c.md', 'b/c.md', 'notes/b/c.md']
    """
    candidates: list[tuple[str | None, Style]] = [(join(posixpath.dirname(holder), stem), RELATIVE)]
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
    return [(path, style) for path, style in candidates if path]


def searched_folders(
    documents: LatexDocuments | None, holder: str, line: int, column: int
) -> tuple[str, ...]:
    """Return the folders from which LaTeX resolves the target at a line and a column of a
    holder: the folder of each main document compiling it, and for a graphic the folders of its
    ``\\graphicspath``."""
    if documents is None:
        return ()
    graphic = documents.graphic(holder, line, column)
    folders: list[str] = []
    for compile in documents.compiles(holder):
        folders.append(compile.folder)
        if graphic:
            folders.extend(
                folder
                for entry in compile.search
                if (folder := join(compile.folder, entry)) is not None
            )
    return tuple(dict.fromkeys(folders))
