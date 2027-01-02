"""Behavioral tests of the YAML scalars specification.

The conformance cases of ``specs/conformance/yaml-scalars.yml`` fix the readings of each class of
plain scalars under YAML 1.1 and under the core schema of YAML 1.2, the result of ``reads_alike``,
the written form of the text as a string, and the written form of a string under each condition of
the specification on its characters. The tests below run every case, show that the loader reads
each case as the core schema does, and cover what the cases cannot state: the reading back of the
written form of generated texts under both loaders, the explicit tags and the names of anchors,
the writer of a document and the written form of a target.
"""

from __future__ import annotations

import datetime
import itertools
import math
import random
from pathlib import Path
from typing import Any

import pytest
import yaml

from anagraphe_read import Target, load_yaml, reads_alike, scalar
from anagraphe_read._core.yaml_text import (
    compose_yaml,
    core_reading,
    dump_yaml,
    pyyaml_reading,
    repository_reading,
)

PROJECT = Path(__file__).resolve().parents[3]
SUITE: dict[str, Any] = load_yaml(
    (PROJECT / "specs" / "conformance" / "yaml-scalars.yml").read_text(encoding="utf-8")
)
CASES = {case["id"]: case for section in ("apart", "alike") for case in SUITE[section]}
PLAIN = {case["id"]: case for case in SUITE["plain"]}
#: The rows of the table of the specification, each with at least one case.
ROWS = frozenset(
    {
        "boolean",
        "base-60",
        "leading-zero",
        "octal-prefix",
        "binary-or-separator",
        "exponent-without-point",
        "sign-before-the-point",
        "merge-or-value",
        "day-or-moment",
    }
)
#: The plain forms that the specification names as reading alike, each with a case.
ALIKE = frozenset(
    {
        "hexadecimal",
        "infinity",
        "not-a-number",
        "boolean-true",
        "boolean-false",
        "integer",
        "float",
        "day",
        "moment-with-an-offset",
        "lone-point",
        "several-points",
    }
)
#: The conditions of the specification on the characters of a plain string, each with a case.
CONDITIONS = frozenset(
    {
        "not-empty-nor-spaced",
        "printable-characters",
        "no-line-break",
        "opening-indicator",
        "leading-indicator",
        "colon-or-hash",
        "flow-collection",
    }
)
#: The Python type of each type of the core schema, as the loader constructs it.
PYTHON_TYPES = {"null": type(None), "bool": bool, "int": int, "float": float, "str": str}


def _reading(written: dict[str, Any]) -> tuple[str, Any]:
    """Return the tag and the value of a reading of a case."""
    return f"tag:yaml.org,2002:{written['type']}", written["value"]


def _same(found: Any, expected: Any) -> bool:
    """Whether two values are equal, NaN equal to NaN, and of the same type."""
    if isinstance(found, float) and isinstance(expected, float) and math.isnan(expected):
        return math.isnan(found)
    return type(found) is type(expected) and found == expected


def test_every_row_and_every_form_reading_alike_has_a_case() -> None:
    """Each row of the table of the specification and each alike form has a conformance case."""
    assert {case["row"] for case in SUITE["apart"]} == ROWS
    assert ALIKE <= {case["id"] for case in SUITE["alike"]}
    assert all(not case["alike"] for case in SUITE["apart"])
    assert all(case["alike"] for case in SUITE["alike"])
    assert {case["condition"] for case in SUITE["plain"]} == CONDITIONS


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_case_conforms(case_id: str) -> None:
    """The function reads_alike, and the reading of each source, give the results that a
    conformance case fixes."""
    case = CASES[case_id]
    assert reads_alike(case["text"]) is case["alike"]
    for key, read in (
        ("repository", repository_reading),
        ("pyyaml", pyyaml_reading),
        ("core", core_reading),
    ):
        tag, value = read(case["text"])
        expected_tag, expected_value = _reading(case[key])
        assert (key, tag, _same(value, expected_value)) == (key, expected_tag, True)


#: The characters of the numeric forms on which the reading of PyYAML is compared with PyYAML.
NUMERIC = "-+.05_eE:xob"


def test_the_pyyaml_reading_is_that_of_pyyaml_on_every_short_numeric_form() -> None:
    """On every form of up to four numeric characters, the reading of PyYAML gives the type and the
    value that PyYAML gives, and a form on which PyYAML fails reads as no string."""
    differ = []
    for length in range(1, 5):
        for characters in itertools.product(NUMERIC, repeat=length):
            text = "".join(characters)
            if text.endswith(":") or text[:1] in "-?:" and text[1:2] in ("", " "):
                continue
            tag, value = pyyaml_reading(text)
            try:
                found = yaml.safe_load(f"- {text}\n")[0]
            except (yaml.YAMLError, ValueError):
                # PyYAML fails on a form such as 0x_, whose pattern it admits and whose digits no
                # base converts; a reading other than a string keeps the form quoted.
                if tag == "tag:yaml.org,2002:str":
                    differ.append(text)
                continue
            if tag == "tag:yaml.org,2002:timestamp":
                continue
            if not _same(found, value):
                differ.append(text)
    assert not differ


