"""
The rules that a reference obeys, and the rules that the prose of a Markdown file obeys about
references, each reporting one kind of issue.

A rule of :data:`RULES` reads one evaluated reference, :class:`Subject`, and returns its
:class:`Breach`, or None when the reference obeys it. A rule of :data:`PROSE_RULES` reads the prose
of one Markdown file, and yields each :class:`Passage` that breaks it. Both registries fix the kinds
and their order of report. A repository silences a kind under ``references.ignore``, and a new rule
extends the check by joining a registry.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from anagraphe_read._core.anchors import has_block_anchor
from anagraphe_read._core.conditions import Condition
from anagraphe_read._core.filters import scalars
from anagraphe_read._core.published import body

from anagraphe_read._core.links import Target
from anagraphe_read._references.conventions import Convention
from anagraphe_read._references.model import (
    LATEX,
    MARKDOWN,
    WIKILINK,
    Fragments,
    Reference,
    Style,
    StyleKind,
)
from anagraphe_read._references.resolution import Resolution


@dataclass(frozen=True)
class Breach:
    """The issue that a reference raises under one rule: its detail, and whether it blocks."""

    detail: str
    blocking: bool = True


@dataclass(frozen=True)
class Unlinkable:
    """Files that the other files must not cite, such as archived or queued notes.

    A pointer written in one of ``syntaxes`` and citing a file that ``target`` selects breaks the
    declaration, unless its holding file meets ``unless``. A file that ``target`` selects may cite
    the files that ``target`` selects.
    """

    target: Condition
    unless: Condition | None = None
    blocking: bool = True
    syntaxes: frozenset[str] = frozenset({MARKDOWN, WIKILINK})

    def reason(self, metadata: Mapping[str, Any]) -> str:
        """Return what makes a selected file unlinkable: the values of the filter selecting it.

        Examples
        --------
        >>> from anagraphe_read._core.filters import Filter
        >>> rule = Unlinkable(Condition(filters=(Filter((("status", ("queued",)),)),)))
        >>> rule.reason({"status": "queued"})
        'has status queued'
        >>> Unlinkable(Condition(("/drafts/",))).reason({})
        'lies at an unlinkable path'
        """
        for selected in self.target.filters:
            if selected.selects(metadata):
                values = (
                    f"{key} {', '.join(scalars(metadata.get(key)))}"
                    for key, _ in selected.conditions
                )
                return "has " + " and ".join(values)
        return "lies at an unlinkable path"


@dataclass(frozen=True)
class BuildProducts:
    """The folders that a build writes, which a fresh clone lacks until the build runs.

    A path that names no file below such a folder is not broken while the folder is absent, since
    the build has not yet written the file. Once the folder exists, the build has run, and a missing
    file is broken. The patterns follow the syntax of ``.gitignore``.
    """

    patterns: tuple[str, ...] = ()
    folders: Condition = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "folders", Condition(self.patterns))

    def unbuilt(self, rel: str, root: Path) -> bool:
        """Whether a repository-relative path lies below a declared folder absent from the root.

        The outermost folder of the path that a pattern names decides.

        Examples
        --------
        >>> import tempfile
        >>> root = Path(tempfile.mkdtemp())
        >>> products = BuildProducts(("**/tex/generated/",))
        >>> products.unbuilt("doc/tex/generated/body", root)
        True
        >>> (root / "doc/tex/generated").mkdir(parents=True)
        >>> products.unbuilt("doc/tex/generated/body", root)
        False
        >>> products.unbuilt("doc/tex/body", root)
        False
        """
        if not self.patterns:
            return False
        parts = PurePosixPath(rel).parts
        for end in range(1, len(parts)):
            folder = "/".join(parts[:end])
            if self.folders.holds(folder + "/"):
                return not (root / folder).is_dir()
        return False


def _no_metadata(_rel: str) -> Mapping[str, Any]:
    """Return the empty metadata of a file, for a context declaring no metadata source."""
    return {}


def _no_exclusion(_rel: str) -> bool:
    """Return that no file is excluded, for a context declaring no exclusion."""
    return False


@dataclass(frozen=True)
class Subject:
    """One reference, the parts of its target, and the files that its path names."""

    reference: Reference
    target: Target
    #: None for a target carrying a URL scheme, which resolves outside the repository.
    resolution: Resolution | None
    #: The link formats and the path styles that the reference admits.
    convention: Convention = Convention()

    @property
    def cited(self) -> Path | None:
        """Return the cited file, under an admitted style first."""
        if self.resolution is None:
            return None
        return self.resolution.under(self.convention.styles) or self.resolution.cited


@dataclass(frozen=True)
class RuleContext:
    """The declarations and the file access that the rules share."""

    #: The URL schemes resolved outside the repository, in lowercase.
    schemes: frozenset[str]
    fragments: Fragments
    #: Return the text of a file, each file read once.
    read: Callable[[Path], str]
    #: The root of the repository, from which the paths of an issue are written.
    root: Path = Path(".")
    #: Return the metadata of a repository-relative file, read from its declared source.
    metadata: Callable[[str], Mapping[str, Any]] = field(default=_no_metadata)
    #: The files that the other files must not cite.
    unlinkable: tuple[Unlinkable, ...] = ()
    #: Whether the section excludes a repository-relative file by its path.
    excluded: Callable[[str], bool] = field(default=_no_exclusion)
    #: The folders that a build writes, below which a missing file waits for the build.
    build_products: BuildProducts = BuildProducts()


class Rule(Protocol):
    """One rule of the references, reporting one kind of issue."""

    @property
    def kind(self) -> str:
        """Return the kind of issue reported by the rule."""
        raise NotImplementedError

    @property
    def description(self) -> str:
        """Return the one-sentence description of the kind, listed in a findings log."""
        raise NotImplementedError

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        """Return the breach of a reference, None when the reference obeys."""
        raise NotImplementedError


@dataclass(frozen=True)
class ForeignScheme:
    """A target carries a URL scheme that no reader of the repository resolves.

    An editor writes an absolute address, such as ``vscode-webview://``, valid in one window only.
    """

    kind: str = "foreign-scheme"
    description: str = "A target carries a URL scheme outside the declared schemes."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        scheme = subject.target.scheme
        if scheme is None or scheme in context.schemes:
            return None
        return Breach(f"no reader resolves the scheme {scheme}")


@dataclass(frozen=True)
class HeadingFragment:
    """A fragment opens on no caret, as the slug of a heading does, where only blocks are admitted."""

    kind: str = "heading-fragment"
    description: str = "A fragment names a heading, where only block anchors are admitted."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        fragment = subject.target.fragment
        if (
            context.fragments is not Fragments.BLOCK
            or subject.resolution is None
            or not fragment
            or fragment.startswith("^")
        ):
            return None
        return Breach(f"the fragment #{fragment} is no block anchor #^name")


#: The order in which the detail of a broken path names the kinds of the styles tried.
SOUGHT_ORDER = (
    StyleKind.RELATIVE,
    StyleKind.DOCUMENT,
    StyleKind.ROOT,
    StyleKind.ABSOLUTE,
    StyleKind.BASE,
    StyleKind.SHORTEST,
)


def _sought(style: Style) -> str:
    """Return the starting point of a path style, in words."""
    if style.kind is StyleKind.BASE:
        return f"from the folder {style.folder}"
    return {
        StyleKind.RELATIVE: "from the folder of the file",
        StyleKind.DOCUMENT: "from the folder of a main document compiling it",
        StyleKind.ROOT: "from the repository root",
        StyleKind.ABSOLUTE: "from the repository root",
        StyleKind.SHORTEST: "as the end of the path of a file",
    }[style.kind]


def sought(styles: tuple[Style, ...]) -> str:
    """Return the detail of a path naming no file under the styles tried, each starting point
    named once.

    Examples
    --------
    >>> from anagraphe_read._references.model import RELATIVE, ROOT
    >>> sought((RELATIVE, ROOT))
    'names no file, from the folder of the file nor from the repository root'
    >>> sought((RELATIVE, ROOT, Style(StyleKind.BASE, "notes")))
    'names no file, from the folder of the file, from the repository root, nor from the folder notes'
    >>> sought((RELATIVE,))
    'names no file from the folder of the file'
    """
    ordered = sorted(styles, key=lambda style: SOUGHT_ORDER.index(style.kind))
    points = list(dict.fromkeys(_sought(style) for style in ordered))
    if len(points) < 2:
        return " ".join(["names no file", *points])
    head = ", ".join(points[:-1])
    return f"names no file, {head}{',' if len(points) > 2 else ''} nor {points[-1]}"


@dataclass(frozen=True)
class Broken:
    """The path of a target names no file under any path style; the detail names each starting
    point from which the path was sought.

    A path sought below a declared build folder that is absent is not broken, since the build
    writes its file.
    """

    kind: str = "broken"
    description: str = "The path of a strict syntax names no file."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        resolution = subject.resolution
        if (
            resolution is None
            or resolution.resolved
            or resolution.outside is not None
            or resolution.ambiguous
            or resolution.unevaluated
        ):
            return None
        if any(context.build_products.unbuilt(rel, context.root) for rel in resolution.sought):
            return None
        return Breach(sought(resolution.tried))


@dataclass(frozen=True)
class UnevaluatedSearchPath:
    """A LaTeX graphic names no file, while its main document hides a folder of the search."""

    kind: str = "unevaluated-search-path"
    description: str = (
        "A LaTeX graphic names no file, while its main document hides a folder of the search."
    )

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        resolution = subject.resolution
        if resolution is None or resolution.resolved or not resolution.unevaluated:
            return None
        return Breach(
            "names no file in the folders searched, and the files of its main document hide a "
            "folder of the search behind a macro or an input leaving the repository",
            blocking=False,
        )


@dataclass(frozen=True)
class AmbiguousLink:
    """The end of a path names several files, and no other style names one."""

    kind: str = "ambiguous-link"
    description: str = "The end of a path names several files."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        resolution = subject.resolution
        if resolution is None or resolution.resolved or not resolution.ambiguous:
            return None
        root = context.root
        names = ", ".join(path.relative_to(root).as_posix() for path in resolution.ambiguous)
        return Breach(f"names several files: {names}")


@dataclass(frozen=True)
class OutsideRepository:
    """The path of a target names a file outside the repository, which resolves on one machine only."""

    kind: str = "outside-repository"
    description: str = "The path of a target names a file outside the repository."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        resolution = subject.resolution
        if resolution is None or resolution.resolved or resolution.outside is None:
            return None
        return Breach("names a file outside the repository")


@dataclass(frozen=True)
class PathStyle:
    """The path of a target names a file only under a path style that its convention leaves out."""

    kind: str = "convention"
    description: str = "A path names its file only under a path style left out by its convention."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        resolution, convention = subject.resolution, subject.convention
        if resolution is None or not resolution.resolved:
            return None
        if any(style in resolution.resolved for style in convention.styles):
            return None
        written = " or ".join(str(style) for style in resolution.resolved)
        return Breach(
            f"a pointer of the {subject.reference.region} must be written {convention.describe()}, "
            f"not {written}"
        )


@dataclass(frozen=True)
class LinkFormat:
    """A pointer naming a file is written in a syntax that its convention leaves out."""

    kind: str = "link-format"
    description: str = "A pointer is written in a syntax that its convention leaves out."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        written, convention = subject.reference.format, subject.convention
        if convention.admits(written) or subject.resolution is None:
            return None
        names = " or ".join(convention.formats or ())
        return Breach(
            f"a pointer of the {subject.reference.region} must be written as {names}, "
            f"not {written}"
        )


@dataclass(frozen=True)
class BrokenAnchor:
    """A fragment ``#^name`` names no block anchor of the cited file."""

    kind: str = "broken-anchor"
    description: str = "A fragment names no block anchor of the cited file."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        fragment = subject.target.fragment
        cited = subject.cited
        if cited is None or not fragment.startswith("^"):
            return None
        if has_block_anchor(context.read(cited), fragment[1:]):
            return None
        return Breach(f"no line of {cited.name} closes on the anchor {fragment}")


