# ADR 0020: Common keys and control files of the indexes

**Status**: Accepted by the researcher on 2026-12-20. The researcher ratified these points:

- Anagraphe applies the keys that it reads in an index to the indexes of every type, so that a published type declares only its own keys;
- the configuration of a repository lists the control files common to its indexes.

The drafter derived the remaining rules from these points and from accepted records. The researcher has not ratified them separately:

- the parsers of these keys are their only check, and no JSON Schema restates them;
- these parsers also check an index that holds no generated region;
- the setting is named `indexes.control_files`, and its files follow those of the type in the control block.

---

## Problem Statement

Anagraphe reads five keys in an index of any type: `index_type`, `groups`, `files`, `external` and `context_relations`. Until now, the schema of each type had to declare these keys, since `closed_metadata` reported a key that neither the type nor the metadata schema declared ([ADR 0015](0015-closed-index-metadata.md)). Therefore, the types of a repository shared a part that restated the keys, and each type composed that part with `allOf`.

A type published by one repository for another raises two difficulties. First, the type must name the shared part by its `$id`, so the publisher depends on the repository that holds the part. Second, the shared part also listed the control files present in every folder, such as a task list. Each consumer chooses the names of these files, so no published part can state them.

**Questions to be addressed**:

1. Where are the keys common to every index declared and checked?
2. Where does a repository name the control files common to its indexes?

---

## Decision Drivers

- **No duplication**: the keys that Anagraphe reads are defined once.
- **Independence of the publishers**: a tool publishes a complete type without a reference to a part of another repository.
- **Boundary**: following [ADR 0001](0001-repository-boundary.md), Anagraphe and the published types name no file of a consumer.
- **No lost check**: a malformed key remains reported in every index.

---

## Considered Options

1. **Shared part in a repository of the consumer or of a tool**: each type composes the part by its `$id`.
2. **Part published by Anagraphe and composed by each type**: Anagraphe owns the part, and each type still names it.
3. **Schema applied by Anagraphe**: Anagraphe publishes the schema of the common keys, and validates every index against it in addition to the schema of its type.
4. **Parsers of Anagraphe**: the parsers that read the common keys check them in every index, and the closure admits these keys without a declaration.

---

## Analysis of Options

- **Shared part elsewhere**: Anagraphe is unchanged, but the part restates the keys that the parsers of Anagraphe define, and every publisher depends on its owner.
- **Part composed by each type**: the owner is correct, but each type repeats the same reference, and a type that omits it loses its common keys.
- **Schema applied by Anagraphe**: no type names the part. However, the schema and the parsers define the same keys twice, and one malformed key yields two issues. Moreover, an entry of `files` holds its description under the key bound by `field_keys`, such as `purpose`, which a fixed schema cannot state.
- **Parsers of Anagraphe**: the keys have one definition, which follows the binding of the fields. An editor that completes keys from a schema finds none for these keys.

---

## Conclusions

### Decision

**Chosen option**: Parsers of Anagraphe.

### Final Answers

1. Where are the keys common to every index declared and checked? In the parsers of Anagraphe. Under `closed_metadata`, an index may hold these keys without any declaration. The check command reports a malformed value as `malformed-groups` in the indexes of every type, whether or not the index holds a generated region. A type that still declares a common key remains valid.
2. Where does a repository name the control files common to its indexes? Under `indexes.control_files`, a list of file names without folder. The control block of an index lists the files that `x-expected-files` names for its type, then the common files, each once. A control file is never listed as an entry.

---

## Implications

- **Code**: `COMMON_KEYS` in `indexes/slots.py` names the keys, and `Settings.expected` in `indexes/generator.py` joins the two lists of control files.
- **Configuration**: the setting joins the format `anagraphe:configuration@4`, which it extends without changing any former key. An earlier release rejects the setting as an unknown key.
- **Findings**: an index without generated region may receive new issues `malformed-groups`. A heading, a title or another text written as a list or a mapping is now reported, and `show` or `sort` written as a number no longer stops the command.
- **Consumers**: a repository deletes its shared part, and names its common control files in its configuration.

---

## See Also

### Related Decisions

- [ADR 0014](0014-index-type-scope.md): Amends. The control files of an index come from its type and from the configuration.
- [ADR 0015](0015-closed-index-metadata.md): Amends. The closure admits the common keys without a declaration.
