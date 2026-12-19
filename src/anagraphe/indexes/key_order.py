"""
The order of the keys of a frontmatter, compared with the order of the metadata schema.

When the section ``indexes`` sets ``ordered_metadata``, the metadata schema fixes the order of the
keys: the keys that the ``properties`` of its root name stand in the frontmatter in the order of
those properties. Any other key, such as a key declared under a branch selected by the role, stands
anywhere, since two branches may list their keys in incompatible orders.

The check reads the frontmatter of every Markdown note and of every other file whose declared source
is ``frontmatter``, whether or not an index lists the file. It leaves out a structured document,
whose top level also holds the keys of its content, which the metadata schema does not declare.
JSON Schema cannot state the order of the keys of a mapping, so no validator can replace the check.
A frontmatter that cannot be parsed declares no key here, since other checks report it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from anagraphe_read._core.exclusions import Exemptions
from anagraphe_read._core.files import select
from anagraphe_read._core.issues import Issue
from anagraphe_read._core.metadata import MetadataReader, SourceKind


def reordered(keys: Iterable[str], order: tuple[str, ...]) -> tuple[list[str], list[str]] | None:
    """Return the keys of ``order`` as a frontmatter writes them and as the order sorts them, None
    when both agree.

    Examples
    --------
    >>> reordered(["role", "note", "tags", "index"], ("role", "index", "tags"))
    (['role', 'tags', 'index'], ['role', 'index', 'tags'])
    >>> reordered(["role", "tags", "note"], ("role", "index", "tags")) is None
    True
    """
    written = [key for key in keys if key in order]
    expected = sorted(written, key=order.index)
    return None if written == expected else (written, expected)


def ordered_files(
    root: Path, paths: tuple[Path, ...], exemptions: Exemptions, metadata: MetadataReader
) -> list[str]:
    """Return the files below the given targets whose metadata source is a frontmatter, those of the
    whole repository without a target."""
    return select(
        root,
        paths,
        exemptions,
        lambda rel: metadata.source_of(rel).kind is SourceKind.FRONTMATTER,
        strict=False,
    )


def check_order(
    files: Iterable[str], metadata: MetadataReader, order: tuple[str, ...]
) -> list[Issue]:
    """Return one issue for each file whose frontmatter breaks the order."""
    issues: list[Issue] = []
    for rel in files:
        found = reordered(metadata(rel), order)
        if found is not None:
            written, expected = found
            issues.append(
                Issue(
                    rel,
                    None,
                    "unordered-keys",
                    f"keys out of the order of the metadata schema: {', '.join(written)}; "
                    f"expected {', '.join(expected)}",
                )
            )
    return issues
