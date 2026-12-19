# ADR 0018: References within one record

**Status**: Accepted by the researcher on 2026-12-19. The researcher ratified three points:

- an entry of `x-units` names the units of arrays nested in the items of another array;
- the check reports a unit identifier repeated in one record;
- a keyword declares a field whose values name fields of the same record.

The drafter derived the remaining rules from these points and from accepted records. The researcher has
not ratified them separately:

- an entry of `x-units` admits the wildcard `[*]`, and rejects the wildcard `*`;
- the kind `duplicate-unit`, an error, and its places;
- the name `x-own-field`, its only value `true`, and the kinds `invalid-own-field-declaration` and
  `unknown-field-reference`;
- a value of `x-own-field` is resolved in the record rather than in its schema.

---

## Problem Statement

A record often refers to its own content. For example, a move of a conversation answers an earlier
move, and a decision of a project specification names the fields that it fixes. Three defects of such
references escaped the check:

- an entry of `x-units` named an array by one path, so no entry could name the moves nested in every
  message of a correspondence;
- no keyword declared that a value names a field of its record;
- a repeated unit identifier was reported only when a target named it, so a reference inside the record
  could name two units without a finding.

The vault Geonexus kept its own code to detect them.

**Questions to be addressed**:

1. How does a schema name the units of arrays nested in the items of another array?
2. When does the check report a unit identifier that two units hold?
3. How does a schema declare that a value names a field of its own record?

---

## Decision Drivers

- **No duplication**: the schema of a contract declares each reference once, and no consumer holds a
  second copy of the resolution.
- **Uniformity**: every path of a declaration follows the field-path specification, in Python and in
  TypeScript.
- **Decidability**: each finding follows from the record and its schema alone.
- **Robustness**: a defect is reported where it is written, before a reference depends on it.

---

## Considered Options

1. **Checks of the consumer**: each repository resolves these references in its own checker.
2. **Units in scope by nesting**: a value names the units of the innermost enclosing array, without a
   path.
3. **Wildcard in `x-units`**: an entry may hold the wildcard `[*]` of a field-path pattern.
4. **Own fields read against the schema**: a value of `x-own-field` names a property that the schema
   declares, whether or not the record holds it.
5. **Own fields read against the record**: a value of `x-own-field` names a node of the record.

---

## Analysis of Options

- **Checks of the consumer**: Anagraphe is unchanged, but each repository copies the reading of the
  units and of the field paths.
- **Units in scope by nesting**: a move of one message could name only the moves of that message.
  However, the scope depends on the place of the citing field, whereas every other entry is read from
  the root of the record, and an editorial note outside the message has no enclosing array.
- **Wildcard in `x-units`**: the grammar of the field-path patterns already exists in both read sides.
  The entry admits the units of every item, so a schema cannot limit a move to its own message. The
  units of a record share one namespace, so the named unit is nevertheless unique.
- **Own fields read against the schema**: a path may name a field that the record omits. The check would
  accept a reference to absent content.
- **Own fields read against the record**: the reference reaches content that the record holds. A field
  that the record drops makes each path naming it a finding, which is the defect to report.

---

## Conclusions

### Decision

**Chosen options**: the wildcard in `x-units`, and the own fields read against the record.

- An entry of `x-units` admits the wildcard `[*]`, which steps into every item of an array. The wildcard
  `*` remains invalid, since the values of a mapping under undeclared keys are no units.
- A unit identifier that two units of one record hold is `duplicate-unit`, an error, reported at each
  declared unit, or once at the record when only block anchors hold it. The kind `ambiguous-unit`
  remains for a target, whose record may belong to another repository.
- The keyword `x-own-field: true` makes each string of a field the field path of a node of its record.
  A string naming no node is `unknown-field-reference`.

**Discarded options**: the checks of the consumer, the scope by nesting, and the reading against the
schema.

### Final Answers

1. An entry of `x-units` holds the wildcard `[*]`, such as `messages[*].moves`.
2. The check reports the repetition at the record that holds it, whether or not a target names the unit.
3. The schema declares `x-own-field: true` on the field.

---

## Implications

- **Existing records**: a record holding one identifier twice, such as a question and a decision of the
  same name, or a note repeating a block anchor, now fails the check.
- **Read sides**: the Python and TypeScript read sides expose the pattern of each entry, the repeated
  units, and the unknown fields. The conformance cases of `specs/conformance/targets.yml` fix the
  readings.
- **Order of the units**: the keyword states no order, so a rule such as "a move names an earlier move"
  remains a check of the domain.

---

## See Also

### Related Decisions

- [ADR 0006](0006-logical-targets.md): Extends. The units and their identifiers are those of ADR 0006.
- [ADR 0008](0008-field-paths.md): Depends on. The entries of `x-units` and the values of `x-own-field`
  follow its grammar.
- [ADR 0004](0004-findings-output.md): Relates to. The new kinds join the stable kinds that ADR 0004
  keeps for the baselines.
