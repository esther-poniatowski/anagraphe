# ADR 0021: Path fields of records

**Status**: Accepted by the researcher on 2026-12-24. The researcher ratified five points:

- the keyword `x-path` sits on the schema node of a string field: on a property node, on the `items` of an array of strings, or on a definition reached through `$ref`;
- its value is one path style of the conventions: `root`, `relative`, `absolute`, `shortest`, `document`, or `{base: folder}`;
- a value may carry a fragment after `#`, resolved like the fragments of the other syntaxes;
- the check of the references reads the marked fields of each record whose binding key names a contract of the schema registry;
- each value is a reference of one built-in syntax, subject to the settings `unresolved`, `enabled`, `unlinkable` and `conventions`, like the references of the other syntaxes.

The researcher approved on 2026-12-24 the following rules, which replace rules of the first draft:

- `anagraphe move` rewrites a marked value in the styles of its mark, as the check resolves the value, rather than in the first style naming its file;
- a rule of `conventions` governs the syntax `record-path` only when the `syntaxes` of its condition name it, as an entry of `unlinkable` does, so a rule that sets `format` and names no syntax leaves the syntax out;
- a value that names its file only under a style other than the styles of its mark is reported as `convention`, as a value outside the styles of the conventions is, rather than as `broken`.

The drafter derived the remaining rules from these points and from accepted records. The researcher has not ratified them separately:

- the name of the syntax, `record-path`, its default reading of every note, YAML, JSON and TOML file, and its default strictness, which reports a value naming no file as `broken`;
- the binding key is read at the top level of the fields of a record, and a TOML document is read when its top level names a contract, even when no rule of `metadata` declares a `toml` source for it;
- the syntax reads the schema registry of `targets.records`, else of `bindings.records`; without a registry, or without a section `references`, the syntax reads no file;
- the style of the mark replaces the path styles of the conventions for its field, rather than joining their cascade, and two marks reaching one field through `allOf` admit both styles;
- a value is read without percent-decoding, and only a non-empty string is read: a number, an empty string, and each value of a mark on an object or an array node yield no pointer and raise no finding;
- a mark inside a branch of `anyOf` or `oneOf` is read, so a string value is read as a path even when the record matches another branch;
- the kind `invalid-path-declaration`, an error that `ignore` cannot silence, like the kind `unreadable-file`, for three cases: a mark naming no style, a mark at the root of a schema, and a mark under an applicator other than `properties`, `items` as a single schema, `additionalProperties`, `allOf`, `anyOf`, `oneOf` and `$ref`; the field of an invalid mark is not read;
- the check reports the invalid marks of every contract of the registry on each run, including a run on named paths; a mark in a definition that no `$ref` reaches is never read, as for every keyword of the walk of the schemas;
- a record that cannot be parsed yields no reference, since the check of the targets reports it as `unreadable-record`, and an unreadable schema or an unresolved `$ref` is reported by the checks of the targets and of the bindings alone;
- an entry of `unlinkable` governs the syntax only when its `syntaxes` name it, since the default `syntaxes` of an entry name `markdown` and `wikilink`;
- the values of one record are reported in the order of its text; in a JSON or TOML document, the n-th value equal to a string is located at the n-th occurrence of that string in the text, and at the first line when the text holds no further occurrence.

---

## Problem Statement

A record often names a file of its repository in a field, such as the source of a glossary entry or the figure of a result. Such a value is a pointer: a move of the named file leaves the value naming no file, and the check of the references should report it. Before this decision, the check read such a value only when the repository declared a syntax of keys under `references.syntaxes`, which names the key and the files that hold it. Two defects follow:

- the name of a key does not fix its meaning across record types, so a `source` key that holds a path in the glossary records and the name of a website in an asset registry needs a condition on the files;
- the schema of the contract already owns the meaning of each field, as `x-identifier`, `x-units`, `x-own-field` and `x-binds` show, and the declaration of the syntax repeats a part of that meaning in `anagraphe.yml`.

**Questions to be addressed**:

1. Where is a field holding a path declared?
2. From which folder does a value of the field resolve?
3. Which check reads the field, and under which settings?

---

## Decision Drivers

