"""Behavioral tests of the YAML timestamps that name an impossible date, such as ``2026-02-30``.

The core schema of YAML 1.2, by which Anagraphe reads every YAML file, holds no type of date, so
such a value reads as the string that it writes, and every load of a file written by a user reads
the file. YAML 1.1 still reads the value as a timestamp, which no reader can construct, so a writer
quotes it.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.metadata import frontmatter_problem, split_frontmatter
from anagraphe_read._core.schemas import SchemaReader
from anagraphe_read._targets.identity import repository_identity

from anagraphe.configuration import load_config
from anagraphe.core.structured import _plain
from anagraphe.targets.service import TargetChecker

IMPOSSIBLE = "2026-02-30"
NOTE = f"---\nid: note-a\ncreated: {IMPOSSIBLE}\n---\nBody\n"


def test_a_frontmatter_naming_an_impossible_date_reads_the_string() -> None:
    assert frontmatter_problem(NOTE) is None
    assert split_frontmatter(NOTE) == ({"id": "note-a", "created": IMPOSSIBLE}, "Body\n")


def test_a_value_reading_as_an_impossible_date_is_not_plain() -> None:
    assert _plain(IMPOSSIBLE) is False


def test_a_retired_manifest_naming_an_impossible_date_is_read(tmp_path: Path) -> None:
    """The manifest is read leniently for the identifier that it declares."""
    (tmp_path / "repository.yml").write_text(
        f"_schema: anagraphe:repository@1\nrepository: {{id: lab}}\ncreated: {IMPOSSIBLE}\n",
        encoding="utf-8",
    )
    (problem,) = repository_identity(tmp_path, None).problems
    assert (problem.kind, problem.rel) == ("retired-repository-manifest", "repository.yml")
    assert "lab" in problem.detail


def test_a_configuration_naming_an_impossible_date_is_read(tmp_path: Path) -> None:
    """The configuration parses, so its unknown key, and not the date, stops the command."""
    path = tmp_path / "anagraphe.yml"
    path.write_text(f"_schema: anagraphe:configuration@4\ncreated: {IMPOSSIBLE}\n", "utf-8")
    with pytest.raises(ConfigurationError, match="unknown keys: created"):
        load_config(tmp_path, path)


def test_a_schema_registry_naming_an_impossible_date_is_read(tmp_path: Path) -> None:
    registry = tmp_path / "registry.yml"
    registry.write_text(f"_schema: kleisis:schema-registry@2\ncreated: {IMPOSSIBLE}\n", "utf-8")
    with pytest.raises(ConfigurationError) as raised:
        SchemaReader(tmp_path, registry)
    assert "cannot parse" not in str(raised.value)


def test_the_check_of_the_targets_reads_the_note(tmp_path: Path) -> None:
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "a.md").write_text(NOTE, encoding="utf-8")
    path = tmp_path / "anagraphe.yml"
    path.write_text("_schema: anagraphe:configuration@4\ntargets: {}\n", encoding="utf-8")
    assert not TargetChecker(load_config(tmp_path, path).reading).check().issues
