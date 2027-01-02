"""
The reading and the writing of YAML under the YAML scalars specification.

Two versions of YAML resolve a plain scalar by different rules: YAML 1.1, which PyYAML follows,
reads the plain ``on`` as the boolean true, whereas the core schema of YAML 1.2 reads it as a
string. Every YAML read of Anagraphe goes through :func:`load_yaml`, :func:`compose_yaml` or
:func:`compose_all_yaml`, whose loader resolves a plain scalar by the core schema, so that a file
reads as the same data in every reader of the core schema. Every YAML write of Anagraphe writes a
string through :func:`scalar` or :func:`dump_yaml`, which leave a string plain only when
:func:`reads_alike` holds for it.

The specification ``docs/specification/yaml-scalars.md`` states the rule of reading, the rule of
writing and its exemption. YAML 1.1 has two sources of types, the type repository
(https://yaml.org/type/) and PyYAML, and a plain scalar reads alike only when the core schema gives
it the reading of each source: PyYAML omits the booleans ``y`` and ``n`` of the repository and reads
``-.5`` as a string, whereas the repository omits the floats with ``_`` after the point, such as
``1.5_0``. The written form of a string follows the conditions of the specification on its
characters, with no parser, so that both read sides write each string alike.
"""

from __future__ import annotations

import datetime
import json
import math
import re
from collections.abc import Iterator
from typing import Any

import yaml

#: The tags of the core schema of YAML 1.2, which are those of the YAML 1.1 types.
NULL_TAG = "tag:yaml.org,2002:null"
BOOL_TAG = "tag:yaml.org,2002:bool"
INT_TAG = "tag:yaml.org,2002:int"
FLOAT_TAG = "tag:yaml.org,2002:float"
STR_TAG = "tag:yaml.org,2002:str"
SEQ_TAG = "tag:yaml.org,2002:seq"
MAP_TAG = "tag:yaml.org,2002:map"
TIMESTAMP_TAG = "tag:yaml.org,2002:timestamp"

#: The seven tags of the core schema; a reader refuses an explicit tag outside them.
CORE_TAGS = frozenset({NULL_TAG, BOOL_TAG, INT_TAG, FLOAT_TAG, STR_TAG, SEQ_TAG, MAP_TAG})

# The plain scalars of the core schema, section 10.3.2 of YAML 1.2.2. Each pattern admits the
# whole text: ``\Z`` refuses the final line break that ``$`` would admit.
_CORE_NULL = re.compile(r"(?:null|Null|NULL|~|)\Z")
_CORE_BOOL = re.compile(r"(?:true|True|TRUE|false|False|FALSE)\Z")
_CORE_INT = re.compile(r"(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)\Z")
_CORE_FLOAT = re.compile(
    r"(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
    r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))\Z"
)
#: The resolvers of the core schema: each tag, its pattern, and the first characters of the plain
#: scalars that the pattern admits, by which PyYAML indexes its resolvers; the empty text names the
#: empty scalar. An integer precedes a float, whose pattern also admits the digits of an integer.
_CORE_RESOLVERS = (
    (NULL_TAG, _CORE_NULL, ["~", "n", "N", ""]),
    (BOOL_TAG, _CORE_BOOL, list("tTfF")),
    (INT_TAG, _CORE_INT, list("-+0123456789")),
    (FLOAT_TAG, _CORE_FLOAT, list("-+.0123456789")),
)

