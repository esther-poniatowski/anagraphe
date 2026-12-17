"""
The compile folders of the LaTeX files of a repository, read from their main documents.

LaTeX resolves the path of ``\\input``, ``\\include`` and ``\\subfile`` from the folder in which it
compiles, which is the folder of the main document. It resolves the path of ``\\includegraphics``
and ``\\includepdf`` from that folder, then from each folder of ``\\graphicspath``. A main document is
a file holding ``\\documentclass``. A file reached from a main document through its inputs, at any
depth, is compiled from the folder of that document, and a file reached from several main documents
is compiled from each of their folders. A path naming a file from one of these folders names it
under the path style ``document``.

A command whose argument holds a macro, such as ``\\input{\\RootPath/style}``, names a file that the
reader cannot locate, and so does an input leaving the repository. When a file reached from a main
document holds such an input, or a ``\\graphicspath`` folder built from a macro, the search of the
graphics of that document is unevaluated: a graphic found under no folder is not known to be
missing. The folders of every ``\\graphicspath`` reached from a document are searched together,
since the reader does not follow which declaration LaTeX executes last.
"""

from __future__ import annotations

import bisect
import posixpath
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

#: The suffix of a LaTeX source, which an input may omit.
SOURCE_SUFFIX = ".tex"
#: A comment, from an unescaped ``%`` to the end of its line.
COMMENT = re.compile(r"(?<!\\)%[^\n]*")
#: The command that opens a main document.
DOCUMENT_CLASS = re.compile(r"\\documentclass\b")
#: The commands that LaTeX resolves from the folder of the compile only.
INPUT = re.compile(r"\\(?:input|include|subfile)(?:\[[^\]]*\])?\{(?P<target>[^{}\n]+)\}")
#: The commands that LaTeX also resolves from the folders of ``\graphicspath``.
GRAPHIC = re.compile(
    r"\\(?:includegraphics|includepdf)\*?(?:\[[^\]]*\])?\{(?P<target>[^{}\\#\n]+)\}"
)
#: A declaration of the graphics folders: ``\graphicspath{{a/}{b/}}``.
GRAPHICS_PATH = re.compile(r"\\graphicspath\s*\{(?P<folders>(?:\s*\{[^{}]*\})*)\s*\}")
FOLDER = re.compile(r"\{([^{}]*)\}")


@dataclass(frozen=True)
class Compile:
    """One main document reaching a file, and the search of the graphics of that document.

    Examples
    --------
    >>> Compile("doc/main.tex", ("pictures/",), False).folder
    'doc'
    """

    #: The repository-relative path of the main document.
    document: str
    #: The folders of ``\graphicspath``, written from the folder of the document, in their order.
    search: tuple[str, ...] = ()
    #: Whether a file reached from the document holds an input or a graphics folder that the
    #: reader cannot locate, so that the search of a graphic is unevaluated.
    unevaluated: bool = False

    @property
    def folder(self) -> str:
        """Return the folder of the main document, from which LaTeX compiles."""
        return posixpath.dirname(self.document)


