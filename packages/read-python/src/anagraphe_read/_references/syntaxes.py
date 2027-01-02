"""
The syntaxes in which the pointers of a repository are written, declared as one registry.

A syntax finds the candidate pointers of one notation in the text of a file. Five syntaxes are
built in:

- ``markdown``, the links and embeds ``[text](path)``;
- ``wikilink``, the links and embeds ``[[path#^anchor|alias]]``, which may omit the suffix ``.md``;
- ``code``, a path written alone in a code span, such as ``notes/a.md`` between backticks;
- ``latex``, the targets of ``\\input``, ``\\include``, ``\\subfile``, ``\\includegraphics``,
  ``\\includepdf``, ``\\lstinputlisting`` and ``\\addbibresource``, which may omit their suffix;
- ``record-path``, the string values of the fields that the schema of a record marks by ``x-path``,
  in the frontmatter of a note or in a YAML, JSON or TOML document, each resolved under the path
  style that the mark names. The syntax reads the records whose binding key names a contract of the
  schema registry, and no file when the configuration declares no registry.

A repository declares further syntaxes by name under ``references.syntaxes``: a ``pattern`` syntax
finds its targets by a regular expression with a group ``target``, and a ``keys`` syntax reads the
values of keys of a YAML, JSON or TOML document. A built-in syntax may be redefined: its condition
``when``, the suffixes it may ``omit``, whether a target naming no file is reported (``unresolved``),
and whether it is ``enabled``.

The three syntaxes of Markdown read the regions of Merismos, the span library: the link
destinations and the code spans of a file, each with its exact offset. A link inside a code block,
a code span or mathematics is therefore an example, found by no syntax.

A candidate naming a file is a pointer. A candidate naming no file is reported as broken only when
its syntax reports unresolved targets, since a code span or a string of code may hold a path that is
an example, a command or no path at all.
"""

from __future__ import annotations

import bisect
import re
import tomllib
from dataclasses import dataclass, field, replace
from typing import Any, Callable, Iterator, Mapping, Protocol

import yaml

from anagraphe_read._core.conditions import Condition, parse_condition
from anagraphe_read._core.configuration import (
    ConfigurationError,
    known_keys,
    mapping,
    strings_in_order,
)
from anagraphe_read._core.json_text import load_json
from anagraphe_read._core.schemas import (
    Items,
    Property,
    SchemaProblem,
    Step,
    parse_document,
    values_at,
)

from anagraphe_read._core.links import VALUE_LINK, VALUE_WIKILINK
from anagraphe_read._core.regions import CODE_KIND, markdown_regions
from anagraphe_read._core.yaml_text import compose_all_yaml, compose_yaml
from anagraphe_read._references.model import (
    CODE,
    LATEX,
    MARKDOWN,
    RECORD_PATH,
    WIKILINK as WIKILINK_NAME,
    Form,
    Reference,
    Region,
    Style,
)
from anagraphe_read._references.schemas import SchemaPaths

#: The name of each link syntax of Merismos among the syntaxes of Anagraphe.
LINK_SYNTAXES = {"markdown": MARKDOWN, "wiki": WIKILINK_NAME}
#: A path written alone: segments of path characters, each closing on no period.
SEGMENT = r"[\w~@+%-](?:[\w.~@+%-]*[\w~@+%-])?"
PATH_TOKEN = re.compile(rf"(?:\.{{1,2}}/)*{SEGMENT}(?:/{SEGMENT})*/?(?:#[\w^%-]+)?")
#: A bare path in any text, opening on no character of a path or of a URL, with an optional
#: fragment. Each segment closes on no period, so that a path closing a sentence leaves its period
#: out. The move rewrites these paths, and the mentions of a file report them.
BARE_PATH = re.compile(
    rf"(?<![\w./~:%@+\\-])(?P<path>(?:\.{{1,2}}/)*{SEGMENT}(?:/{SEGMENT})*/?)"
    r"(?P<fragment>#[\w^%-]+)?"
)
#: The commands of LaTeX naming a file, capturing a target written without a macro.
LATEX_COMMANDS = (
    r"\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)"
    r"(?:\[[^\]]*\])?\{(?P<target>[^{}\\#\n]+)\}"
)
#: The suffixes that a LaTeX command may omit.
LATEX_SUFFIXES = (".tex", ".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg", ".bib")
#: The keys of a syntax; a built-in syntax admits only the keys that redefine it.
SYNTAX_KEYS = frozenset(
    {"when", "pattern", "keys", "form", "omit", "unresolved", "comment", "enabled"}
)
BUILT_IN_KEYS = frozenset({"when", "omit", "unresolved", "enabled"})
#: The resolved tag of a YAML string scalar.
STRING_TAG = "tag:yaml.org,2002:str"
#: The types of the records whose fields ``x-path`` marks: a note, read through its frontmatter, and
#: a YAML, JSON or TOML document.
RECORD_TYPES = frozenset({"md", "yml", "yaml", "json", "toml"})
#: The suffix of a note, whose fields are written in its frontmatter.
NOTE_SUFFIX = ".md"


