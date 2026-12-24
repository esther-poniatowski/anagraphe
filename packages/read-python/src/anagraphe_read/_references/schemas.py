"""
The fields of a record whose values are paths to files, as the schema of its contract marks them by
``x-path``.

The keyword ``x-path`` sits on the schema node of a string field: on the node of a property, on the
``items`` of an array of strings, or on a definition that a ``$ref`` reaches. Its value is one path
style of the conventions, from which every value of the field resolves: ``relative``, ``root``,
``absolute``, ``shortest``, ``document``, or a mapping ``{base: folder}``. The marks are read by the
walk of :mod:`anagraphe_read._core.schemas`, so the key path of a field grows through
``properties``, ``items`` and ``additionalProperties``, and the walk enters the compositions and
every ``$ref``. A mark naming no style, a mark at the root of a schema, and a mark under another
applicator, where a field has no key path, are invalid: they are recorded, and their field is not
read.

Examples
--------
>>> import tempfile
>>> root = Path(tempfile.mkdtemp())
>>> _ = (root / "registry.yml").write_text(
...     "_schema: kleisis:schema-registry@2\\nschemas:\\n  test:note@1: note.schema.yml\\n"
... )
>>> _ = (root / "note.schema.yml").write_text(
...     "properties:\\n"
...     "  source: {type: string, x-path: root}\\n"
...     "  figures: {type: array, items: {type: string, x-path: {base: figures}}}\\n"
...     "  draft: {type: string, x-path: nearest}\\n"
... )
>>> paths = SchemaPaths(root, RecordSchemas(root / "registry.yml"))
>>> [(len(item.path), [str(style) for style in item.styles]) for item in paths.fields("test:note@1")]
[(1, ['root']), (2, ['base figures'])]
>>> [(problem.pointer, problem.kind) for problem in paths.problems]
[('/properties/draft/x-path', 'invalid-path-declaration')]
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.issues import pointer
from anagraphe_read._core.schemas import (
    RecordSchemas,
    SchemaNode,
    SchemaProblem,
    SchemaReader,
    Step,
)
from anagraphe_read._references.conventions import parse_style
from anagraphe_read._references.model import Style

#: The keyword marking a field whose values are paths to files of the repository.
KEYWORD = "x-path"
#: A mark ``x-path`` naming no path style, or sitting where a field has no key path.
INVALID_PATH_DECLARATION = "invalid-path-declaration"


@dataclass(frozen=True)
class PathField:
    """A field of a record whose string values are paths, and the path styles they admit."""

    path: tuple[Step, ...]
    #: The styles named by the marks reaching the field, in the order of the walk.
    styles: tuple[Style, ...]


@dataclass
class SchemaPaths:
    """The path fields of each contract of a registry, read from its schemas once.

    The invalid marks met are recorded under :attr:`problems`, each once. The defects of the
    schemas themselves, an unreadable schema or an unresolved ``$ref``, belong to the checks that
    own the registry, so they are not repeated here.
    """

    root: Path
    records: RecordSchemas
    reader: SchemaReader = field(init=False)
    problems: list[SchemaProblem] = field(default_factory=list, init=False)
    _fields: dict[str, tuple[PathField, ...]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        self.reader = SchemaReader(self.root, self.records.registry)

    @property
    def binding(self) -> str:
        """Return the key of a record naming its contract."""
        return self.records.binding

    def contracts(self) -> tuple[str, ...]:
        """Return the contracts of the registry, in sorted order."""
        return self.reader.contracts()

    def fields(self, contract: str) -> tuple[PathField, ...] | None:
        """Return the path fields of the records of a contract, in the order of the schema; None
        when the registry holds no such contract."""
        if contract not in self.reader.contracts():
            return None
        if contract not in self._fields:
            found: dict[tuple[Step, ...], list[Style]] = {}
            start = self.reader.root_of(contract)
            for node in self.reader.walk(start) if start is not None else ():
                if KEYWORD in node.value:
                    marked = self._mark(node)
                    if marked is not None:
                        assert node.path is not None
                        styles = found.setdefault(node.path, [])
                        if marked not in styles:
                            styles.append(marked)
            self._fields[contract] = tuple(
                PathField(path, tuple(styles)) for path, styles in found.items()
            )
        return self._fields[contract]

    def read_all(self) -> list[SchemaProblem]:
        """Read the path fields of every contract of the registry, and return the invalid marks."""
        for contract in self.contracts():
            self.fields(contract)
        return self.problems

    def _mark(self, node: SchemaNode) -> Style | None:
        """Return the style of a valid mark, None after recording why the mark is invalid."""
        value: Any = node.value[KEYWORD]
        at = node.at + pointer(KEYWORD)
        detail: str | None = None
        if node.path is None:
            detail = f"{KEYWORD} sits under {node.under}, where a field has no key path"
        elif not node.path:
            detail = f"{KEYWORD} marks the root of a schema, not a field"
        else:
            try:
                return parse_style(value, KEYWORD)
            except ConfigurationError as error:
                detail = f"{error}, not {value!r}"
        problem = SchemaProblem(INVALID_PATH_DECLARATION, node.rel, at, detail)
        if problem not in self.problems:
            self.problems.append(problem)
        return None
