# ADR 0013: Index vocabulary presets

**Status**: Accepted by the researcher on 2026-12-09. The researcher ratified five points:

- a key of the members belongs to the index protocol of Anagraphe when its meaning holds in every
  domain, and is otherwise vocabulary of the consumer, named by the configuration;
- `index`, `aliases`, `purpose`, `role` and `status` are protocol keys, and the consumer narrows
  the values of `role` and `status`; `purpose` is renamed `description` in a later stage of the
  migration;
- `contribution` and the default type are vocabulary of the consumer;
- the relation of `blocked_by` moves to Horai;
- the configuration names the vocabulary of the consumer in the form of `bindings.roles`, and
  Anagraphe ships two configuration presets, `core` and `research`, after the pattern of ESLint.

The drafter proposed the remaining choices, and the researcher has not ratified them yet:

- the protocol keys `superseded_by` and `date`;
- the names `entry_fields`, `results`, `default_type` and `extends`, and the three departures of
  `entry_fields` from the form of `bindings.roles`;
- the contents of each preset, the merge rule, and the check of undeclared bound keys;
- the format `anagraphe:configuration@4`;
- the migration class that admits `purpose` during the rename;
- the form of the relation of `blocked_by` in Horai, and when Anagraphe drops it;
- deleting the uncalled check of the pattern of `blocked_by`.

The ratified points amend the division of the metadata schema in the [decision of Geonexus on tool
roles][tool-roles], as its status records.

---

## Problem Statement

The generator of the indexes reads keys of the members by name, and fixes one default index type.
Some of these names belong to the vault Geonexus: the [decision of Geonexus on generated index
entries][entries] chose `purpose`, `contribution` and `blocked_by`, and the type `module` is a type
of the vault. The code fixes these names and this type in seven places:

- `indexes/types.py` takes the type `module` for an index that declares no type or an unknown type
  and stands outside every location fixing a type, and refuses a folder of index types that lacks
  `module`;
- `indexes/blocks.py` admits four keys, in this order, in the parameter `show` of the control
  block, the generated block that lists the control files of a folder: `purpose`, `status`,
  `blocked_by` and `contribution`;
- `indexes/notes.py` reads `role`, `status`, `aliases`, `index`, `purpose`, `contribution`,
  `blocked_by`, `index_type` and `date` by name into the fields of a note;
- `indexes/render.py` writes `purpose` after the title, `status` and `blocked_by` in parentheses,
  and each clause of `contribution` on a line of its own below the entry;
- `indexes/generator.py` names the keys of the vault in four checks:
  - a group displays `purpose` beside a member declaring none (`missing-purpose`);
  - when no group holds a member, the member counts as migrated to generated indexes if it
    declares `purpose` (`unplaced-member`), and as unmigrated otherwise (`unmigrated-member`);
  - an identifier of `blocked_by` names no task of the task-state file of the consumer
    (`unknown-task`) or a closed task (`finished-blocker`);
  - a member declaring `superseded_by` holds a status outside `archived_statuses`;
- `indexes/configuration.py` bounds `archived_statuses` by the enumeration of the key `status`;
- `indexes/slots.py` admits `purpose` as an item key of the slot `files`.

`indexes/fields.py` also defines a check of the pattern of `blocked_by`. No module calls that check.

An index also declares keys about itself: `index_type`, `groups`, `context_relations`, `files`
and `external`. These keys belong to the [index specification](../guide/index-specification.md)
and lie outside this decision.

Five facts bear on the place of the names of the vault:

- the metadata schema of the vault declares `purpose`, `contribution`, `blocked_by` and `status`;
- four research projects copy the index-type schemas, three of them one identical vocabulary file,
  and their copied schema of the type `module` differs from the schema in the vault;
- the same names serve the vault and the research projects, and future artistic or cultural
  projects will name some of their keys otherwise;
