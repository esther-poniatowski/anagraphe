"""The service of the indexes: render the selected indexes, then report or write their regions, and
check the order of the keys of each frontmatter when the configuration fixes it."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from anagraphe_read._core.files import TargetError
from anagraphe_read._core.git_state import committed_files
from anagraphe_read._core.issues import Issue, Report
from anagraphe_read._core.metadata import MetadataReader

from anagraphe.core.writes import write_atomically
from anagraphe.indexes.configuration import IndexConfig
from anagraphe.indexes.fields import FieldRules
from anagraphe.indexes.generator import IndexGenerator, Settings
from anagraphe.indexes.key_order import check_order, ordered_files
from anagraphe.indexes.types import IndexTypes

Mode = Literal["check", "write"]


@dataclass(frozen=True)
class RunResult(Report):
    """Outcome of processing all selected indexes, with the indexes whose regions changed."""

    changed: tuple[str, ...] = ()
    #: The number of files whose order of keys was checked.
    ordered: int = 0


def _indexes(
    root: Path,
    paths: tuple[Path, ...],
    settings: Settings,
    strict: bool = True,
    ordered: tuple[str, ...] = (),
) -> list[Path]:
    """Resolve command targets to distinct index files.

    When ``strict``, a named target raises a :class:`TargetError` when it resolves to no index and
    holds none of the ``ordered`` files, whose order of keys the command checks. The check of every
    section passes ``strict=False``, since such a target may hold only references.
    """
    indexes: list[Path] = []
    explicit = bool(paths)
    for given in paths or (root,):
        target = given if given.is_absolute() else root / given
        target = target.resolve()
        if explicit and not target.exists():
            raise TargetError(f"target does not exist: {given}")
        if target.is_dir():
            found = sorted(target.rglob(settings.entry_point))
        else:
            index = (
                target
                if target.name == settings.entry_point
                else target.parent / settings.entry_point
            )
            found = [index] if index.is_file() else []
        read = found or any((root / rel).is_relative_to(target) for rel in ordered)
        if explicit and strict and not read:
            raise TargetError(f"target resolves to no {settings.entry_point}: {given}")
        for index in found:
            relative = index.relative_to(root)
            if not settings.is_exempt(relative) and index not in indexes:
                indexes.append(index)
    return indexes


def run(
    root: Path,
    config: IndexConfig,
    mode: Mode,
    paths: tuple[Path, ...] = (),
    strict: bool = True,
) -> RunResult:
    """Render selected indexes and either report or commit their managed blocks.

    The check also compares the keys of each frontmatter below the targets with the order that the
    configuration fixes. The write leaves that order aside, since it changes no frontmatter.

    When ``strict``, a named target resolving to no index raises a :class:`TargetError`, unless the
    check reads the order of the keys of a file below the targets.
    """
    root = root.resolve()
    settings = Settings(
        entry_point=config.entry_point,
        unlisted_roles=config.unlisted_roles,
        is_exempt=config.exemptions.contains,
        types=IndexTypes(config.reading.schemas, config.reading.placement),
        generated_areas=config.generated_areas,
        is_member=config.is_member,
        keys=config.field_keys,
        closure=config.closure,
        control_files=config.control_files,
    )
    metadata = config.metadata if config.metadata is not None else MetadataReader(root)
    ordered = (
        tuple(ordered_files(root, paths, config.exemptions, metadata))
        if mode == "check" and config.key_order
        else ()
    )
    indexes = _indexes(root, paths, settings, strict, ordered)
    if config.inspect_git:
        committed = committed_files(root)
        if committed is not None:
            settings = dataclasses.replace(
                settings,
                new_indexes=frozenset(
                    index.relative_to(root).as_posix()
                    for index in indexes
                    if index.relative_to(root).as_posix() not in committed
                ),
            )
    generator = IndexGenerator(
        root,
        settings,
        FieldRules(config.value_sets.values, config.value_sets.relations, config.archived_statuses),
        config.task_states,
        lambda folder: config.sequence_for(root, folder),
        config.migrations,
        config.metadata,
        config.identifiers,
    )

    issues: list[Issue] = list(config.warnings)
    changes: dict[str, str] = {}
    processed = 0
    for index in indexes:
        relative = index.relative_to(root).as_posix()
        result = generator.generate(relative)
        if not result.issues and not result.changed and "<!-- index" not in result.text:
            continue
        processed += 1
        issues.extend(result.issues)
        if result.changed:
            changes[relative] = result.text
            if mode == "check":
                issues.append(
                    Issue(
                        relative,
                        None,
                        "stale-block",
                        "a block differs from its rendering; run anagraphe indexes write",
                    )
                )

    issues.extend(check_order(ordered, metadata, config.key_order))

    if mode == "write" and not any(issue.blocking for issue in issues):
        write_atomically(root, changes)
    return RunResult(processed, tuple(issues), tuple(changes), len(ordered))