# The plain scalars of the YAML 1.1 types of the type repository, in its verbatim patterns.
_Y11_NULL = re.compile(r"(?:~|null|Null|NULL|)\Z")
_Y11_BOOL = re.compile(
    r"(?:y|Y|yes|Yes|YES|n|N|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)\Z"
)
# The booleans of PyYAML, which omits the letters of the repository.
_PYYAML_BOOL = re.compile(
    r"(?:yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)\Z"
)
_Y11_TRUE = frozenset({"y", "yes", "true", "on"})
_Y11_INT_BASE_2 = re.compile(r"[-+]?0b[0-1_]+\Z")
_Y11_INT_BASE_8 = re.compile(r"[-+]?0[0-7_]+\Z")
_Y11_INT_BASE_10 = re.compile(r"[-+]?(?:0|[1-9][0-9_]*)\Z")
_Y11_INT_BASE_16 = re.compile(r"[-+]?0x[0-9a-fA-F_]+\Z")
_Y11_INT_BASE_60 = re.compile(r"[-+]?[1-9][0-9_]*(?::[0-5]?[0-9])+\Z")
_Y11_FLOAT_BASE_10 = re.compile(r"[-+]?(?:[0-9][0-9_]*)?\.[0-9.]*(?:[eE][-+][0-9]+)?\Z")
_Y11_FLOAT_BASE_60 = re.compile(r"[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*\Z")
_Y11_FLOAT_INF = re.compile(r"[-+]?\.(?:inf|Inf|INF)\Z")
_Y11_FLOAT_NAN = re.compile(r"\.(?:nan|NaN|NAN)\Z")
# The floats of base 10 of PyYAML, whose pattern differs from that of the repository: ``_`` may
# separate digits after the point, as in ``1.5_0``, and a point without a digit before it takes no
# sign and precedes a digit, so that ``-.5`` and ``._0`` are strings.
_PYYAML_FLOAT_BASE_10 = re.compile(
    r"(?:[-+]?[0-9][0-9_]*\.[0-9_]*(?:[eE][-+][0-9]+)?|\.[0-9][0-9_]*(?:[eE][-+][0-9]+)?)\Z"
)
_Y11_TIMESTAMP = re.compile(
    r"(?:[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]"
    r"|[0-9][0-9][0-9][0-9]-[0-9][0-9]?-[0-9][0-9]?(?:[Tt]|[ \t]+)[0-9][0-9]?:[0-9][0-9]:[0-9][0-9]"
    r"(?:\.[0-9]*)?(?:[ \t]*Z|[-+][0-9][0-9]?(?::[0-9][0-9])?)?)\Z"
)

# The two forms of ISO 8601 that the exemption of the specification leaves plain: a day, and a
# moment in the extended form with a T, whole seconds and a numeric offset or none.
_EXEMPT_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
_EXEMPT_MOMENT = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[-+][0-9]{2}:[0-9]{2})?\Z"
)

#: The characters that a single-quoted scalar cannot hold, so that a string holding one goes in
#: double quotes: the characters outside the printable set of YAML, the byte order mark, and the
#: line breaks of YAML 1.1, which a quoted scalar folds.
_UNQUOTABLE = re.compile(
    "[^\x09\x20-\x7e\xa0-\u2027\u202a-\ud7ff\ue000-\ufefe\uff00-\ufffd\U00010000-\U0010ffff]"
)
#: The indicators on which a plain string cannot open.
_INDICATORS = frozenset(",[]{}#&*!|>'\"%@`")
#: The indicators on which a plain string opens only before a character other than a space.
_LEADING_INDICATORS = frozenset("-?:")
#: The characters that a plain string cannot hold inside a flow collection.
_FLOW_INDICATORS = frozenset(",[]{}?")
#: The characters after the name of an anchor or an alias that end the name for PyYAML and
#: belong to the name for the grammar of YAML 1.2.
_NAME_CONTINUATIONS = frozenset("?:%@`")


def core_reading(text: str) -> tuple[str, Any]:
    """Return the tag and the value of a plain scalar under the core schema of YAML 1.2.

    Examples
    --------
    >>> core_reading("0o17"), core_reading("on")
    (('tag:yaml.org,2002:int', 15), ('tag:yaml.org,2002:str', 'on'))
    >>> core_reading("1e5")
    ('tag:yaml.org,2002:float', 100000.0)
    """
    if _CORE_NULL.match(text):
        return NULL_TAG, None
    if _CORE_BOOL.match(text):
        return BOOL_TAG, text.lower() == "true"
    if _CORE_INT.match(text):
        return INT_TAG, _core_int(text)
    if _CORE_FLOAT.match(text):
        return FLOAT_TAG, _core_float(text)
    return STR_TAG, text