- [ADR 0005](0005-text-bindings.md) already names the key of a role in the configuration: the
  section `bindings` maps each role `<tool>.<name>` read by a tool to `{key, required}`. There
  `key` names the key holding the role in the frontmatter, and `required` the files that must
  declare it;
- Horai records tasks as YAML records, and a task may name its output. Horai rejects the notation
  of the Obsidian Tasks plugin, and that notation declares the identifiers that `blocked_by`
  names.

**Questions to be addressed**:

1. Which keys of the members belong to the index protocol of Anagraphe, and which belong to the
   consumer?
2. How does a configuration name the keys of the consumer and the default type, and how do several
   projects share these names?

---

## Decision Drivers

- **Mechanism apart from policy**: the code of Anagraphe fixes no name that a consumer selects;
  each such name is a value of the configuration or an overridable default.
- **Reuse across projects and domains**: a new project adopts the shared names by one line, and a
  project of another domain replaces the names that differ.
- **Exact override**: a project changes or drops any name of the shared default, and a reader
  predicts the result from one merge rule.
- **One form of configuration**: a key of the consumer is named in the configuration in the form
  that the section `bindings` already uses.

---

## Considered Options

Three routes are excluded before the options are compared:

- schema presets shipped by Anagraphe: role 3 of the [decision of Geonexus on tool
  roles][tool-roles] states that Anagraphe owns no schema of a field of the consumer. Moreover,
  `allOf` cannot rename or drop a key of such a preset;
- a separate repository of conventions: a separate unit requires a reader of its own, a variation
  among implementations, or a stated quality. Anagraphe is the only tool whose code reads these
  names, and the scripts of the vault that read them read the vocabulary of the vault itself;
- a preset published by the vault and fetched by each project: the researcher chose presets
  shipped by Anagraphe.

Three options remain.

1. **Names in code**: the current design. The seven places above keep their names.

   ```python
   # indexes/types.py
   DEFAULT_TYPE = "module"
   ```

2. **Declarations without a default**: Anagraphe fixes the protocol keys, and each configuration
   names the keys of the consumer and the default type, without a shared default.

   ```yaml
   # anagraphe.yml of each research project
   indexes:
     default_type: module
     entry_fields:
       results: {key: contribution}
   ```

3. **Configuration presets**: Anagraphe fixes the protocol keys, and each configuration names the
   keys of the consumer and the default type, as in option 2. Anagraphe also ships two presets of
   these names, `core` and `research`. A configuration extends one preset and overrides it key by
   key.

   ```yaml
   # anagraphe.yml of a project of another domain
   _schema: anagraphe:configuration@4
   indexes:
     entry_point: _index.md
     index_types: config/anagraphe/index-types
     extends: core
     default_type: work
     entry_fields:
       results: {key: findings}
   ```

---

## Analysis of Options

### Individual Assessment

1. **Names in code**
   - Cons:
     - Mechanism apart from policy: the code fixes two names that the vault selected,
       `contribution` and the type `module`.
     - Reuse: a project of another domain cannot rename a key.

2. **Declarations without a default**
   - Pros:
     - Mechanism apart from policy: the code holds only the protocol keys.
     - Exact override: each project states every name itself.
   - Cons:
     - Reuse: each project writes the same names again, as the research projects copy their
       index-type schemas today.

3. **Configuration presets**
   - Pros:
     - Mechanism apart from policy: a preset is an overridable default, and no name of a consumer
       is fixed beyond the reach of the configuration.
     - Reuse: a project names one preset under `extends`.
     - Exact override: a key declared by the project replaces the value of the preset.
     - One form of configuration: each bound key takes the form `{key: …}` of the section
       `bindings`.
   - Cons:
     - Anagraphe ships the names of the vault as defaults. The researcher admits a tool to ship a
       default drawn from a project once that default serves several projects, as the names of the
       vault serve the research projects.

### Summary: Comparison by Criteria

- **Mechanism apart from policy**
  - **Names in code**: LOW (`contribution` and `module` fixed in code)
  - **Declarations without a default**: HIGH (protocol keys only)
  - **Configuration presets**: HIGH (overridable defaults)