@dataclass(frozen=True)
class UnlinkableTarget:
    """A pointer cites a file that the section declares unlinkable, from a file outside it."""

    kind: str = "unlinkable-target"
    description: str = "A pointer cites a file that the declared rules forbid to cite."

    def check(self, subject: Subject, context: RuleContext) -> Breach | None:
        cited = subject.cited
        if not context.unlinkable or cited is None:
            return None
        try:
            rel = cited.relative_to(context.root).as_posix()
        except ValueError:
            return None
        # A file excluded by path, such as a template, holds metadata that is not its own.
        if context.excluded(rel):
            return None
        holder = subject.reference.holder
        # The rule protects the other files from depending on unlinkable material, not that
        # material from itself, so an unlinkable file cites freely.
        if any(entry.target.holds(holder, context.metadata) for entry in context.unlinkable):
            return None
        for entry in context.unlinkable:
            if subject.reference.format not in entry.syntaxes:
                continue
            if not entry.target.holds(rel, context.metadata):
                continue
            if entry.unless is not None and entry.unless.holds(holder, context.metadata):
                continue
            reason = entry.reason(context.metadata(rel))
            return Breach(f"{rel} {reason}, so it must not be cited", entry.blocking)
        return None


@dataclass(frozen=True)
class Passage:
    """A passage of the prose of a file that breaks a rule: its offset, its text and its breach."""

    #: The offset of the passage in the text of the file.
    start: int
    #: The passage as the file writes it.
    text: str
    breach: Breach


