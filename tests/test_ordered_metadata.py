"""The order of the keys of a frontmatter under ``indexes.ordered_metadata``."""

from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from anagraphe_read._core.configuration import ConfigurationError
from anagraphe_read._core.files import TargetError

from anagraphe.cli import app
from anagraphe.configuration import load_config
from anagraphe.indexes.service import Mode, RunResult, run

#: A metadata schema whose root lists the keys of every file, and whose branch lists a key of a role.
METADATA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {"role": {}, "status": {}, "aliases": {}, "groups": {}},
    "anyOf": [{"properties": {"role": {"const": "talk"}, "day": {}}}, {}],
}

ORDERED = "---\nrole: talk\nstatus: new\naliases: [N]\n---\n# N\n"
UNORDERED = "---\naliases: [N]\nrole: talk\n---\n# N\n"


def _write(path: Path, text: str) -> None:
    """Write one fixture file after creating its parent directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _repository(
    root: Path, metadata: dict[str, Any] | None = METADATA, ordered: Any = True
) -> None:
    """Create a repository with the metadata schema and the setting given."""
    section = "entry_point: _index.md\ninspect_git: false\nexclude: {paths: [drafts/]}\n"
    if metadata is not None:
        text = yaml.safe_dump(metadata, sort_keys=False)
        _write(root / "config" / "metadata.schema.yml", text)
        section += "metadata_schema: config/metadata.schema.yml\n"
    if ordered is not None:
        section += f"ordered_metadata: {yaml.safe_dump(ordered).splitlines()[0]}\n"
    _write(
        root / "anagraphe.yml",
        "_schema: anagraphe:configuration@4\nindexes:\n" + textwrap.indent(section, "  "),
    )


def _run(root: Path, *paths: str, mode: Mode = "check") -> RunResult:
    """Run the indexes of the repository on the given targets."""
    config = load_config(root, root / "anagraphe.yml").indexes
    assert config is not None
    return run(root, config, mode, tuple(Path(path) for path in paths))


def _unordered(result: RunResult) -> list[str]:
    """Return the files reported for the order of their keys."""
    return [issue.rel for issue in result.issues if issue.kind == "unordered-keys"]


def test_keys_out_of_the_order_of_the_schema_are_reported(tmp_path: Path) -> None:
    """A note whose keys break the order must be reported once, even when no index lists it."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "a.md", UNORDERED)
    _write(tmp_path / "m" / "b.md", ORDERED)
    result = _run(tmp_path)
    assert _unordered(result) == ["m/a.md"]
    issue = next(issue for issue in result.issues if issue.kind == "unordered-keys")
    assert issue.blocking and "expected role, aliases" in issue.detail
    assert result.ordered == 2


def test_the_frontmatter_of_an_index_is_ordered_too(tmp_path: Path) -> None:
    """An index must follow the same order as any other file."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "_index.md", "---\naliases: [M]\nrole: index\n---\n# M\n")
    assert _unordered(_run(tmp_path)) == ["m/_index.md"]


def test_a_key_outside_the_root_properties_stands_anywhere(tmp_path: Path) -> None:
    """A key of a branch, or a key that no schema declares, must leave the order free."""
    _repository(tmp_path)
    _write(tmp_path / "a.md", "---\nday: 1\nrole: talk\nother: x\nstatus: new\n---\n# A\n")
    assert _unordered(_run(tmp_path)) == []


def test_records_excluded_files_and_unreadable_frontmatter_are_left_out(tmp_path: Path) -> None:
    """The check must read neither a structured document, nor an excluded file, nor a frontmatter
    that does not parse."""
    _repository(tmp_path)
    _write(tmp_path / "record.yml", "aliases: [R]\nrole: talk\n")
    _write(tmp_path / "drafts" / "a.md", UNORDERED)
    _write(tmp_path / "broken.md", "---\naliases: [N\nrole: talk\n---\n")
    result = _run(tmp_path)
    assert _unordered(result) == []
    assert result.ordered == 1


@pytest.mark.parametrize("ordered", [None, False])
def test_the_order_stays_free_without_the_setting(tmp_path: Path, ordered: Any) -> None:
    """Without the setting, no file is read for its order."""
    _repository(tmp_path, ordered=ordered)
    _write(tmp_path / "a.md", UNORDERED)
    result = _run(tmp_path)
    assert (_unordered(result), result.ordered) == ([], 0)


def test_targets_select_the_files(tmp_path: Path) -> None:
    """A target must limit the check, and a note without an index must count as a valid target."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "a.md", UNORDERED)
    _write(tmp_path / "n" / "b.md", UNORDERED)
    assert _unordered(_run(tmp_path, "m/a.md")) == ["m/a.md"]
    assert _unordered(_run(tmp_path, "n")) == ["n/b.md"]


def test_a_target_holding_nothing_to_read_is_rejected(tmp_path: Path) -> None:
    """A target without index or frontmatter must raise an error, even beside a valid target."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "a.md", ORDERED)
    _write(tmp_path / "data" / "a.csv", "1\n")
    with pytest.raises(TargetError, match="data"):
        _run(tmp_path, "m", "data")


def test_the_write_leaves_the_order_aside(tmp_path: Path) -> None:
    """The write changes no frontmatter, so an order in error must not stop it."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "a.md", UNORDERED)
    _write(tmp_path / "m" / "_index.md", "---\nrole: index\naliases: [M]\n---\n# M\n")
    assert _unordered(_run(tmp_path, mode="write")) == []


@pytest.mark.parametrize(
    ("metadata", "ordered", "message"),
    [
        (METADATA, "yes please", "must be a boolean"),
        (None, True, "requires a metadata_schema"),
        ({"type": "object"}, True, "requires a metadata_schema"),
    ],
)
def test_an_invalid_setting_stops_the_command(
    tmp_path: Path, metadata: dict[str, Any] | None, ordered: Any, message: str
) -> None:
    """The setting must be a boolean, and needs a schema that lists the keys at its root."""
    _repository(tmp_path, metadata, ordered)
    with pytest.raises(ConfigurationError, match=message):
        load_config(tmp_path, tmp_path / "anagraphe.yml")


def test_the_commands_report_the_order(tmp_path: Path) -> None:
    """Both check commands must fail on a note out of order, named as a target."""
    _repository(tmp_path)
    _write(tmp_path / "m" / "a.md", UNORDERED)
    for command in (["indexes", "check"], ["check"]):
        result = CliRunner().invoke(
            app, [*command, str(tmp_path / "m" / "a.md"), "--root", str(tmp_path)]
        )
        assert result.exit_code == 1, result.output
        assert "m/a.md:1: unordered-keys:" in result.output
        assert "the keys of 1 files" in result.output