- **Reuse across projects and domains**
  - **Names in code**: LOW (one vocabulary)
  - **Declarations without a default**: LOW (names repeated per project)
  - **Configuration presets**: HIGH (one line per project)
- **Exact override**
  - **Names in code**: LOW (no override)
  - **Declarations without a default**: HIGH (every name stated)
  - **Configuration presets**: HIGH (key-by-key merge)
- **One form of configuration**
  - **Names in code**: LOW (no configuration)
  - **Declarations without a default**: HIGH (form of `bindings`)
  - **Configuration presets**: HIGH (form of `bindings`)

---

## Conclusions

### Decision

**Chosen option**: Configuration presets.

**Justification**: Configuration presets match option 2 on every driver, and add the reuse of the
shared names by one line. The design follows the pattern of ESLint. The package `@eslint/js` of
ESLint ships two predefined configurations, `js/recommended` and `js/all`
([configuration files][eslint-configuration]), and one package may export several configurations
([sharing configurations][eslint-shareable]). A configuration lists predefined configurations under
`extends`, and later settings override them. Anagraphe departs from ESLint in two points. First,
the key `extends` names one preset, not an array. Second, `null` unbinds a field, whereas ESLint
turns off an inherited rule by the severity `"off"`.

**Discarded options**:

- **Names in code**: the code fixes names that one consumer selected, and no project overrides
  them.
- **Declarations without a default**: each project repeats the same names.

### Final Answers

1. Which keys of the members belong to the index protocol of Anagraphe, and which belong to the
   consumer?
   A key belongs to the protocol when its meaning holds in every domain:
   - `index`, the link of a member to its index;
   - `aliases`, whose first item is the title of the member;
   - `purpose`, the description written after the title, renamed `description` in a later stage
     of the migration;
   - `status`, the stage of the file;
   - `role`, the class of the file;
   - `superseded_by`, the link of an archived member to its successor (proposed);
   - `date`, the date of the file, the key that orders a group sorted by date (proposed).

   The values of `status` and `role` are narrowed by the enumerations of the metadata schema of
   the consumer, as the amendment of [ADR 0002](0002-collection-owned-order.md) fixes. The key
   `role` classifies a file for its index, whereas `_schema` names the contract of a record. The
   key holding the results of a file, such as `contribution`, belongs to the consumer. The
   relation of `blocked_by` belongs to Horai.
2. How does a configuration name the keys of the consumer and the default type, and how do several
   projects share these names?
   The section `indexes` takes three new keys:
   - `entry_fields` maps each bindable entry field of Anagraphe to `{key: …}`, the key of the
     members holding it, or to `null`. The only bindable entry field is `results`: the clauses
     written each on a line of its own below the entry.
   - `default_type` names the type of an index that declares no type or an unknown type and stands
     outside every location fixing a type, or `null`. The folder of index types must hold that
     type.
   - `extends` names one preset that Anagraphe ships:
     - `core` names `module` as the default type;
     - `research` extends `core`, and binds `results` to `contribution`.

   The field of `entry_fields` departs from a role of `bindings.roles` in three points. Its name
   carries no prefix `<tool>.`, since the section `indexes` belongs to Anagraphe alone. The field
   omits `required`, since the generator requires the results of a member in no check. The field
   admits `null`, to unbind the field of a preset.

   The merge rule resolves the preset, then applies the section of the project:
   1. Without `extends`, the section of the project alone applies. An unknown preset is an error
      of the configuration.
   2. A preset holds only `extends`, `default_type` and `entry_fields`. When a preset extends
      another, the extended preset applies first, and the extending preset after it, by rules 3
      and 4.
   3. `default_type` replaces the default type of the preset, and `null` removes it.
   4. `entry_fields` merges field by field. A field declared by the project replaces the binding
      of the preset, or adds one, and `null` unbinds it.
   5. An unknown bindable field, a key bound twice, or a bound protocol key is an error of the
      configuration.
   6. An index is untyped when it declares no type or an unknown type and stands outside every
      location fixing a type. When the merge leaves no default type, an untyped index takes no
      type, and the generator reports it as a problem of the index.
   7. When a metadata schema is configured, Anagraphe reports each bound key that the schema does
      not declare as a warning.

   In the control block and in a group, a bound key takes the rendering of its entry field, and
   every other key keeps its current rendering.

