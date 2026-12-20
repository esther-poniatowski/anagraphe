# ADR 0015: Closed metadata of an index

**Status**: Accepted by the researcher on 2026-12-10. Amended on 2026-12-20 by [ADR 0020](0020-common-index-keys.md): the keys that Anagraphe reads in every index need no declaration. The researcher ratified these points:

- Anagraphe reports a key of an index that neither the schema of its type nor the metadata schema of the repository declares;
- the check is optional, so that a repository without a metadata schema of every key keeps its indexes open.

The drafter derived the remaining rules from these points and from accepted records. The researcher has not ratified them separately:

- the Boolean setting `indexes.closed_metadata`, valid only beside `indexes.metadata_schema`;
- the blocking finding kind `undeclared-index-key`, reported at the key;
- one walk that reads the keys declared by the schema of the type and by the metadata schema. The walk depends on the values of the index only where `anyOf`, `oneOf` or `if` selects a subschema, and the closure reports no error of these values.

---

## Problem Statement

The schema of an index type declares the keys that the type adds to an index, and [ADR 0014](0014-index-type-scope.md) keeps that schema as a fact of rendering. Since 0.13.0, `anagraphe indexes check` validates the metadata of each index against the schema of its type, and reports each error as `index-schema`. Because a type schema declares only the keys of its type, an open type schema admits any other key, and a type schema closed by `unevaluatedProperties: false` rejects the keys that every file of the repository holds, such as `role` or `tags`.

A repository that types its indexes needs both sets of keys in one check. An index of the type `event` may hold the keys of `event` and the keys of every file. The same index may not hold a key of another type, such as `goals`, or a key of another role, such as the `day` of a talk. The vault Geonexus ran this check in its own checker. That checker copied from Anagraphe the code that loads the type schemas.

**Questions to be addressed**:

1. Which tool reports a key that neither the type of an index nor the repository declares?
2. How does that tool read the keys that the repository declares for an index?

---

## Decision Drivers

- **No duplication**: the keys of a type are read from its schema, and the keys of every file from one schema of the repository.
- **Encapsulation**: the type of an index and its schema are resolved by Anagraphe, which owns them, so a consumer restates neither.
- **Separation of concerns**: the check of the keys of an index stays apart from the validation of the values of the metadata of the files.
- **Configurability**: a repository chooses whether its indexes are closed.
- **Standard semantics**: a maintainer declares the keys of a role with JSON Schema alone.

---

## Considered Options

1. **Consumer check**: each repository reports the foreign keys in its own checker, as the vault did, by loading the type schemas itself.
2. **Closed type schemas**: each type schema closes itself, and declares the keys of every file beside its own.
3. **Closure in Anagraphe**: an optional setting closes each index over the schema of its type and the metadata schema that `indexes.metadata_schema` names.
4. **Closure in the validator of the repository**: the validator of the metadata of the files composes the schema of the type of each index with the metadata schema.

---

## Analysis of Options

### Individual Assessment

#### Consumer check

- **Pros**: Anagraphe stays unchanged.
- **Cons**: the consumer copies from Anagraphe the code that loads the type schemas and reads the keys of each type.

#### Closed type schemas

- **Pros**: the existing check `index-schema` reports the foreign keys.
- **Cons**: every type schema repeats the keys of every file, and a type published by one repository cannot know the keys of another.

#### Closure in Anagraphe

- **Pros**: the keys of each schema stay in that schema, and Anagraphe resolves the type that it owns. One walk reads the keys of both schemas, and selects the keys of a role through `anyOf`, `oneOf` or `if`, without a convention of Anagraphe.
- **Cons**: a branch of `anyOf` or `oneOf` declares its keys only when the index matches the whole branch. An undeclared key stops `anagraphe indexes write`, as every blocking issue does.

#### Closure in the validator of the repository

- **Pros**: the validator already reads the metadata schema.
- **Cons**: the validator must resolve the type of each index and load the type schemas, which Anagraphe owns. The [decision of Geonexus on tool roles][tool-roles] gives the checks of the index types to Anagraphe.

### Summary: Comparison by Criteria

- **No duplication**
  - **Consumer check**: LOW (code that loads the types copied)
  - **Closed type schemas**: LOW (keys of every file in each type)
  - **Closure in Anagraphe**: HIGH
  - **Closure in the validator**: HIGH