def repository_reading(text: str) -> tuple[str, Any]:
    """Return the tag and the value of a plain scalar under the YAML 1.1 types of the type
    repository, a timestamp, a merge key and a default value included.

    The value follows the base of the pattern: the octal ``017`` is 15 and the base-60 ``10:00`` is
    600. A form of the float pattern that names no number, such as ``.`` or ``1.2.3``, reads as a
    string, as PyYAML reads it. A timestamp has its text as value.

    Examples
    --------
    >>> repository_reading("y"), repository_reading("017")
    (('tag:yaml.org,2002:bool', True), ('tag:yaml.org,2002:int', 15))
    >>> repository_reading("10:00"), repository_reading("-.5")
    (('tag:yaml.org,2002:int', 600), ('tag:yaml.org,2002:float', -0.5))
    >>> repository_reading("1.2.3"), repository_reading("1.5_0")
    (('tag:yaml.org,2002:str', '1.2.3'), ('tag:yaml.org,2002:str', '1.5_0'))
    """
    return _yaml11_reading(text, _Y11_BOOL, _Y11_FLOAT_BASE_10)


def pyyaml_reading(text: str) -> tuple[str, Any]:
    """Return the tag and the value of a plain scalar under the YAML 1.1 types of PyYAML, a
    timestamp, a merge key and a default value included.

    PyYAML omits the booleans ``y`` and ``n``, reads ``_`` between digits after the point, and
    reads a point without a digit before it only without a sign and before a digit.

    Examples
    --------
    >>> pyyaml_reading("y"), pyyaml_reading("1.5_0")
    (('tag:yaml.org,2002:str', 'y'), ('tag:yaml.org,2002:float', 1.5))
    >>> pyyaml_reading("-.5"), pyyaml_reading("<<")
    (('tag:yaml.org,2002:str', '-.5'), ('tag:yaml.org,2002:merge', '<<'))
    """
    return _yaml11_reading(text, _PYYAML_BOOL, _PYYAML_FLOAT_BASE_10)


def _yaml11_reading(
    text: str, booleans: re.Pattern[str], floats: re.Pattern[str]
) -> tuple[str, Any]:
    """Return the reading of a plain scalar under one source of the YAML 1.1 types, which differ in
    their booleans and their floats of base 10; a float that names no number reads as a string."""
    if _Y11_NULL.match(text):
        return NULL_TAG, None
    if booleans.match(text):
        return BOOL_TAG, text.lower() in _Y11_TRUE
    integer = _yaml11_int(text)
    if integer is not None:
        return INT_TAG, integer
    if (
        floats.match(text)
        or _Y11_FLOAT_BASE_60.match(text)
        or _Y11_FLOAT_INF.match(text)
        or _Y11_FLOAT_NAN.match(text)
    ):
        value = _yaml11_float(text)
        if value is not None:
            return FLOAT_TAG, value
    if _Y11_TIMESTAMP.match(text):
        return TIMESTAMP_TAG, text
    if text == "<<":
        return "tag:yaml.org,2002:merge", text
    if text == "=":
        return "tag:yaml.org,2002:value", text
    return STR_TAG, text