class ProseRule(Protocol):
    """One rule of the prose of a Markdown file, reporting one kind of issue."""

    @property
    def kind(self) -> str:
        """Return the kind of issue reported by the rule."""
        raise NotImplementedError

    @property
    def description(self) -> str:
        """Return the one-sentence description of the kind, listed in a findings log."""
        raise NotImplementedError

    def check(self, text: str, prose: str) -> Iterator[Passage]:
        """Yield each passage of the prose that breaks the rule.

        ``prose`` is the text with each region outside the prose replaced by spaces, as
        :func:`~anagraphe_read._core.regions.prose` returns it, so that each offset of the prose
        is the offset of the same character in ``text``.
        """
        raise NotImplementedError


#: A block anchor token: a caret followed by a unit identifier, the name of a block anchor. The
#: caret follows the start of the text, a space, a line break, an opening parenthesis or the ``#``
#: of a fragment, so that a superscript written outside mathematics, such as ``x^2`` or
#: ``\mathbb{R}^d``, and a footnote ``[^1]`` are no tokens.
ANCHOR_TOKEN = re.compile(rf"(?<![^\s(#])\^{body('unit-id')}")


@dataclass(frozen=True)
class RawAnchor:
    """A block anchor token ``^name`` is written in the prose, where a link to its block is due.

    A token declares its anchor when it closes its line after a space or a line break, as
    :func:`~anagraphe_read._core.anchors.has_block_anchor` reads a declaration, so such a token
    raises nothing. A token inside a link, a code span, a code block, mathematics or the
    frontmatter lies outside the prose, so it raises nothing either.

    Examples
    --------
    >>> from anagraphe_read._core.regions import prose
    >>> text = "Use ^lemma-two here, [as linked](#^lemma-two). A claim. ^claim\\n"
    >>> [passage.text for passage in RawAnchor().check(text, prose(text))]
    ['^lemma-two']
    """

    kind: str = "raw-anchor"
    description: str = "A block anchor token is written in the prose, where a link is due."

    def check(self, text: str, prose: str) -> Iterator[Passage]:
        for match in ANCHOR_TOKEN.finditer(prose):
            start, end = match.span()
            line_end = text.find("\n", end)
            closes_line = not text[end : len(text) if line_end < 0 else line_end].strip()
            if closes_line and (start == 0 or text[start - 1].isspace()):
                continue
            yield Passage(
                start,
                match.group(),
                Breach(
                    "a block anchor written in the prose; cite its block by a link, "
                    f"such as [text](#{match.group()})"
                ),
            )


#: The rules of the references, in their order of report for one reference.
RULES: tuple[Rule, ...] = (
    ForeignScheme(),
    LinkFormat(),
    HeadingFragment(),
    Broken(),
    UnevaluatedSearchPath(),
    AmbiguousLink(),
    OutsideRepository(),
    PathStyle(),
    BrokenAnchor(),
    UnlinkableTarget(),
)

#: The rules of the prose of a Markdown file, in their order of report for one file.
PROSE_RULES: tuple[ProseRule, ...] = (RawAnchor(),)