class LatexDocuments:
    """The main documents of a repository, and the compiles reaching each of its LaTeX files.

    The sources are read once, on the first question, from the files of the repository whose
    suffix is ``.tex``. A source that cannot be read holds no command.

    Examples
    --------
    >>> import tempfile
    >>> root = Path(tempfile.mkdtemp())
    >>> files = {
    ...     "doc/main.tex": "\\\\documentclass{article}\\n\\\\input{parts/a}\\n",
    ...     "doc/parts/a.tex": "\\\\includegraphics{logo} % \\\\input{parts/b}\\n",
    ...     "doc/parts/b.tex": "",
    ... }
    >>> for rel, text in files.items():
    ...     (root / rel).parent.mkdir(parents=True, exist_ok=True)
    ...     _ = (root / rel).write_text(text)
    >>> documents = LatexDocuments(root, files)
    >>> [compile.document for compile in documents.compiles("doc/parts/a.tex")]
    ['doc/main.tex']
    >>> documents.compiles("doc/parts/b.tex")
    ()
    >>> documents.graphic("doc/parts/a.tex", 1, 18), documents.graphic("doc/main.tex", 2, 8)
    (True, False)
    """

    def __init__(self, root: Path, files: Iterable[str]) -> None:
        self.root = root
        self.sources = tuple(sorted(rel for rel in files if rel.endswith(SOURCE_SUFFIX)))
        self._texts: dict[str, str] = {}
        self._compiles: dict[str, tuple[Compile, ...]] | None = None

    def compiles(self, rel: str) -> tuple[Compile, ...]:
        """Return the compiles of the main documents that reach a file, in the order of the
        documents; empty for a file that no main document reaches."""
        if self._compiles is None:
            self._compiles = self._build()
        return self._compiles.get(rel, ())

    def graphic(self, rel: str, line: int, column: int) -> bool:
        """Whether the target written at a line and a column of a file belongs to a graphics
        command, which LaTeX also resolves from the folders of ``\\graphicspath``."""
        text = self._text(rel)
        starts = [0, *(index + 1 for index, char in enumerate(text) if char == "\n")]
        for match in GRAPHIC.finditer(text):
            raw = match["target"]
            start = match.start("target") + raw.index(raw.strip()) if raw.strip() else -1
            number = bisect.bisect_right(starts, start)
            if number == line and start - starts[number - 1] + 1 == column:
                return True
        return False

    def _text(self, rel: str) -> str:
        """Return the text of a source, its comments blanked so that its columns are kept."""
        if rel not in self._texts:
            try:
                text = (self.root / rel).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                text = ""
            self._texts[rel] = COMMENT.sub(lambda match: " " * len(match.group(0)), text)
        return self._texts[rel]

    def _build(self) -> dict[str, tuple[Compile, ...]]:
        """Return the compiles reaching each source, walking the inputs of each main document."""
        sources = frozenset(self.sources)
        reached: dict[str, list[Compile]] = {}
        for document in self.sources:
            if not DOCUMENT_CLASS.search(self._text(document)):
                continue
            folder = posixpath.dirname(document)
            files = [document]
            search: list[str] = []
            unevaluated = False
            for current in files:
                text = self._text(current)
                for declaration in GRAPHICS_PATH.finditer(text):
                    for entry in FOLDER.findall(declaration["folders"]):
                        entry = entry.strip()
                        if "\\" in entry:
                            unevaluated = True
                        elif entry not in search:
                            search.append(entry)
                for match in INPUT.finditer(text):
                    target = match["target"].strip()
                    if "\\" in target:
                        unevaluated = True
                        continue
                    found, outside = _source(folder, target, sources)
                    unevaluated = unevaluated or outside
                    if found is not None and found not in files:
                        files.append(found)
            compile = Compile(document, tuple(search), unevaluated)
            for rel in files:
                reached.setdefault(rel, []).append(compile)
        return {rel: tuple(compiles) for rel, compiles in reached.items()}


def _source(folder: str, target: str, sources: frozenset[str]) -> tuple[str | None, bool]:
    """Return the source that an input names from the folder of a compile, and whether the input
    leaves the repository.

    Examples
    --------
    >>> sources = frozenset({"doc/parts/a.tex"})
    >>> _source("doc", "parts/a", sources), _source("doc", "parts/a.tex", sources)
    (('doc/parts/a.tex', False), ('doc/parts/a.tex', False))
    >>> _source("doc", "../../common/style", sources), _source("doc", "/usr/share/style", sources)
    ((None, True), (None, True))
    """
    if target.startswith("/"):
        return None, True
    path = posixpath.normpath(posixpath.join(folder, target))
    if path == ".." or path.startswith("../"):
        return None, True
    for candidate in (path, path + SOURCE_SUFFIX):
        if candidate in sources:
            return candidate, False
    return None, False