#: The types of a reading whose value PyYAML constructs as the same Python value.
CONSTRUCTED = frozenset({"null", "bool", "int", "float", "str"})


@pytest.mark.parametrize(
    "case_id", sorted(key for key, case in CASES.items() if case["pyyaml"]["type"] in CONSTRUCTED)
)
def test_the_pyyaml_reading_of_a_case_is_the_value_of_pyyaml(case_id: str) -> None:
    """PyYAML reads the text of a case as the value that its key pyyaml states, so the reading of
    PyYAML in the cases follows the library itself."""
    case = CASES[case_id]
    found = yaml.safe_load(f"- {case['text']}\n")[0]
    assert _same(found, _reading(case["pyyaml"])[1])


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_the_written_form_conforms_and_reads_back(case_id: str) -> None:
    """The function scalar gives the written form that a conformance case fixes."""
    case = CASES[case_id]
    assert scalar(case["text"]) == case["written"]
    assert load_yaml(f"v: {case['written']}\n") == {"v": case["text"]}


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_the_loader_reads_each_case_by_the_core_schema(case_id: str) -> None:
    """The loader reads the text of a conformance case as the core schema of YAML 1.2 does."""
    case = CASES[case_id]
    found = load_yaml(f"v: {case['text']}\n")["v"]
    assert isinstance(found, PYTHON_TYPES[case["core"]["type"]])
    assert _same(found, case["core"]["value"])
    (key, _), *_ = compose_yaml(f"{case['text']}: v\n").value  # type: ignore[union-attr]
    assert key.tag == f"tag:yaml.org,2002:{case['core']['type']}"


@pytest.mark.parametrize("case_id", sorted(PLAIN))
def test_the_written_form_meets_each_condition_on_the_characters(case_id: str) -> None:
    """The function scalar gives the written forms that a case of a condition fixes, in every
    position and in a block position, and both read back as the string."""
    case = PLAIN[case_id]
    assert scalar(case["text"]) == case["flow"]
    assert scalar(case["text"], flow=False) == case["block"]
    assert load_yaml(f"[{case['flow']}]") == [case["text"]]
    assert load_yaml(f"- {case['block']}\n") == [case["text"]]


def test_a_string_written_by_the_rule_reads_back_in_every_context() -> None:
    """A generated string reads back under the core schema and under PyYAML, as a value, as a key
    and inside the two flow collections; a plain form is one that reads alike."""
    alphabet = list("ab01 :#-'\"\\,[]{}?!&*|>%@`.\t\n\r_eExo+~") + [
        "\x85",
        "\u2028",
        "\ufeff",
        "\x00",
        "\x7f",
        "\u00e9",
        "\U0001f600",
    ]
    generator = random.Random(20270101)
    for _ in range(5000):
        text = "".join(generator.choice(alphabet) for _ in range(generator.randint(0, 6)))
        written = scalar(text)
        if written == text:
            assert reads_alike(text)
        for source, expected in (
            (written, text),
            (f"{written}: v", {text: "v"}),
            (f"[{written}]", [text]),
            (f"{{k: {written}}}", {"k": text}),
        ):
            assert load_yaml(source) == expected, (text, written)
            assert yaml.safe_load(source) == expected, (text, written)


def test_a_string_written_for_a_block_reads_back_as_a_block_value_and_key() -> None:
    """A generated string written for a block position reads back under the core schema and under
    PyYAML as a block value, a block key and a block item; it is never quoted more than in a flow
    position."""
    alphabet = list("ab01 :#-'\"\\,[]{}?!&*|>%@`.\t\n_eExo+~") + ["\x85", "\u00e9"]
    generator = random.Random(20270102)
    for _ in range(5000):
        text = "".join(generator.choice(alphabet) for _ in range(generator.randint(0, 6)))
        written = scalar(text, flow=False)
        if written == text:
            assert reads_alike(text)
        if scalar(text) == text:
            assert written == text, text
        for source, expected in (
            (written, text),
            (f"{written}: v", {text: "v"}),
            (f"- {written}", [text]),
            (f"k: {written}", {"k": text}),
        ):
            assert load_yaml(source) == expected, (text, written)
            assert yaml.safe_load(source) == expected, (text, written)