- **Encapsulation**
  - **Consumer check**: LOW
  - **Closed type schemas**: HIGH
  - **Closure in Anagraphe**: HIGH
  - **Closure in the validator**: MEDIUM (through the readers of `anagraphe-read`)
- **Separation of concerns**
  - **Consumer check**: MEDIUM
  - **Closed type schemas**: LOW (keys of the repository in a type)
  - **Closure in Anagraphe**: HIGH (keys alone)
  - **Closure in the validator**: HIGH
- **Configurability**
  - **Consumer check**: HIGH
  - **Closed type schemas**: LOW (fixed by each type)
  - **Closure in Anagraphe**: HIGH (one setting)
  - **Closure in the validator**: HIGH
- **Standard semantics**
  - **Consumer check**: LOW (rules of each consumer)
  - **Closed type schemas**: HIGH
  - **Closure in Anagraphe**: HIGH
  - **Closure in the validator**: HIGH

---

## Conclusions

### Decision

**Chosen option**: Closure in Anagraphe.

**Justification**: Anagraphe resolves the type of an index and loads its schema. The closure needs both, together with the metadata schema that the section `indexes` already names. Therefore, Anagraphe composes the two schemas, and no consumer restates the code that loads the types.

**Discarded options**:

- **Consumer check**: the consumer copies the code that loads the types and reads their keys.
- **Closed type schemas**: a type would declare the keys of every file of every repository that uses it.
- **Closure in the validator of the repository**: the validator would resolve the types of the indexes, which the [decision of Geonexus on tool roles][tool-roles] gives to Anagraphe.

### Final Answers

1. Which tool reports a key that neither the type of an index nor the repository declares? Anagraphe, when the section `indexes` sets `closed_metadata: true`. The check command reports each such key as `undeclared-index-key`, a blocking kind, at that key, so an undeclared key also stops `anagraphe indexes write`. The setting requires `metadata_schema`, and a configuration that sets it without a metadata schema stops the command. An index whose declaration of its type fails receives the issue `index-type` alone.
2. How does that tool read the keys that the repository declares for an index? One walk reads the keys that the schema of the type and the metadata schema declare. Six keywords declare keys or apply subschemas whatever the values of the index: `properties`, `patternProperties`, `additionalProperties` and `unevaluatedProperties` unless `false`, `allOf`, `$ref` and `dependentSchemas`. Three keywords select subschemas by matching the index: `anyOf`, `oneOf` and `if`, with `then` and `else`. The closure reports no error of the values, since the validator of the repository checks them.

   The drafter first read the keys through the annotations of `unevaluatedProperties`, as the library `jsonschema` collects them. That reading tied the keys to the values, since a value that breaks a subschema of `allOf` dropped every key of that subschema. The same reading also followed the library where the library departs from the specification, which drops the annotations of every failing subschema.

---

## Implications

- **Code**: the module `indexes/keywalk.py` walks a schema for its keys, `IndexTypes` reads the keys of a type through it, and `indexes/closure.py` reads the keys of the metadata schema and returns the undeclared keys of an index. A `$ref` of the metadata schema resolves as the reader of the categorical values resolves it, and a malformed schema stops the command with a configuration error.
- **Configuration**: the setting joins the format `anagraphe:configuration@4`, which it extends without changing any former key. A release before 0.14.0 rejects the setting as an unknown key.
- **Findings**: the new kind joins the catalogue of the indexes.
- **Consumers**: a consumer that sets `closed_metadata` declares the keys of each role in its metadata schema, and retires its own check of the keys of an index.
- **Documentation**: the [configuration guide](../guide/configuration.md) states the setting, and the [index specification](../guide/index-specification.md) lists the kind.

---

## See Also

### Related Decisions

- [ADR 0004](0004-findings-output.md): Relates to. The kind `undeclared-index-key` joins the stable kinds that ADR 0004 keeps for the baselines.
- [ADR 0013](0013-index-field-keys.md): Relates to. The metadata schema also declares the keys bound to the fields, as the warning `undeclared-field-key` checks.
- [ADR 0014](0014-index-type-scope.md): Extends. The schema of an index type keeps declaring the keys of its type, and the closure composes it with the metadata schema.

### References and Resources

- [Decision of Geonexus on tool roles][tool-roles]
- [JSON Schema 2020-12, the applicators of the core](https://json-schema.org/draft/2020-12/json-schema-core#name-a-vocabulary-for-applying-s)

[tool-roles]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/tool-roles.md