def reads_alike(text: str) -> bool:
    """Return whether a plain scalar reads as the same type and value under the core schema of YAML
    1.2 and under each source of the YAML 1.1 types, as the YAML scalars specification states.

    The two sources are the type repository and PyYAML, so ``y`` reads apart by the repository,
    and ``1.5_0`` and ``-.5`` read apart by PyYAML. A day ``YYYY-MM-DD``, and a moment
    ``YYYY-MM-DDThh:mm:ss`` with a numeric offset ``+hh:mm`` or ``-hh:mm`` or none, read alike when
    they name a valid date, by the exemption of the specification. Any other timestamp of YAML 1.1
    reads apart.

    Parameters
    ----------
    text : str
        The text of one plain scalar, as a file writes it without quotes.

    Returns
    -------
    bool
        True when a writer may write the string plain, as far as its type is concerned.

    Examples
    --------
    >>> [reads_alike(text) for text in ("on", "n", "10:00", "017", "0o17", "1_000", "1e5")]
    [False, False, False, False, False, False, False]
    >>> [reads_alike(text) for text in ("-.5", "1.5_0", "<<", "=", "2026-12-31 10:00:00")]
    [False, False, False, False, False]
    >>> [reads_alike(text) for text in ("0x1F", ".inf", ".nan", "true", "12", "1.5", "lab")]
    [True, True, True, True, True, True, True]
    >>> [reads_alike(text) for text in (".", "..", "1.2.3")]
    [True, True, True]
    >>> reads_alike("2026-12-01"), reads_alike("2026-12-31T10:00:00+01:00")
    (True, True)
    >>> reads_alike("2026-12-31T10:00:00Z"), reads_alike("2026-02-30")
    (False, False)
    """
    core = core_reading(text)
    return all(
        _same(reading, core, text) for reading in (repository_reading(text), pyyaml_reading(text))
    )


def _same(reading: tuple[str, Any], core: tuple[str, Any], text: str) -> bool:
    """Return whether the reading of one source of the YAML 1.1 types carries the data of the
    reading of the core schema, under the exemption of a valid day and of a valid moment."""
    (old_tag, old_value), (new_tag, new_value) = reading, core
    if old_tag == TIMESTAMP_TAG:
        return new_tag == STR_TAG and _exempt(text)
    if old_tag != new_tag:
        return False
    if old_tag == FLOAT_TAG and _is_nan(old_value) and _is_nan(new_value):
        return True
    return bool(old_value == new_value)


def scalar(text: str, *, flow: bool = True) -> str:
    """Return the written form of a string, as a key or a value of a YAML file.

    The string stays plain when the core schema reads it as a string, when :func:`reads_alike`
    holds for it, and when its characters meet the conditions of the specification on a plain
    string, those of a flow collection included unless ``flow`` is false. Otherwise, it is written
    in single quotes, or in double quotes with the escapes of JSON when it holds a line break, a
    byte order mark or a character outside the printable set of YAML.

    Parameters
    ----------
    text : str
        The string to write.
    flow : bool
        Whether the string may be written inside a flow collection, between brackets or braces.
        The default holds in every position; a writer of block collections only passes false, so
        that a comma or a bracket does not quote the string.

    Returns
    -------
    str
        The text of the scalar, which every reader of YAML 1.1 or of the core schema reads as the
        string.

    Examples
    --------
    >>> scalar("lab"), scalar("on"), scalar("017"), scalar("a, b"), scalar("'a'")
    ('lab', "'on'", "'017'", "'a, b'", "'''a'''")
    >>> print(scalar("two\\nlines"))
    "two\\nlines"
    >>> scalar("2026-12-01"), scalar("")
    ('2026-12-01', "''")
    >>> scalar("a, b", flow=False), scalar("[x]", flow=False), scalar("on", flow=False)
    ('a, b', "'[x]'", "'on'")
    >>> scalar("?x", flow=False), scalar("?x"), scalar("a:b"), scalar("a: b")
    ('?x', "'?x'", 'a:b', "'a: b'")
    """
    if core_reading(text)[0] == STR_TAG and reads_alike(text) and _plain_form(text, flow):
        return text
    if not _UNQUOTABLE.search(text):
        return "'" + text.replace("'", "''") + "'"
    return _double_quoted(text)


