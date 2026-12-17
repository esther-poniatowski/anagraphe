"""Behavioral tests for the resolution of a LaTeX path from the folder of its main document.

LaTeX resolves ``\\input`` from the folder in which it compiles, the folder of the main document,
and ``\\includegraphics`` from that folder and from the folders of ``\\graphicspath``. A graphic
searched through a folder that the reader cannot evaluate is reported as unevaluated, not broken.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from anagraphe.configuration import load_config
from anagraphe.refactor import MoveService
from anagraphe.references.service import ReferenceChecker

MAIN = (
    "\\documentclass{article}\n"
    "\\graphicspath{{pictures/}}\n"
    "\\begin{document}\n"
    "\\input{parts/body}\n"
    "\\end{document}\n"
)


def _write(root: Path, files: dict[str, str]) -> None:
    """Write fixture files and a configuration declaring the section references."""
    files = {
        **files,
        "anagraphe.yml": yaml.safe_dump({"_schema": "anagraphe:configuration@4", "references": {}}),
    }
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _issues(root: Path) -> list[tuple[str, int, str, bool]]:
    """Return the file, the line, the kind and the blocking flag of each issue of the check."""
    config = load_config(root, root / "anagraphe.yml").references
    assert config is not None
    report = ReferenceChecker(root, config).check()
    return [(issue.rel, issue.line, issue.kind, issue.blocking) for issue in report.issues]


def test_input_resolves_from_the_folder_of_the_main_document(tmp_path: Path) -> None:
    """A path written from the main document resolves in an included file of a subfolder."""
    _write(
        tmp_path,
        {
            "doc/main.tex": MAIN,
            "doc/parts/body.tex": "\\input{parts/table}\n\\includegraphics{logo}\n",
            "doc/parts/table.tex": "",
            "doc/pictures/logo.png": "",
        },
    )
    assert _issues(tmp_path) == []


def test_input_missing_from_the_main_document_is_broken(tmp_path: Path) -> None:
    """A path that names no file from the main document, nor from its own folder, is broken."""
    _write(
        tmp_path,
        {
            "doc/main.tex": MAIN,
            "doc/parts/body.tex": "\\input{parts/gone}\n",
        },
    )
    assert _issues(tmp_path) == [("doc/parts/body.tex", 1, "broken", True)]


def test_graphicspath_serves_graphics_only(tmp_path: Path) -> None:
    """A folder of \\graphicspath serves a graphic, and no input."""
    _write(
        tmp_path,
        {
            "doc/main.tex": MAIN,
            "doc/parts/body.tex": "\\input{chapter}\n",
            "doc/pictures/chapter.tex": "",
        },
    )
    assert _issues(tmp_path) == [("doc/parts/body.tex", 1, "broken", True)]


def test_a_file_of_two_documents_resolves_from_either(tmp_path: Path) -> None:
    """A file reached from two main documents is broken only when no document finds the path."""
    shared = "\\input{local}\n"
    _write(
        tmp_path,
        {
            "one/main.tex": "\\documentclass{article}\n\\input{../shared/part}\n",
            "two/deep/main.tex": "\\documentclass{article}\n\\input{../../shared/part}\n",
            "shared/part.tex": shared,
            "two/deep/local.tex": "",
        },
    )
    assert _issues(tmp_path) == []


def test_graphic_behind_a_macro_folder_is_unevaluated(tmp_path: Path) -> None:
    """A graphic found nowhere while a folder of the search holds a macro is a warning."""
    _write(
        tmp_path,
        {
            "doc/main.tex": (
                "\\documentclass{article}\n"
                "\\newcommand{\\RootPath}{../..}\n"
                "\\graphicspath{{\\RootPath/logos/}}\n"
                "\\includegraphics{lab}\n"
            ),
        },
    )
    assert _issues(tmp_path) == [("doc/main.tex", 4, "unevaluated-search-path", False)]


def test_graphic_behind_a_macro_input_is_unevaluated(tmp_path: Path) -> None:
    """An input built from a macro may set the search, so a graphic found nowhere is a warning."""
    _write(
        tmp_path,
        {
            "doc/main.tex": (
                "\\documentclass{article}\n"
                "\\input{\\RootPath/preamble}\n"
                "\\includegraphics{lab}\n"
            ),
        },
    )
    assert _issues(tmp_path) == [("doc/main.tex", 3, "unevaluated-search-path", False)]


def test_move_rewrites_an_input_from_the_main_document(tmp_path: Path) -> None:
    """A moved file keeps the input that names it, written from the folder of the main document."""
    _write(
        tmp_path,
        {
            "doc/main.tex": MAIN,
            "doc/parts/body.tex": "\\input{parts/table}\n",
            "doc/parts/table.tex": "",
        },
    )
    service = MoveService(
        tmp_path, load_config(tmp_path, tmp_path / "anagraphe.yml"), "anagraphe.yml", _Mover()
    )
    service.apply(service.plan("doc/parts/table.tex", "doc/tables/table.tex"))
    assert (tmp_path / "doc/parts/body.tex").read_text(encoding="utf-8") == (
        "\\input{tables/table}\n"
    )


class _Mover:
    """Rename with the file system only, so that the test needs no Git repository."""

    def move(self, root: Path, old: str, new: str) -> None:
        (root / new).parent.mkdir(parents=True, exist_ok=True)
        (root / old).rename(root / new)