- **Single owner**: the schema of a contract declares the meaning of its fields; the configuration of a repository declares no field of a record type.
- **Boundary**: following [ADR 0001](0001-repository-boundary.md), Anagraphe names no record type, and a tool that publishes a contract declares its path fields once for every repository.
- **Uniformity**: a path field reuses the path styles of the conventions, the registry of the syntaxes and their settings, without a second vocabulary.
- **No silent omission**: a declaration that the check cannot read is reported, not skipped.

---

## Considered Options

1. **Syntax of keys**: the repository declares a syntax under `references.syntaxes` that names the keys holding paths and the files that hold them; the conventions fix the path style.
2. **Mark with a style**: the schema marks a field by `x-path`, whose value is the path style of the field; a built-in syntax reads the marked fields of each record.
3. **Mark without a style**: the schema marks a field by `x-path: true`; a built-in syntax reads the marked fields, and the conventions of the repository fix their path style.

---

## Analysis of Options

- **Syntax of keys**: the syntax exists and needs no change. However, each repository repeats the fields of each record type that it holds, and a key holding paths in one type and other values in another needs a condition on the files.
- **Mark with a style**: the schema owns both the field and the folder from which a tool reads its value, so every repository reads the field as the tool that publishes the contract reads it. The syntax reuses the walk of the schemas, which already follows `$ref`, and the vocabulary of the path styles.
- **Mark without a style**: the schema owns the field, and the repository keeps the choice of the style. However, the tool that reads a value fixes the folder from which it opens the path: a tool that opens `figures/a.png` from the root of the repository fails on a value written from the folder of the record, even when the conventions of the repository admit that style.

---

## Conclusions

### Decision

**Chosen option**: the mark with a style.

- The built-in syntax `record-path` reads the frontmatter of a note and the YAML, JSON and TOML documents, and reports a value naming no file as `broken`.
- A record is read when its binding key names a contract of the schema registry of the records.
- A value of a marked field is a bare path with an optional fragment. The value resolves under the style of its mark, which replaces the path styles of the conventions for that field. The rules of the conventions still fix the admitted syntaxes and the strictness, and the entries of `unlinkable` apply to the syntax, when they name it.
- An invalid mark is reported as `invalid-path-declaration`, at the mark, and its field is left unread.

**Discarded options**:

- **Syntax of keys**: it repeats the meaning of the fields of a record type in each repository.
- **Mark without a style**: the conventions of a repository cannot fix the folder from which the reader of a value opens it.

### Final Answers

1. The schema of the contract marks the field by `x-path`.
2. The value resolves under the style that the mark names.
3. The check of the references reads the field, through the built-in syntax `record-path`, under the settings of the other syntaxes.

---

## Implications

- **Syntax of keys**: a declared syntax of keys still reads the documents that no schema covers, such as a configuration file of a tool without a contract. A repository removes from its syntaxes of keys each key that a schema now marks, since both syntaxes otherwise report one broken value twice.
- **Rule of formats**: a rule of `conventions` that names no `syntaxes` under `when` leaves the syntax `record-path` out, whether it sets `format` or `strict`. A repository adopting the mark therefore edits no rule of its conventions.
- **Read side**: the method `references` of `anagraphe_read` yields the values of the marked fields as pointers of the syntax `record-path`.
- **Moves**: `anagraphe move` rewrites a marked value as the check resolves it. The value names its file under the styles of its mark first, each base folder of the mark tried besides the base folders of the conventions, and the rewritten value keeps that style and its fragment. A value marked `root` therefore stays `root` when its path also names a file from the folder of its record. A value naming its file under no style of its mark keeps the first style naming it, so the check still reports it as `convention` after the move.

---

## See Also

### Related Decisions

- [ADR 0003](0003-pointers-across-moves.md): Extends. The registry of the syntaxes gains a built-in syntax, whose mark fixes the path style outside the cascade of the conventions.
- [ADR 0004](0004-findings-output.md): Extends. The check of the references reports the new kind `invalid-path-declaration`.
- [ADR 0006](0006-logical-targets.md): Relates to. The walk of the schemas that reads `x-identifier` reads `x-path`.
- [ADR 0018](0018-references-within-one-record.md): Relates to. `x-own-field` declares the values naming fields of the same record, and `x-path` the values naming files of the repository.