class ExtractionError(ValueError):
    """Report a file whose syntax prevents the extraction of its references."""


@dataclass(frozen=True)
class Candidate:
    """One candidate pointer: its offset, its raw target, and the syntax of a link held by a field."""

    start: int
    raw: str
    exact: bool = True
    #: The link syntax of a value of a field, ``markdown`` or ``wikilink``, None for the syntax itself.
    link: str | None = None
    #: The path styles that the schema of the record fixes for the field, empty for the conventions.
    styles: tuple[Style, ...] = ()


def shaped(token: str) -> bool:
    """Whether a token can be a path: it holds a slash, or names a file with a suffix.

    A suffix names a format, so it holds a letter: a number such as ``1.5``, which a drawing may
    repeat millions of times, names no file.

    Examples
    --------
    >>> [shaped(token) for token in ("folder", "a.md", "folder/", "m/a.md", "data.h5")]
    [False, True, True, True, True]
    >>> [shaped(token) for token in ("1.5", "2.0.1", "1.5-2.5", "m/1.5")]
    [False, False, False, True]
    """
    if "/" in token:
        return True
    stem, dot, suffix = token.strip(".").rpartition(".")
    return bool(dot and stem) and any(char.isalpha() for char in suffix)


def blank(match: re.Match[str]) -> str:
    """Return spaces as long as a match, so that the columns of its line are kept."""
    return " " * len(match.group(0))


class Syntax(Protocol):
    """One notation of pointers: where it applies, and how it finds its candidates."""

    name: str
    condition: Condition
    #: The suffixes that a target may omit.
    omit: tuple[str, ...]
    #: Whether a target naming no file is reported, by default.
    reports_unresolved: bool
    #: Whether a target is percent-encoded.
    encoded: bool
    enabled: bool

    def find(self, text: str) -> Iterator[Candidate]:
        """Yield the candidate pointers of a text, in the order of the text."""
        raise NotImplementedError


@dataclass(frozen=True)
class MarkdownLinks:
    """The links and embeds ``[text](path)``, read from the link destinations of Merismos."""

    name: str = MARKDOWN
    condition: Condition = Condition(types=frozenset({"md"}))
    omit: tuple[str, ...] = ()
    reports_unresolved: bool = True
    encoded: bool = True
    enabled: bool = True

    def find(self, text: str) -> Iterator[Candidate]:
        # Merismos opens a destination only where "(" follows the closing bracket of the text, so a
        # text without "](" holds no link, and its segmentation is skipped.
        if "](" not in text:
            return
        for region in markdown_regions(text):
            if LINK_SYNTAXES.get(region.link or "") == self.name and region.text:
                yield Candidate(region.start, region.text)


@dataclass(frozen=True)
class WikiLinks:
    """The links and embeds ``[[path#^anchor|alias]]``, read from the link destinations of Merismos."""

    name: str = WIKILINK_NAME
    condition: Condition = Condition(types=frozenset({"md"}))
    omit: tuple[str, ...] = (".md",)
    reports_unresolved: bool = True
    encoded: bool = False
    enabled: bool = True

    def find(self, text: str) -> Iterator[Candidate]:
        # Merismos opens a wikilink, or its embed, only at "[[", so a text without it holds none.
        if "[[" not in text:
            return
        for region in markdown_regions(text):
            if LINK_SYNTAXES.get(region.link or "") == self.name and region.text:
                yield Candidate(region.start, region.text)


