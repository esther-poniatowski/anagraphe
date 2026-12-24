"""
The check of the references of a repository: find, resolve, then apply every rule.

The check reads each selected file through the syntaxes that cover it, locates each candidate in
the metadata or the content of its file, resolves it once, and applies the rules of
:data:`~anagraphe.references.rules.RULES` in their order. A candidate naming no file is a pointer
only when its syntax is strict there. The check then reads the prose of each selected Markdown file
under the rules of :data:`~anagraphe.references.rules.PROSE_RULES`. When the syntax ``record-path``
reads the schemas of the records, the check last reports each invalid mark ``x-path`` of these
schemas, every contract of the registry read. The check writes no file.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from anagraphe_read._core.exclusions import Exemptions
from anagraphe_read._core.files import TextCache, select, walk
from anagraphe_read._core.issues import Issue, IssueKind, Report, link
from anagraphe_read._core.metadata import MetadataReader
from anagraphe_read._core.regions import prose

from anagraphe_read._core.links import Target
from anagraphe.references.configuration import ReferenceConfig
from anagraphe_read._references.model import SHORTEST, WIKILINK, Reference
from anagraphe_read._references.resolution import FileIndex, Resolver
from anagraphe_read._references.schemas import INVALID_PATH_DECLARATION
from anagraphe.references.rules import (
    PROSE_RULES,
    RULES,
    ProseRule,
    Rule,
    RuleContext,
    Subject,
)
from anagraphe_read._references.syntaxes import ExtractionError, Found, references_of

#: The kind of issue reported for a file whose syntax prevents the extraction of its references.
UNREADABLE = "unreadable-file"

#: The suffix of the Markdown files, whose prose the rules of the prose read.
MARKDOWN_SUFFIX = ".md"

#: Every kind of issue that the check can report: one per rule of a reference, one per rule of the
#: prose, then the unreadable file and the invalid mark of a schema.
KINDS: tuple[IssueKind, ...] = (
    tuple(IssueKind(rule.kind, rule.description) for rule in RULES)
    + tuple(IssueKind(rule.kind, rule.description) for rule in PROSE_RULES)
    + (
        IssueKind(UNREADABLE, "A document read by a syntax of keys cannot be parsed."),
        IssueKind(
            INVALID_PATH_DECLARATION,
            "A schema mark x-path names no path style, or sits where a field has no key path.",
        ),
    )
)


class ReferenceChecker:
    """Check the references of one repository against its declaration."""

    def __init__(
        self,
        root: Path,
        config: ReferenceConfig,
        rules: tuple[Rule, ...] = RULES,
        prose_rules: tuple[ProseRule, ...] = PROSE_RULES,
    ) -> None:
        self.root = root.resolve()
        self.config = config
        self.rules = tuple(rule for rule in rules if rule.kind not in config.ignored)
        self.prose_rules = tuple(rule for rule in prose_rules if rule.kind not in config.ignored)
        self.read = TextCache()
        self.resolver = Resolver(self.root, config.conventions.bases())
        self.metadata = config.metadata or MetadataReader(self.root)
        self.context = RuleContext(
            config.schemes,
            config.fragments,
            self.read,
            self.root,
            metadata=self.metadata,
            unlinkable=config.unlinkable,
            excluded=lambda rel: config.exemptions.excludes_path(PurePosixPath(rel)),
            build_products=config.build_products,
        )

    def _index(self) -> FileIndex:
        """Return the index of the ends of the paths, built on the first pointer that needs it.

        The index lists every file that is not hidden, excluded ones included, since an excluded
        file stays a valid target.
        """
        if self.resolver.index is None:
            self.resolver.index = FileIndex(walk(self.root, self.root, Exemptions()))
        return self.resolver.index

    def covers(self, rel: str) -> bool:
        """Whether one syntax reads a repository-relative file."""
        return bool(self.config.syntaxes.covering(rel))

    def check(self, paths: tuple[Path, ...] = (), strict: bool = True) -> Report:
        """Check the files below the given targets, the whole repository without a target.

        When ``strict``, a named target holding no file read by a syntax raises a
        :class:`~anagraphe_read._core.files.TargetError`.
        """
        files = select(self.root, paths, self.config.exemptions, self.covers, strict)
        issues = [issue for rel in files for issue in self.check_file(rel)]
        issues.extend(self.check_schemas())
        return Report(len(files), tuple(issues))

    def check_schemas(self) -> list[Issue]:
        """Return the issues of the invalid marks ``x-path`` of the schemas of the records, whose
        fields the syntax ``record-path`` therefore leaves unread."""
        return [
            Issue(problem.rel, None, problem.kind, problem.detail, locus=problem.pointer)
            for problem in self.config.syntaxes.schema_problems()
        ]

    def check_file(self, rel: str) -> list[Issue]:
        """Return the issues of the references written in one file, then those of its prose."""
        text = self.read(self.root / rel)
        regions = self._regions(rel, text)
        issues: list[Issue] = []
        for syntax in self.config.syntaxes.covering(rel):
            try:
                found = list(references_of(rel, text, [syntax], regions))
            except ExtractionError as error:
                issues.append(Issue(rel, None, UNREADABLE, str(error)))
                continue
            for item in found:
                issues.extend(self.check_reference(item.reference, item))
        issues.extend(self.check_prose(rel, text))
        return issues

    def check_prose(self, rel: str, text: str) -> list[Issue]:
        """Return the issues of the prose of a Markdown file, one per passage breaking a rule.

        The passage locates its issue at its line, and separates two issues of one kind in one
        file as their discriminator.
        """
        if not self.prose_rules or not rel.endswith(MARKDOWN_SUFFIX):
            return []
        masked = prose(text)
        return [
            Issue(
                rel,
                text.count("\n", 0, passage.start) + 1,
                rule.kind,
                f"{passage.text}: {passage.breach.detail}",
                blocking=passage.breach.blocking,
                discriminator=passage.text,
            )
            for rule in self.prose_rules
            for passage in rule.check(text, masked)
        ]

    def check_reference(self, reference: Reference, found: Found | None = None) -> list[Issue]:
        """Return the issues of one reference, one per rule that it breaks.

        A reference naming no file, or carrying a URL scheme, is no pointer when its syntax is not
        strict for its file, so it raises no issue.
        """
        target = Target.parse(reference.raw, decode=reference.encoded)
        syntax = found.syntax if found is not None else reference.format
        convention = self.config.conventions.of_reference(reference, syntax)
        default = found.reports_unresolved if found is not None else True
        strict = default if convention.strict is None else syntax in convention.strict
        resolution = None
        if not target.scheme:
            if reference.format == WIKILINK or SHORTEST in convention.styles:
                self._index()
            resolution = self.resolver.resolve(reference, target, convention.styles)
        # A syntax that is not strict yields a pointer only where its target names a file of the
        # repository, since its candidates may be examples, commands or mentions of other projects.
        if not strict and (resolution is None or not resolution.resolved):
            return []
        subject = Subject(reference, target, resolution, convention)
        return [
            Issue(
                reference.holder,
                reference.line,
                rule.kind,
                f"{reference.raw}: {breach.detail}",
                blocking=breach.blocking,
                locus=link(reference.raw),
            )
            for rule in self.rules
            if (breach := rule.check(subject, self.context)) is not None
        ]

    def _regions(self, rel: str, text: str) -> list[tuple[int, int]]:
        """Return the spans of a file where its declared source writes its metadata."""
        return self.metadata.region(rel, text)
