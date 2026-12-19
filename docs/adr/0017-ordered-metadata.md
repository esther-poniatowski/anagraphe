# ADR 0017: Order of the metadata keys

**Status**: Accepted by the researcher on 2026-12-19. The researcher ratified one point: Anagraphe
checks the order of the keys of a file against the order of the properties at the root of the
metadata schema.

The drafter derived the remaining rules from this point and from accepted records. The researcher
has not ratified them separately:

- the Boolean setting `indexes.ordered_metadata`, valid only beside a metadata schema whose root
  lists keys under `properties`;
- the blocking finding kind `unordered-keys`, reported once for a file;
- the files read: every file whose metadata source is a frontmatter, whether or not an index lists
  it.

---

## Problem Statement

A repository may fix the order in which a frontmatter writes its keys, so that a reader finds each
key at the same place in every file. JSON Schema cannot state this order, since it treats a mapping
as a set of keys. The vault Geonexus therefore kept the check in its own checker, which read the
order from the metadata schema that the configuration of Anagraphe already names.

**Questions to be addressed**:

1. Which tool compares the order of the keys of a file with the order of the repository?
2. Where does the repository declare that order, and which keys does it cover?

---

## Decision Drivers

- **No duplication**: the keys and their order are declared once.
- **Encapsulation**: the tool that resolves the metadata source of a file reads its keys.
- **Configurability**: a repository chooses whether the order is checked.
- **Decidability**: the declared order is total over the keys that it covers.

---

## Considered Options

1. **Consumer check**: each repository keeps its own checker.
2. **Check in the validator of the metadata**: the validator that applies the metadata schema to each
   file also reads the order.
3. **List of keys in the configuration**: Anagraphe checks the order against a list of its own.
4. **Order of the metadata schema**: Anagraphe checks the order against the `properties` at the root
   of the metadata schema.

---

## Analysis of Options

- **Consumer check**: Anagraphe is unchanged, but each repository copies the code that reads a
  frontmatter.
- **Check in the validator**: the validator already reads the schema and each file. However, a JSON
  Schema gives no meaning to the order of `properties`, so a validator that reported it would reject
  a file that the schema accepts.
- **List of keys in the configuration**: the list is explicit, but it repeats the keys of the schema,
  and a key added to one of them alone is left unchecked.
- **Order of the metadata schema**: the keys are declared once. The reading is a convention of
  Anagraphe, which the setting makes explicit.

---

## Conclusions

### Decision

**Chosen option**: Order of the metadata schema.

### Final Answers

1. Which tool compares the order of the keys of a file with the order of the repository?
   Anagraphe, when the section `indexes` sets `ordered_metadata: true`. The commands `anagraphe
   indexes check` and `anagraphe check` report each file out of order as `unordered-keys`. The
   command `anagraphe indexes write` does not check the order, since it changes no frontmatter.
2. Where does the repository declare that order, and which keys does it cover?
   The `properties` at the root of the metadata schema declare it. Only these keys are covered. Two
   branches selected by the role may list their keys in incompatible orders, so a key declared under
   a branch stands anywhere. A structured document is not read, since its top level also holds the
   keys of its content.

---

## Implications

- **Code**: the module `indexes/key_order.py` selects the files and compares their keys, and
  `ValueSets.order` holds the order read from the schema.
- **Configuration**: the setting joins the format `anagraphe:configuration@4`, which it extends
  without changing any former key. An earlier release rejects the setting as an unknown key.
- **Findings**: the new kind joins the catalogue of the indexes.
- **Documentation**: the [configuration guide](../guide/configuration.md) states the setting, and
  the [index specification](../guide/index-specification.md) lists the kind.

---

## See Also

### Related Decisions

- [ADR 0004](0004-findings-output.md): Relates to. The kind `unordered-keys` joins the stable kinds
  that ADR 0004 keeps for the baselines.
- [ADR 0015](0015-closed-index-metadata.md): Relates to. Both settings read the metadata schema: the
  closure reads the keys that it declares, and the order reads their sequence.