@dataclass(frozen=True)
class CodePaths:
    """A path written alone in a code span, such as ``notes/a.md`` between backticks."""

    name: str = CODE
    condition: Condition = Condition(types=frozenset({"md"}))
    omit: tuple[str, ...] = ()
    reports_unresolved: bool = False
    encoded: bool = False
    enabled: bool = True

    def find(self, text: str) -> Iterator[Candidate]:
        for region in markdown_regions(text):
            if region.kind != CODE_KIND:
                continue
            token = region.text.strip()
            if PATH_TOKEN.fullmatch(token) and shaped(token.split("#")[0]):
                yield Candidate(region.start + region.text.index(token), token)


@dataclass(frozen=True)
class PatternSyntax:
    """Targets found by a regular expression with a group ``target``, outside comments."""

    name: str
    condition: Condition
    pattern: re.Pattern[str]
    omit: tuple[str, ...] = ()
    reports_unresolved: bool = True
    encoded: bool = False
    #: A marker opening a comment to the end of its line, whose targets are not read.
    comment: str | None = None
    enabled: bool = True

    def find(self, text: str) -> Iterator[Candidate]:
        if self.comment:
            marker = re.compile(rf"(?<!\\){re.escape(self.comment)}[^\n]*")
            text = marker.sub(blank, text)
        for match in re.finditer(self.pattern, text):
            target = match["target"].strip()
            if target:
                yield Candidate(match.start("target") + match["target"].index(target), target)


