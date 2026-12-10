"""
The keys that a JSON Schema declares for one mapping, by an explicit walk of the schema.

A schema declares a key of a mapping when a node applied to the mapping names it. The walk applies
the nodes in this way, whatever the values of the mapping, except where a keyword selects
subschemas by matching:

- ``properties`` declares the keys that it names;
- ``patternProperties`` declares the keys that one of its patterns matches;
- ``additionalProperties`` and ``unevaluatedProperties``, unless ``false``, declare every key;
- ``dependentSchemas`` applies the subschema of each key that the mapping holds;
- ``allOf`` applies each subschema, and ``$ref`` the node that it names;
- ``anyOf`` applies each subschema that the mapping matches, and ``oneOf`` its subschema when
  exactly one matches;
- ``if`` and ``then`` apply when the mapping matches ``if``, and ``else`` applies otherwise.

``not`` declares no key. The walk reads the keys of a schema alone, and validates the mapping only
to select the subschemas of ``anyOf``, ``oneOf`` and ``if``. A value that breaks a subschema of
``allOf``, of a ``$ref`` or of ``properties`` therefore leaves its key declared.

Examples
--------
>>> walk = KeyWalk(lambda reference, base: None,
...                lambda base: Draft202012Validator({}))
>>> schema = {"properties": {"role": {}},
...           "allOf": [{"properties": {"date": {"type": "string"}}}],
...           "anyOf": [{"properties": {"role": {"const": "index"}, "goals": {}}},
...                     {"properties": {"role": {"const": "talk"}, "day": {}}}]}
>>> sorted(walk.declared(schema, "", {"role": "index", "date": 5, "goals": 1, "day": 2}))
['date', 'goals', 'role']
"""

from __future__ import annotations

import datetime
import re
from typing import Any, Callable, Mapping

from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

#: Return the node named by a ``$ref``, read from the schema at a base, with the base of that node;
#: None when the reference names no node.
Resolve = Callable[[str, str], "tuple[Any, str] | None"]
#: Return a validator whose references resolve from the schema at a base.
ValidatorFor = Callable[[str], Draft202012Validator]


def normalized(value: Any) -> Any:
    """Return a frontmatter value as JSON Schema reads it: each date in ISO form, at every depth,
    and each key of a mapping as text.

    Examples
    --------
    >>> normalized({2024: [datetime.date(2001, 2, 3)]})
    {'2024': ['2001-02-03']}
    """
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, Mapping):
        return {str(key): normalized(item) for key, item in value.items()}
    if isinstance(value, list):
        return [normalized(item) for item in value]
    return value


class KeyWalk:
    """Walk a schema for the keys that it declares for one mapping.

    Parameters
    ----------
    resolve
        The resolution of a ``$ref`` from the base of the node that holds it.
    validator_for
        The validator that matches the mapping against a subschema read from a base.
    """

    def __init__(self, resolve: Resolve, validator_for: ValidatorFor) -> None:
        self.resolve = resolve
        self.validator_for = validator_for

    def declared(self, schema: Any, base: str, data: Mapping[str, Any]) -> frozenset[str]:
        """Return the keys of ``data`` that ``schema``, read from ``base``, declares.

        Raises
        ------
        LookupError
            If a ``$ref`` names no node.
        """
        found: set[str] = set()
        self._walk(schema, base, data, found, set())
        return frozenset(found)

    def _matches(self, schema: Any, base: str, data: Mapping[str, Any]) -> bool:
        """Whether the mapping matches a subschema read from a base."""
        return bool(self.validator_for(base).evolve(schema=schema).is_valid(data))

    def _walk(
        self,
        node: Any,
        base: str,
        data: Mapping[str, Any],
        found: set[str],
        visited: set[tuple[str, int]],
    ) -> None:
        """Add to ``found`` the keys that a node declares, then walk the nodes that it applies."""
        if node is True:
            found.update(data)
        if not isinstance(node, Mapping) or (base, id(node)) in visited:
            return
        visited.add((base, id(node)))
        properties = node.get("properties")
        if isinstance(properties, Mapping):
            found.update(key for key in data if key in properties)
        patterns = node.get("patternProperties")
        if isinstance(patterns, Mapping):
            found.update(
                key for key in data if any(re.search(str(pattern), key) for pattern in patterns)
            )
        for keyword in ("additionalProperties", "unevaluatedProperties"):
            if keyword in node and node[keyword] is not False:
                found.update(data)
        applied: list[Any] = list(node.get("allOf", ()))
        dependent = node.get("dependentSchemas")
        if isinstance(dependent, Mapping):
            applied += [subschema for key, subschema in dependent.items() if key in data]
        applied += [
            subschema for subschema in node.get("anyOf", ()) if self._matches(subschema, base, data)
        ]
        matching = [
            subschema for subschema in node.get("oneOf", ()) if self._matches(subschema, base, data)
        ]
        if len(matching) == 1:
            applied += matching
        if "if" in node:
            if self._matches(node["if"], base, data):
                applied += [node["if"], node.get("then", {})]
            else:
                applied.append(node.get("else", {}))
        for subschema in applied:
            self._walk(subschema, base, data, found, visited)
        reference = node.get("$ref")
        if isinstance(reference, str):
            target = self.resolve(reference, base)
            if target is None:
                raise LookupError(f"{base}: $ref {reference} names no schema node")
            self._walk(target[0], target[1], data, found, visited)
