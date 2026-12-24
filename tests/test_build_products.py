"""Behavioral tests for the folders that a build writes, declared under ``references.build_products``.

A fresh clone lacks the files that a build writes, such as the LaTeX that a converter generates
before each compilation. A path naming no file below a declared folder is therefore not broken
while the folder is absent. Once the folder exists, the build has run, and a missing file is broken.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read._core.configuration import ConfigurationError

from anagraphe.configuration import load_config
from anagraphe.references.service import ReferenceChecker

#: The declaration of the folders of generated LaTeX, one below each folder ``tex/``.
GENERATED = ["**/tex/generated/"]

#: A main document that inputs a generated chapter and an included part of its own.
MAIN = (
    "\\documentclass{article}\n"
    "\\begin{document}\n"
    "\\input{generated/chapter}\n"
    "\\input{parts/body}\n"
    "\\end{document}\n"
)


def _write(root: Path, files: dict[str, str], **section: Any) -> None:
    """Write fixture files and a configuration declaring the section references."""
    files = {
        **files,
        "anagraphe.yml": yaml.safe_dump(
            {"_schema": "anagraphe:configuration@4", "references": section}
        ),
    }
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _issues(root: Path) -> list[tuple[str, int, str]]:
    """Return the file, the line and the kind of each issue of the check."""
    config = load_config(root, root / "anagraphe.yml").references
    assert config is not None
    report = ReferenceChecker(root, config).check()
    return [(issue.rel, issue.line, issue.kind) for issue in report.issues]


def test_input_below_an_absent_build_folder_is_not_broken(tmp_path: Path) -> None:
    """Before the build, the generated chapter of a main document raises no issue."""
    _write(
        tmp_path,
        {"doc/tex/main.tex": MAIN, "doc/tex/parts/body.tex": ""},
        build_products=GENERATED,
    )
    assert _issues(tmp_path) == []


def test_input_below_an_absent_folder_is_broken_without_the_declaration(tmp_path: Path) -> None:
    """Without the declaration, the same input is broken, as any path naming no file."""
    _write(tmp_path, {"doc/tex/main.tex": MAIN, "doc/tex/parts/body.tex": ""})
    assert _issues(tmp_path) == [("doc/tex/main.tex", 3, "broken")]


def test_missing_file_of_a_built_folder_is_broken(tmp_path: Path) -> None:
    """Once the build folder exists, a file that the build did not write is broken."""
    _write(
        tmp_path,
        {
            "doc/tex/main.tex": MAIN,
            "doc/tex/parts/body.tex": "",
            "doc/tex/generated/other.tex": "",
        },
        build_products=GENERATED,
    )
    assert _issues(tmp_path) == [("doc/tex/main.tex", 3, "broken")]


def test_written_file_of_a_built_folder_resolves(tmp_path: Path) -> None:
    """After the build, the generated chapter resolves as any other file."""
    _write(
        tmp_path,
        {
            "doc/tex/main.tex": MAIN,
            "doc/tex/parts/body.tex": "",
            "doc/tex/generated/chapter.tex": "",
        },
        build_products=GENERATED,
    )
    assert _issues(tmp_path) == []


def test_input_of_an_included_file_is_sought_from_its_main_document(tmp_path: Path) -> None:
    """A file included by the main document names a generated file from the folder of the main
    document, which lies above the folder of the included file."""
    _write(
        tmp_path,
        {
            "doc/tex/main.tex": "\\documentclass{article}\n\\input{parts/body}\n",
            "doc/tex/parts/body.tex": "\\input{generated/chapter}\n",
        },
        build_products=GENERATED,
    )
    assert _issues(tmp_path) == []


def test_path_outside_every_build_folder_stays_broken(tmp_path: Path) -> None:
    """The declaration exempts no path that lies outside the declared folders."""
    _write(
        tmp_path,
        {"doc/tex/main.tex": MAIN.replace("parts/body", "parts/gone")},
        build_products=GENERATED,
    )
    assert _issues(tmp_path) == [("doc/tex/main.tex", 4, "broken")]


def test_markdown_link_into_an_absent_build_folder_is_not_broken(tmp_path: Path) -> None:
    """The declaration applies to every syntax, such as a Markdown link to a built document."""
    _write(
        tmp_path,
        {"notes/a.md": "# A\n\nThe [rendered report](../out/report.pdf).\n"},
        build_products=["/out/"],
    )
    assert _issues(tmp_path) == []


@pytest.mark.parametrize("value", ["**/tex/generated/", [3], {"paths": ["out/"]}])
def test_declaration_other_than_a_list_of_patterns_is_rejected(tmp_path: Path, value: Any) -> None:
    """The declaration lists patterns; a single string, a number or a mapping is rejected."""
    _write(tmp_path, {}, build_products=value)
    with pytest.raises(ConfigurationError, match="build_products must be a list of strings"):
        load_config(tmp_path, tmp_path / "anagraphe.yml")