@dataclass(frozen=True)
class FieldSyntax:
    """The values of declared keys of a YAML, JSON or TOML document, at any depth."""

    name: str
    condition: Condition
    keys: frozenset[str]
    form: Form = Form.PATH
    omit: tuple[str, ...] = ()
    reports_unresolved: bool = True
    encoded: bool = False
    enabled: bool = True

    def find(self, text: str) -> Iterator[Candidate]:
        raise NotImplementedError("a field syntax reads a document; call find_in")

    def find_in(self, rel: str, text: str) -> Iterator[Candidate]:
        """Yield the candidates of the declared keys of a document, read by the suffix of its file."""
        if rel.endswith((".json", ".toml")):
            yield from self._plain(rel, text)
            return
        try:
            documents = list(compose_all_yaml(text))
        except yaml.YAMLError as error:
            raise ExtractionError(f"cannot parse the record: {error}") from error
        for document in documents:
            if document is not None:
                yield from self._walk(text, document)

    def _walk(self, text: str, node: yaml.Node) -> Iterator[Candidate]:
        """Yield the candidates of the declared keys below one node, in the order of the text."""
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode) and key.value in self.keys:
                    scalars = value.value if isinstance(value, yaml.SequenceNode) else [value]
                    for scalar in scalars:
                        if isinstance(scalar, yaml.ScalarNode) and scalar.tag == STRING_TAG:
                            yield from self._located(
                                text, scalar.value, scalar.start_mark.index, scalar.end_mark.index
                            )
                else:
                    yield from self._walk(text, value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                yield from self._walk(text, item)

    def _plain(self, rel: str, text: str) -> Iterator[Candidate]:
        """Yield the candidates of a JSON or TOML document, each value located by its text."""
        try:
            document = load_json(text) if rel.endswith(".json") else tomllib.loads(text)
        except ValueError as error:
            raise ExtractionError(f"cannot parse the document: {error}") from error
        position = 0
        for value in self._values(document):
            found = text.find(value, position)
            if found == -1:
                continue
            position = found + len(value)
            yield from self._located(text, value, found, found + len(value))

    def _values(self, node: Any) -> Iterator[str]:
        """Yield the string values of the declared keys of a parsed document, in document order."""
        if isinstance(node, dict):
            for key, value in node.items():
                if key in self.keys:
                    for item in value if isinstance(value, list) else [value]:
                        if isinstance(item, str):
                            yield item
                else:
                    yield from self._values(value)
        elif isinstance(node, list):
            for item in node:
                yield from self._values(item)

    def _located(self, text: str, value: str, start: int, end: int) -> Iterator[Candidate]:
        """Yield the candidate of one value, located at the characters spelling its target."""
        yield from locate(text, value, start, end, self.form)


def locate(
    text: str, value: str, start: int, end: int, form: Form = Form.PATH
) -> Iterator[Candidate]:
    """Yield the candidate of one value of a field, written between two offsets of a text, located at
    the characters spelling its target; an empty value, and a value of the form ``link`` holding no
    link, yield none.

    Examples
    --------
    >>> text = "source: 'notes/a.md'\\n"
    >>> list(locate(text, "notes/a.md", 8, 20))
    [Candidate(start=9, raw='notes/a.md', exact=True, link=None, styles=())]
    """
    link: str | None = None
    raw = value
    if form is Form.LINK:
        markdown, wiki = VALUE_LINK.match(value), VALUE_WIKILINK.match(value)
        if markdown:
            raw, link = markdown.group(1), MARKDOWN
        elif wiki:
            raw, link = wiki.group(1), WIKILINK_NAME
        else:
            return
    if not raw:
        return
    prefix = {MARKDOWN: "(", WIKILINK_NAME: "[["}.get(link or "", "")
    found = text.find(prefix + raw, start, end)
    if found == -1:
        yield Candidate(start, raw, exact=False, link=link)
    else:
        yield Candidate(found + len(prefix), raw, link=link)


def _composed_nodes(node: yaml.Node, path: tuple[Step, ...]) -> Iterator[yaml.Node]:
    """Yield the nodes of a composed YAML document at a key path, in the order of the text."""
    if not path:
        yield node
        return
    step, rest = path[0], path[1:]
    if isinstance(step, Items):
        if isinstance(node, yaml.SequenceNode):
            for item in node.value[step.start :]:
                yield from _composed_nodes(item, rest)
    elif isinstance(node, yaml.MappingNode):
        for key, value in node.value:
            name = key.value if isinstance(key, yaml.ScalarNode) else None
            if (name == step.name) if isinstance(step, Property) else name not in step.declared:
                yield from _composed_nodes(value, rest)


@dataclass(frozen=True)
class RecordPaths:
    """The string values of the fields that the schema of a record marks by ``x-path``.

    A record names its contract under the binding key at the top level of its fields, in the
    frontmatter of a note or at the top level of a document. A value is a bare path, with an
    optional fragment, and resolves under the styles of its mark instead of the path styles of the
    conventions. A record that cannot be parsed, or names no contract of the registry, yields no
    candidate, since the check of the targets reports it.
    """

    name: str = RECORD_PATH
    condition: Condition = Condition(types=RECORD_TYPES)
    omit: tuple[str, ...] = ()
    reports_unresolved: bool = True
    encoded: bool = False
    enabled: bool = True
    #: The path fields of the contracts of the schema registry; None without a registry.
    schemas: SchemaPaths | None = field(default=None, compare=False)

    def find(self, text: str) -> Iterator[Candidate]:
        raise NotImplementedError("a syntax of the records reads a record; call find_in")

    def find_in(self, rel: str, text: str) -> Iterator[Candidate]:
        """Yield the candidates of the marked fields of a record, in the order of its text."""
        if self.schemas is None:
            return
        found = (
            self._plain(rel, text) if rel.endswith((".json", ".toml")) else self._yaml(rel, text)
        )
        yield from sorted(found, key=lambda candidate: candidate.start)

    def _yaml(self, rel: str, text: str) -> list[Candidate]:
        """Return the candidates of a note or a YAML document, each located by its node."""
        assert self.schemas is not None
        offset, source = 0, text
        if rel.endswith(NOTE_SUFFIX):
            end = text.find("\n---", 4) if text.startswith("---\n") else -1
            if end == -1:
                return []
            offset, source = 4, text[4:end]
        try:
            root = compose_yaml(source)
        except yaml.YAMLError:
            return []
        if not isinstance(root, yaml.MappingNode):
            return []
        contract = next(
            (
                value.value
                for key, value in root.value
                if isinstance(key, yaml.ScalarNode)
                and key.value == self.schemas.binding
                and isinstance(value, yaml.ScalarNode)
                and value.tag == STRING_TAG
            ),
            None,
        )
        found: list[Candidate] = []
        for path_field in (self.schemas.fields(contract) or ()) if contract else ():
            for node in _composed_nodes(root, path_field.path):
                if isinstance(node, yaml.ScalarNode) and node.tag == STRING_TAG:
                    start, end = offset + node.start_mark.index, offset + node.end_mark.index
                    found.extend(
                        replace(candidate, styles=path_field.styles)
                        for candidate in locate(text, node.value, start, end)
                    )
        return found

    def _plain(self, rel: str, text: str) -> list[Candidate]:
        """Return the candidates of a JSON or TOML document, each value located by its text; a value
        that the text does not spell is located at the start of the document, inexactly."""
        assert self.schemas is not None
        try:
            data = parse_document(rel, text)
        except ValueError:
            return []
        contract = data.get(self.schemas.binding) if isinstance(data, Mapping) else None
        found: list[Candidate] = []
        cursor: dict[str, int] = {}
        for path_field in (
            (self.schemas.fields(contract) or ()) if isinstance(contract, str) else ()
        ):
            for _, value in values_at(data, path_field.path):
                if not isinstance(value, str) or not value:
                    continue
                at = text.find(value, cursor.get(value, 0))
                if at == -1:
                    found.append(Candidate(0, value, exact=False, styles=path_field.styles))
                else:
                    cursor[value] = at + len(value)
                    found.append(Candidate(at, value, styles=path_field.styles))
        return found


#: The built-in syntaxes, by name.
BUILT_IN: dict[str, Any] = {
    MARKDOWN: MarkdownLinks(),
    WIKILINK_NAME: WikiLinks(),
    CODE: CodePaths(),
    LATEX: PatternSyntax(
        LATEX,
        Condition(types=frozenset({"tex", "sty", "cls"})),
        re.compile(LATEX_COMMANDS),
        LATEX_SUFFIXES,
        comment="%",
    ),
    RECORD_PATH: RecordPaths(),
}


@dataclass(frozen=True)
class Syntaxes:
    """The enabled syntaxes of a repository, built-in and declared, in their order."""

    items: tuple[Any, ...] = tuple(BUILT_IN.values())
    metadata: Callable[[str], Mapping[str, Any]] | None = field(default=None, compare=False)

    def covering(self, rel: str) -> list[Any]:
        """Return the enabled syntaxes whose condition holds for a file, a syntax of the records
        only with a schema registry."""
        return [
            syntax
            for syntax in self.items
            if _reads(syntax) and syntax.condition.holds(rel, self.metadata)
        ]

    def schema_problems(self) -> list[SchemaProblem]:
        """Return the invalid marks ``x-path`` of the schemas that an enabled syntax of the records
        reads, every contract of its registry read."""
        problems: list[SchemaProblem] = []
        for syntax in self.items:
            if isinstance(syntax, RecordPaths) and syntax.enabled and syntax.schemas is not None:
                problems.extend(syntax.schemas.read_all())
        return problems

    def names(self) -> tuple[str, ...]:
        """Return the names of every syntax, enabled or not."""
        return tuple(syntax.name for syntax in self.items)

    def strict(self) -> frozenset[str]:
        """Return the names of the syntaxes reporting a target that names no file, by default."""
        return frozenset(syntax.name for syntax in self.items if syntax.reports_unresolved)


def _reads(syntax: Any) -> bool:
    """Whether a syntax reads files: it is enabled, and a syntax of the records has a registry."""
    return bool(syntax.enabled) and not (isinstance(syntax, RecordPaths) and syntax.schemas is None)


def _unresolved(value: Any, default: bool, field_name: str) -> bool:
    """Parse whether a syntax reports a target naming no file: ``report`` or ``ignore``."""
    if value is None:
        return default
    if value not in ("report", "ignore"):
        raise ConfigurationError(f"{field_name} must be report or ignore")
    return bool(value == "report")


def _enabled(value: Any, field_name: str) -> bool:
    """Parse whether a syntax is enabled."""
    if value is None:
        return True
    if not isinstance(value, bool):
        raise ConfigurationError(f"{field_name} must be a boolean")
    return value


def _declared(name: str, raw: Mapping[str, Any], field_name: str) -> Any:
    """Parse a syntax declared by the repository, a pattern or a set of keys."""
    known_keys(raw, SYNTAX_KEYS, field_name)
    if ("pattern" in raw) == ("keys" in raw):
        raise ConfigurationError(f"{field_name} must declare exactly one of pattern and keys")
    condition, _ = parse_condition(raw.get("when"), f"{field_name}.when")
    omit = strings_in_order(raw.get("omit"), f"{field_name}.omit")
    unresolved = _unresolved(raw.get("unresolved"), True, f"{field_name}.unresolved")
    enabled = _enabled(raw.get("enabled"), f"{field_name}.enabled")
    if "pattern" in raw:
        try:
            pattern = re.compile(str(raw["pattern"]))
        except re.error as error:
            raise ConfigurationError(f"{field_name}.pattern is invalid: {error}") from error
        if "target" not in pattern.groupindex:
            raise ConfigurationError(f"{field_name}.pattern must capture a group named target")
        comment = raw.get("comment")
        if comment is not None and (not isinstance(comment, str) or not comment):
            raise ConfigurationError(f"{field_name}.comment must be a comment marker, such as #")
        return PatternSyntax(name, condition, pattern, omit, unresolved, False, comment, enabled)
    keys = frozenset(strings_in_order(raw.get("keys"), f"{field_name}.keys"))
    if not keys:
        raise ConfigurationError(f"{field_name}.keys must name at least one key")
    form_value = raw.get("form", Form.PATH.value)
    if form_value not in (Form.PATH.value, Form.LINK.value):
        raise ConfigurationError(f"{field_name}.form must be path or link")
    return FieldSyntax(name, condition, keys, Form(form_value), omit, unresolved, False, enabled)


def parse_syntaxes(
    value: Any,
    field_name: str,
    metadata: Callable[[str], Mapping[str, Any]] | None = None,
    schemas: SchemaPaths | None = None,
) -> Syntaxes:
    """Parse the syntaxes: redefinitions of the built-in ones, and new ones by name.

    ``schemas`` reads the path fields of the contracts of the schema registry, for the syntax
    ``record-path``, which reads no file without them.
    """
    raw = mapping(value, field_name)
    items: dict[str, Any] = dict(BUILT_IN)
    for name, entry in raw.items():
        item = f"{field_name}.{name}"
        definition = mapping(entry, item)
        if name in BUILT_IN:
            known_keys(definition, BUILT_IN_KEYS, item)
            base = BUILT_IN[name]
            condition = (
                parse_condition(definition["when"], f"{item}.when")[0]
                if "when" in definition
                else base.condition
            )
            omit = (
                strings_in_order(definition["omit"], f"{item}.omit")
                if "omit" in definition
                else base.omit
            )
            items[name] = type(base)(
                **{
                    **{key: getattr(base, key) for key in base.__dataclass_fields__},
                    "condition": condition,
                    "omit": omit,
                    "reports_unresolved": _unresolved(
                        definition.get("unresolved"), base.reports_unresolved, f"{item}.unresolved"
                    ),
                    "enabled": _enabled(definition.get("enabled"), f"{item}.enabled"),
                }
            )
        else:
            items[str(name)] = _declared(str(name), definition, item)
    if schemas is not None:
        items[RECORD_PATH] = replace(items[RECORD_PATH], schemas=schemas)
    return Syntaxes(tuple(items.values()), metadata)


@dataclass(frozen=True)
class Found:
    """One reference, the syntax that found it, and whether that syntax reports it by default."""

    reference: Reference
    syntax: str
    reports_unresolved: bool


def references_of(
    rel: str, text: str, syntaxes: list[Any], regions: list[tuple[int, int]]
) -> Iterator[Found]:
    """Yield the references of a file found by its syntaxes, each in its region.

    A value of a field written as a link takes the syntax of the link, for its convention and its
    encoding, and the strictness of its field.
    """
    starts = [0, *(index + 1 for index, char in enumerate(text) if char == "\n")]
    for syntax in syntaxes:
        candidates: Iterator[Candidate] = (
            syntax.find_in(rel, text)
            if isinstance(syntax, (FieldSyntax, RecordPaths))
            else syntax.find(text)
        )
        for candidate in candidates:
            number = bisect.bisect_right(starts, candidate.start)
            region = (
                Region.METADATA
                if any(start <= candidate.start < end for start, end in regions)
                else Region.CONTENT
            )
            fmt = candidate.link or syntax.name
            yield Found(
                Reference(
                    rel,
                    number,
                    candidate.start - starts[number - 1] + 1,
                    candidate.raw,
                    region,
                    fmt,
                    encoded=fmt == MARKDOWN,
                    exact=candidate.exact,
                    omit=(".md",) if candidate.link == WIKILINK_NAME else syntax.omit,
                    styles=candidate.styles,
                ),
                syntax.name,
                syntax.reports_unresolved,
            )