---

## Implications

- **Code**:
  - the keys `entry_fields`, `default_type` and `extends` replace the constant `DEFAULT_TYPE`
    and every use of the name `contribution`, in `DISPLAY_FIELDS`, in `Note` and in `render.py`;
  - the parameter `show` of the control block admits the protocol keys `purpose` and `status`,
    `blocked_by` until it leaves, and the bound keys;
  - the check of the pattern of `blocked_by` in `fields.py` is deleted, since no module calls it.
- **Configuration**: the format becomes `anagraphe:configuration@4`. The format constant lives in
  `anagraphe-read`, so the version of `anagraphe-read` rises, as
  [ADR 0011](0011-read-distribution.md) requires. A configuration of format `@3` migrates by
  writing `_schema: anagraphe:configuration@4`, and, when it holds a section `indexes`,
  `indexes.extends: research`; these keys reproduce its rendering and its default type. The check
  of undeclared bound keys is new, so the migration may report findings that `@3` did not report.
  The messages for the formats `@2` and `@3` name the migration to `@4`.
- **Description**: in the later stage, `description` replaces `purpose` as the protocol key, as
  the item key of the slot `files`, and in the kind `missing-purpose`. From that stage, Anagraphe
  reports each remaining `purpose` as a retired member key with its replacement, and a declared
  migration class turns these reports into warnings while the notes migrate. Each consumer renames
  the key in its metadata schema and in its own checks.
- **Tasks**: Horai fixes the form of the relation of `blocked_by`. The [decision of Geonexus on
  generated index entries][entries] chose a key of the file that names the tasks blocking its
  status. Its ground is that a task naming a file does not always block it. The form in Horai must
  keep that ground, and that decision is amended when Horai fixes the form. Once the tasks of the
  vault move to Horai, the key `blocked_by`, its checks `unknown-task` and `finished-blocker`, and
  the key `indexes.task_states` with its reader leave Anagraphe.
- **Consumers**: the vault and five research projects write `anagraphe:configuration@2`, so each
  migrates through the format `@3`. The schemas of their keys, and the copies of the index-type
  schemas in the research projects, stay in their own repositories; the presets share the names
  of the keys, not their schemas.
- **Documentation**: the [index specification](../guide/index-specification.md) and the
  [configuration guide](../guide/configuration.md) describe the protocol keys, the bindable entry
  field, the presets and the merge rule.

---

## See Also

### Related Decisions

- [ADR 0001](0001-repository-boundary.md): Refines. Each consumer owns its vocabulary and its index
  types, and keeps that ownership through the override of every name of a preset; the presets
  ship names of the vault as overridable defaults.
- [ADR 0002](0002-collection-owned-order.md): Extends. The amendment of ADR 0002 moved the closed
  value sets into the metadata schema of the consumer; this record moves the names of the keys of
  the consumer into its configuration.
- [ADR 0005](0005-text-bindings.md): Relates to. The bound entry fields take the form of the roles
  of the section `bindings`, with three stated departures.

### References and Resources

- [Decision of Geonexus on tool roles][tool-roles]
- [ESLint: configuration files][eslint-configuration]
- [ESLint: sharing configurations][eslint-shareable]

[tool-roles]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/tool-roles.md
[entries]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/generated-index-entries.md
[eslint-configuration]: https://eslint.org/docs/latest/use/configure/configuration-files
[eslint-shareable]: https://eslint.org/docs/latest/extend/shareable-configs