class CoreLoader(yaml.SafeLoader):  # pylint: disable=too-many-ancestors
    """A safe loader of PyYAML resolving each plain scalar by the core schema of YAML 1.2.

    The loader constructs no Python object other than the values of the core schema: None,
    booleans, integers, floats, strings, lists and dictionaries. It refuses a node under an
    explicit tag outside the seven tags of the core schema, such as ``!!set`` or ``!!timestamp``,
    and the name of an anchor or an alias that PyYAML ends where the grammar of YAML 1.2 goes on,
    as in ``&a:``. A scalar under the non-specific tag ``!`` reads as a string, as YAML 1.2 reads it.
    """

    yaml_implicit_resolvers: dict[str | None, list[tuple[str, re.Pattern[str]]]] = {}

    def compose_scalar_node(self, anchor: Any) -> yaml.ScalarNode:
        """Return the next scalar node, the non-specific tag ``!`` read as ``!!str``.

        PyYAML resolves a scalar under ``!`` as a plain scalar, so ``! 12`` would read as an
        integer; YAML 1.2 gives it the tag of a string.
        """
        # The stubs of PyYAML leave the method untyped.
        event = self.peek_event()  # type: ignore[no-untyped-call]
        if event.tag == "!":
            event.tag = STR_TAG
        node: yaml.ScalarNode = super().compose_scalar_node(anchor)
        return node

    def compose_node(self, parent: yaml.Node | None, index: Any) -> yaml.Node:
        """Return the next node, refused when its tag lies outside the core schema."""
        node = super().compose_node(parent, index)
        assert node is not None
        if node.tag not in CORE_TAGS:
            prefix = "tag:yaml.org,2002:"
            shown = "!!" + node.tag[len(prefix) :] if node.tag.startswith(prefix) else node.tag
            raise yaml.composer.ComposerError(
                None,
                None,
                f"the tag {shown} lies outside the core schema of YAML 1.2",
                node.start_mark,
            )
        return node

    def scan_anchor(self, TokenClass: Any) -> Any:  # pylint: disable=invalid-name
        """Return the token of an anchor or an alias, refused when YAML 1.2 reads a longer name."""
        start_mark = self.get_mark()
        # The stubs of PyYAML leave the method untyped.
        token = super().scan_anchor(TokenClass)  # type: ignore[no-untyped-call]
        if self.peek() in _NAME_CONTINUATIONS:
            raise yaml.scanner.ScannerError(
                "while scanning the name of an anchor or an alias",
                start_mark,
                f"found {self.peek()!r}, which YAML 1.2 reads as a character of the name",
                self.get_mark(),
            )
        return token


def _construct_null(loader: yaml.SafeLoader, node: yaml.ScalarNode) -> None:
    """Return None for a null of the core schema."""
    _core_scalar(loader, node, _CORE_NULL, "null")


def _construct_bool(loader: yaml.SafeLoader, node: yaml.ScalarNode) -> bool:
    """Return the boolean of the core schema that a node writes."""
    return _core_scalar(loader, node, _CORE_BOOL, "boolean").lower() == "true"


def _construct_int(loader: yaml.SafeLoader, node: yaml.ScalarNode) -> int:
    """Return the integer of the core schema that a node writes."""
    return _core_int(_core_scalar(loader, node, _CORE_INT, "integer"))


def _construct_float(loader: yaml.SafeLoader, node: yaml.ScalarNode) -> float:
    """Return the float of the core schema that a node writes."""
    return _core_float(_core_scalar(loader, node, _CORE_FLOAT, "float"))


for _tag, _pattern, _first in _CORE_RESOLVERS:
    CoreLoader.add_implicit_resolver(_tag, _pattern, _first)
CoreLoader.add_constructor(NULL_TAG, _construct_null)
CoreLoader.add_constructor(BOOL_TAG, _construct_bool)
CoreLoader.add_constructor(INT_TAG, _construct_int)
CoreLoader.add_constructor(FLOAT_TAG, _construct_float)


