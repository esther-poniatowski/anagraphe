"""The character spans of declared YAML metadata paths."""

import pytest

from anagraphe_read._core.metadata import TOP, Source, SourceKind


@pytest.mark.parametrize(
    ("text", "path", "expected"),
    [
        pytest.param("- id: first\n", TOP, [(0, 12)], id="sequence-top"),
        pytest.param("- id: first\n", "metadata.id", [], id="sequence-root"),
        pytest.param("metadata: [{id: first}]\n", "metadata.id", [], id="sequence-child"),
        pytest.param("metadata: first\n", "metadata.id", [], id="scalar-child"),
        pytest.param(
            "metadata: {entry: {id: first}}\n",
            "metadata.entry",
            [(18, 29)],
            id="mapping-child",
        ),
    ],
)
def test_yaml_region(text: str, path: str, expected: list[tuple[int, int]]) -> None:
    """A path spans its node and can descend only through mappings."""
    assert Source(SourceKind.YAML, (path,)).region(text) == expected
