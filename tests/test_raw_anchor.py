"""Behavioral tests for the rule of the prose ``raw-anchor``: a block anchor token ``^name`` written
in the prose of a Markdown file, where a link to its block is due.

Each case of :data:`CASES` states one construct and the tokens reported in it. The first cases are
the cases of the rule before its move to Anagraphe; the others state the regions that the rule
reads from Merismos, the declaration of an anchor, and the carets that are no tokens.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from anagraphe_read._core.regions import prose

from anagraphe.cli import app
from anagraphe.configuration import load_config
from anagraphe.references.rules import RawAnchor
from anagraphe.references.service import ReferenceChecker

#: Each case: the text of a Markdown file, and the tokens that the rule reports in it, in order.
CASES: dict[str, tuple[str, list[str]]] = {
    # The cases of the rule before its move.
    "token-in-running-text": ("Use ^lemma-two for the cross-reference.\n", ["^lemma-two"]),
    "token-in-running-text-before-details": ("Use ^lemma-two for details.\n", ["^lemma-two"]),
    "token-written-as-a-link": ("Use [Lemma 2](#^lemma-two) for details.\n", []),
    # A declaration closes its line, after a space or a line break.
    "declaration-closing-a-paragraph": ("A claim stated once. ^claim-one\n", []),
    "declaration-with-trailing-spaces": ("A claim stated once. ^claim-one  \r\n", []),
    "declaration-on-a-line-of-its-own": ("| a | b |\n| - | - |\n\n^table-one\n", []),
    "declaration-at-the-end-of-the-text": ("A claim. ^claim-one", []),
    "declaration-in-a-quotation": ("> A quoted claim. ^quoted-claim\n", []),
    "token-glued-to-the-closing-word": ("A claim.^claim-one\n", []),
    "token-followed-by-text": ("A claim. ^claim-one stays here.\n", ["^claim-one"]),
    "token-glued-to-a-link": (
        "Defined as: ^def-unit-[intertwiner](map.md)\n",
        ["^def-unit-"],
    ),
    # A token inside a link, code or mathematics lies outside the prose.
    "inside-the-text-of-a-link": ("See [the ^lemma-two block](a.md#^lemma-two) now.\n", []),
    "inside-a-wikilink": ("See [[a#^lemma-two|the ^lemma-two block]] now.\n", []),
    "inside-an-embed": ("See ![[a#^lemma-two]] now.\n", []),
    "inside-a-code-span": ("Write `^lemma-two` at the end of the line.\n", []),
    "inside-inline-math": ("Let $x^lemma-two$ vary.\n", []),
    "inside-display-math": ("$$\n^lemma-two + x\n$$\n", []),
    "inside-a-code-block": ("```\nUse ^lemma-two here.\n```\n", []),
    "inside-indented-code": ("Text.\n\n    Use ^lemma-two here.\n", []),
    "inside-the-frontmatter": ("---\nnote: Use ^lemma-two here.\n---\n# Note\n", []),
    # A token in a heading, a list item or a quotation lies in the prose.
    "token-in-a-heading": ("# Use ^lemma-two here\n", ["^lemma-two"]),
    "token-in-a-list-item": ("- Use ^lemma-two here.\n", ["^lemma-two"]),
    "token-in-a-quotation": ("> Use ^lemma-two here.\n", ["^lemma-two"]),
    "token-without-a-hyphen": ("Use ^claim here.\n", ["^claim"]),
    "token-in-parentheses": ("A bound (^lemma-two) holds.\n", ["^lemma-two"]),
    "fragment-written-as-text": ("See notes/a.md#^lemma-two for it.\n", ["^lemma-two"]),
    "two-tokens-on-one-line": (
        "Use ^lemma-two and ^lemma-three here.\n",
        ["^lemma-two", "^lemma-three"],
    ),
    # A caret after a word, a closing bracket or an opening bracket opens no token.
    "superscript-after-a-word": ("The cost grows as n^2 or 2^n-1.\n", []),
    "superscript-after-a-brace": ("A map \\mathbb{R}^d to \\left( x \\right)^k holds.\n", []),
    "footnote-reference": ("A claim.[^note-one] More text.\n\n[^note-one]: The note.\n", []),
    "bare-caret": ("Press the ^ key, then ^-1.\n", []),
}


@pytest.mark.parametrize("case", sorted(CASES))
def test_rule_reports_the_tokens_of_the_prose(case: str) -> None:
    text, expected = CASES[case]
    passages = list(RawAnchor().check(text, prose(text)))
    assert [passage.text for passage in passages] == expected
    for passage in passages:
        assert text[passage.start : passage.start + len(passage.text)] == passage.text


def _repository(root: Path, files: dict[str, str], **section: Any) -> None:
    """Write the files and a configuration declaring the section references."""
    declared = {"_schema": "anagraphe:configuration@3", "references": section}
    for rel, text in {"anagraphe.yml": yaml.safe_dump(declared), **files}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


FILES = {
    "notes/a.md": (
        "---\nnote: Use ^lemma-two here.\n---\n# Note\n\n"
        "A bound holds. ^lemma-two\n\n"
        "Use ^lemma-two for details, as [the lemma](#^lemma-two) states.\n"
        "Use ^lemma-two again.\n"
    ),
    "notes/b.yml": "note: Use ^lemma-two here.\n",
}


def test_issue_locates_the_token_at_its_line(tmp_path: Path) -> None:
    """An issue names its token at its line, discriminated by the token, and blocks."""
    _repository(tmp_path, FILES, syntaxes={"markdown": {"when": {"types": ["md", "yml"]}}})
    config = load_config(tmp_path, tmp_path / "anagraphe.yml").references
    assert config is not None
    issues = ReferenceChecker(tmp_path, config).check().issues
    assert [(issue.rel, issue.line, issue.kind) for issue in issues] == [
        ("notes/a.md", 8, "raw-anchor"),
        ("notes/a.md", 9, "raw-anchor"),
    ]
    first = issues[0]
    assert first.detail.startswith("^lemma-two: a block anchor written in the prose")
    assert (first.locus, first.discriminator, first.blocking) == ("", "^lemma-two", True)


def test_ignored_kind_leaves_the_prose_unread(tmp_path: Path) -> None:
    """A repository silences the rule by naming its kind under ignore."""
    _repository(tmp_path, FILES, ignore=["raw-anchor"])
    config = load_config(tmp_path, tmp_path / "anagraphe.yml").references
    assert config is not None
    assert ReferenceChecker(tmp_path, config).check().issues == ()


def test_cli_refs_check_reports_a_raw_anchor(tmp_path: Path) -> None:
    """The command refs check prints the issue and exits with status 1."""
    _repository(tmp_path, FILES)
    result = CliRunner().invoke(app, ["refs", "check", "--root", str(tmp_path)])
    assert result.exit_code == 1
    assert "notes/a.md:8: raw-anchor: ^lemma-two: a block anchor written in the prose" in (
        result.output
    )