def load_yaml(text: str) -> Any:
    """Return the data of one YAML document, each plain scalar read by the core schema of YAML 1.2.

    Parameters
    ----------
    text : str
        The text of the document.

    Returns
    -------
    Any
        The data: None, a boolean, an integer, a float, a string, a list or a dictionary.

    Raises
    ------
    yaml.YAMLError
        If the text is not one YAML document, an explicit tag lies outside the core schema or names
        a value outside its type, or the name of an anchor or an alias holds a character that
        PyYAML and YAML 1.2 read apart.

    Examples
    --------
    >>> load_yaml("a: on\\nb: 2026-12-01\\nc: 0o17\\nd: 017\\ne: true\\n")
    {'a': 'on', 'b': '2026-12-01', 'c': 15, 'd': 17, 'e': True}
    """
    # The loader derives from SafeLoader, so it constructs no arbitrary Python object.
    return yaml.load(text, Loader=CoreLoader)  # nosec B506


def compose_yaml(text: str) -> yaml.Node | None:
    """Return the node tree of one YAML document, each plain scalar tagged by the core schema; None
    when the text holds no document.

    Raises
    ------
    yaml.YAMLError
        If the text is not one YAML document.

    Examples
    --------
    >>> [(key.tag, value.tag) for key, value in compose_yaml("on: 1\\n").value]
    [('tag:yaml.org,2002:str', 'tag:yaml.org,2002:int')]
    """
    node: yaml.Node | None = yaml.compose(text, Loader=CoreLoader)
    return node


def compose_all_yaml(text: str) -> Iterator[yaml.Node]:
    """Yield the node tree of each document of a YAML stream, each plain scalar tagged by the core
    schema.

    Raises
    ------
    yaml.YAMLError
        If the text is not a YAML stream, when the stream is read.
    """
    yield from yaml.compose_all(text, Loader=CoreLoader)


class _PortableDumper(yaml.SafeDumper):  # pylint: disable=too-many-ancestors
    """A safe dumper of PyYAML writing a string plain only when :func:`scalar` leaves it plain.

    The emitter, not the representer, quotes the string, so that the style of each collection stays
    the one that PyYAML chooses for its items.
    """

    def choose_scalar_style(self) -> str:
        """Return the style of the current scalar, quoting a string that cannot stay plain."""
        style: str = super().choose_scalar_style()
        event = self.event
        if style == "" and isinstance(event, yaml.ScalarEvent) and event.tag == STR_TAG:
            if scalar(event.value, flow=self.flow_level > 0) != event.value:
                assert self.analysis is not None
                return "'" if self.analysis.allow_single_quoted else '"'
        return style


def _refuse_moment(dumper: yaml.SafeDumper, data: datetime.datetime) -> yaml.ScalarNode:
    """Refuse a moment, which PyYAML writes with a space, outside the exemption of the rule."""
    raise yaml.representer.RepresenterError(f"write the moment {data} as a string", data)


_PortableDumper.add_representer(datetime.datetime, _refuse_moment)


def dump_yaml(data: Any, **options: Any) -> str:
    """Return the YAML text of data, each string written by the rule of :func:`scalar`.

    The data holds None, booleans, integers, floats, strings, days, lists and dictionaries. An
    integer, a float, a boolean, None and a day of ``datetime.date`` are written in forms that
    both readers read alike. A moment of ``datetime.datetime`` is refused, since PyYAML writes it
    with a space; the caller writes it as a string. The options are those of ``yaml.dump``, such
    as ``sort_keys``.

    Raises
    ------
    yaml.representer.RepresenterError
        If the data holds a moment, or an object outside these types.

    Examples
    --------
    >>> print(dump_yaml({"on": "y", "id": "lab", "n": 17}, default_flow_style=True), end="")
    {id: lab, 'n': 17, 'on': 'y'}
    """
    text: str = yaml.dump(data, Dumper=_PortableDumper, **options)
    return text


def _core_scalar(
    loader: yaml.SafeLoader, node: yaml.ScalarNode, pattern: re.Pattern[str], name: str
) -> str:
    """Return the text of a scalar node, checked against a pattern of the core schema."""
    text = str(loader.construct_scalar(node))
    if not pattern.match(text):
        raise yaml.constructor.ConstructorError(
            None, None, f"{text!r} is no {name} of the core schema of YAML 1.2", node.start_mark
        )
    return text


