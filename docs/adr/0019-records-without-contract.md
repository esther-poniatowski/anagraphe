# ADR 0019: Records without a contract

**Status**: Accepted by the researcher on 2026-12-20. The drafter derived the key, the kind and its
level from the condition `required` of the roles in [ADR 0005](0005-text-bindings.md).

---

## Problem Statement

A record reaches its schema through the contract that it names under its binding key. A record that names
none has no schema, so every rule that a schema declares skips it without a finding: its identifier, its
units and its targets stay unread, and a validator of records skips it too. A new record that omits the
key therefore passes every check of its repository.

A document may also lack a contract legitimately, such as the configuration of a tool that defines no
format identifier. The absence alone is thus no defect.

**Questions to be addressed**:

1. Which records must name a contract?
2. Which tool reports a record that names none?

---

## Decision Drivers

- **No silent omission**: a record left out of every rule is reported.
- **Boundary**: following [ADR 0001](0001-repository-boundary.md), Anagraphe names no record type.
- **Uniformity**: two declarations of one kind have one form.

---

## Considered Options

1. **Every record**: each YAML or JSON document and each note names a contract, or is excluded.
2. **Layout tool**: the declaration of the kinds of files states the contract of each kind.
3. **Validator of records**: the validator takes the list of the files that must name a contract.
4. **Condition of the section `targets`**: the key `records.required` selects the records that must name
   a contract.

---

## Analysis of Options

- **Every record**: no declaration is needed. However, an exclusion removes a file from the whole check,
  so a configuration without format identifier would lose the check of its identifier too.
- **Layout tool**: the kind of a file and its contract are declared together. However, the layout tool
  would read the binding key of the records, which Anagraphe owns, for this rule alone.
- **Validator of records**: the report stands beside the violations of the schemas. However, the
  validator has no configuration of its own: it reads the records and the binding key from Anagraphe.
- **Condition of the section `targets`**: the section already declares the registry and the binding key.
  The key `required` of a role selects, by the same condition, the texts that must be bound. The
  condition demands a contract, and leaves the choice of the contract open.

---

## Conclusions

### Decision

**Chosen option**: the condition `targets.records.required`.

- The value is a condition on a file, with the parts `paths`, `types` and `where`.
- When the binding key of a selected record holds no string, the check reports `unbound-record`, an
  error, at that key. When a record cannot be parsed, the check reports `unreadable-record` alone.
- When the key `required` is absent, the check demands a contract of no record.

**Discarded options**: the requirement on every record, the layout tool, and the validator of records.

### Final Answers

1. The repository selects the records by a condition.
2. The check of the targets of Anagraphe reports them.

---

## Implications

- **Records of a tool**: a tool that checks every file of a folder and reports a missing contract itself
  makes the condition redundant for that folder. The repository then removes the folder from the
  condition.
- **Contract of a folder**: the rule does not compare the contract with the folder of the record. The
  role that a layout tool admits in a folder, together with the role that a schema fixes, makes that
  comparison.
- **Section `bindings`**: its declaration of the records admits no key `required`, since the check of the
  bindings reads no contract on its own account.

---

## See Also

### Related Decisions

- [ADR 0005](0005-text-bindings.md): Relates to. The condition `required` of a role has the same form.
- [ADR 0006](0006-logical-targets.md): Extends. The check of the targets reports the new kind.