def test_a_comma_stays_plain_in_a_block_and_is_quoted_in_a_flow() -> None:
    """A comma keeps a string plain in a block position and quotes it in a flow position."""
    assert scalar("Call Ana, then Bob", flow=False) == "Call Ana, then Bob"
    assert scalar("Call Ana, then Bob") == "'Call Ana, then Bob'"
    written = dump_yaml({"inbox": ["Call Ana, then Bob"], "tags": ["a, b"]}, sort_keys=False)
    assert written == "inbox:\n- Call Ana, then Bob\ntags:\n- a, b\n"
    flow = dump_yaml({"tags": ["a, b"]}, default_flow_style=True)
    assert flow == "{tags: ['a, b']}\n"


def test_the_loader_constructs_no_date() -> None:
    """The loader reads a day, a moment and an impossible day as strings."""
    assert load_yaml("a: 2026-12-01\nb: 2026-12-31 10:00:00\nc: 2026-02-30\n") == {
        "a": "2026-12-01",
        "b": "2026-12-31 10:00:00",
        "c": "2026-02-30",
    }


@pytest.mark.parametrize(
    "text",
    [
        "k: !!set {a, b}",
        "k: !!omap [a: 1]",
        "k: !!binary aGk=",
        "k: !!timestamp 2026-12-01",
        "base: &b {x: 1}\nm:\n  !!merge <<: *b",
        "k: !note x",
    ],
)
def test_an_explicit_tag_outside_the_core_schema_is_a_yaml_error(text: str) -> None:
    """An explicit tag outside the seven tags of the core schema raises a YAML error, when the
    loader reads the data and when it composes the node tree."""
    with pytest.raises(yaml.YAMLError, match="outside the core schema"):
        load_yaml(text)
    with pytest.raises(yaml.YAMLError, match="outside the core schema"):
        compose_yaml(text)


@pytest.mark.parametrize("text", ["&a: v\n", "- &a: v\n", "k: &a@b x\n"])
def test_an_anchor_name_read_apart_is_a_yaml_error(text: str) -> None:
    """The name of an anchor that PyYAML ends where YAML 1.2 goes on raises a YAML error."""
    with pytest.raises(yaml.YAMLError, match="name of an anchor or an alias"):
        load_yaml(text)


def test_the_non_specific_tag_and_a_portable_anchor_read_their_value() -> None:
    """The non-specific tag ``!`` names a string, and an anchor of letters, digits, ``-`` and
    ``_`` reads as the node that it names."""
    assert load_yaml("k: ! 12\n") == {"k": "12"}
    assert load_yaml("a: &b-1_c {x: 1}\nd: [*b-1_c]\n") == {"a": {"x": 1}, "d": [{"x": 1}]}


@pytest.mark.parametrize(
    "text", ["!!int abc", "!!int 017x", "!!float 1_0", "!!bool yes", "!!null x"]
)
def test_an_explicit_tag_outside_its_type_is_a_yaml_error(text: str) -> None:
    """An explicit tag on a text outside the core type of the tag raises a YAML error."""
    with pytest.raises(yaml.YAMLError, match="core schema"):
        load_yaml(text)


def test_an_explicit_tag_within_its_type_reads_its_value() -> None:
    """An explicit tag on a text of its core type reads as the value of that type."""
    assert load_yaml("[!!int '0o17', !!float '1e5', !!str 12, !!bool 'true']") == [
        15,
        100000.0,
        "12",
        True,
    ]


def test_the_writer_quotes_each_string_reading_apart() -> None:
    """The dumper quotes each string that reads apart, and keeps plain a day and a string that
    both sources of YAML 1.1 read as a string, such as 1.2.3."""
    texts = ["y", "0o17", "1e5", "-.5", "1.2.3", "lab"]
    document = {"n": texts, "on": datetime.date(2026, 12, 1)}
    written = dump_yaml(document, default_flow_style=None, sort_keys=False)
    assert written == "'n': ['y', '0o17', '1e5', '-.5', 1.2.3, lab]\n'on': 2026-12-01\n"
    assert load_yaml(written) == {"n": texts, "on": "2026-12-01"}
    assert yaml.safe_load(written)["n"] == texts


def test_the_writer_refuses_a_moment() -> None:
    """The dumper refuses a moment, which PyYAML would write with a space."""
    with pytest.raises(yaml.representer.RepresenterError, match="as a string"):
        dump_yaml({"at": datetime.datetime(2026, 12, 31, 10)})


@pytest.mark.parametrize("identifier", ["no", "on", "y", "2024", "1e5", "0o17"])
def test_a_target_reads_back_as_its_mapping(identifier: str) -> None:
    """A target written in flow form reads back as its mapping, whatever its identifier."""
    target = Target("lab", identifier, None)
    assert load_yaml(str(target)) == {"repository": "lab", "id": identifier}
    assert yaml.safe_load(str(target)) == {"repository": "lab", "id": identifier}