def _core_int(text: str) -> int:
    """Return the value of an integer of the core schema."""
    if text.startswith("0o"):
        return int(text[2:], 8)
    if text.startswith("0x"):
        return int(text[2:], 16)
    return int(text, 10)


def _core_float(text: str) -> float:
    """Return the value of a float of the core schema."""
    lowered = text.lower()
    if lowered.endswith(".inf"):
        return -math.inf if text.startswith("-") else math.inf
    if lowered == ".nan":
        return math.nan
    return float(text)


def _yaml11_int(text: str) -> int | None:
    """Return the value of an integer of the YAML 1.1 types, None for another text."""
    bases = ((_Y11_INT_BASE_2, 2), (_Y11_INT_BASE_8, 8), (_Y11_INT_BASE_16, 16))
    sign, body = (-1, text[1:]) if text[:1] == "-" else (1, text.lstrip("+"))
    if _Y11_INT_BASE_10.match(text):
        return sign * int(body.replace("_", "") or "0", 10)
    for pattern, base in bases:
        if pattern.match(text):
            digits = body.replace("_", "")
            return sign * int(digits[2 if base != 8 else 1 :] or "0", base)
    if _Y11_INT_BASE_60.match(text):
        return sign * _sexagesimal(body.split(":"))
    return None


def _yaml11_float(text: str) -> float | None:
    """Return the value of a float of the YAML 1.1 types; None when the text names no number."""
    if _Y11_FLOAT_NAN.match(text):
        return math.nan
    if _Y11_FLOAT_INF.match(text):
        return -math.inf if text.startswith("-") else math.inf
    sign, body = (-1, text[1:]) if text[:1] == "-" else (1, text.lstrip("+"))
    if ":" in body:
        *whole, last = body.split(":")
        return sign * (_sexagesimal([*whole, "0"]) + float(last.replace("_", "")))
    try:
        return sign * float(body.replace("_", ""))
    except ValueError:
        return None


def _sexagesimal(parts: list[str]) -> int:
    """Return the value of the parts of a base-60 number, the first with its separators."""
    value = 0
    for part in parts:
        value = value * 60 + int(part.replace("_", ""))
    return value


def _is_nan(value: Any) -> bool:
    """Whether a value is the float NaN."""
    return isinstance(value, float) and math.isnan(value)


def _exempt(text: str) -> bool:
    """Whether a YAML 1.1 timestamp lies in a form of the exemption and names a valid date."""
    try:
        if _EXEMPT_DAY.match(text):
            datetime.date.fromisoformat(text)
            return True
        if _EXEMPT_MOMENT.match(text):
            datetime.datetime.fromisoformat(text)
            return True
    except ValueError:
        return False
    return False


def _plain_form(text: str, flow: bool) -> bool:
    """Whether the characters of a string meet the conditions of the specification on a plain
    string, those of a flow collection included when ``flow`` holds."""
    if not text or text[0] == " " or text[-1] == " ":
        return False
    if "\t" in text or _UNQUOTABLE.search(text):
        return False
    if text[0] in _INDICATORS or text[:3] in ("---", "..."):
        return False
    if text[0] in _LEADING_INDICATORS and text[1:2] in ("", " "):
        return False
    if ": " in text or " #" in text or text.endswith(":"):
        return False
    return not flow or (text[0] != ":" and _FLOW_INDICATORS.isdisjoint(text))


def _double_quoted(text: str) -> str:
    """Return a string in double quotes, with the escapes of JSON and the escape ``\\u`` of each
    character that YAML cannot hold unescaped."""
    escaped = json.dumps(text, ensure_ascii=False)
    return _UNQUOTABLE.sub(lambda found: f"\\u{ord(found.group()):04x}", escaped)
