# ADR 0013: Index field keys

**Status**: Accepted by the researcher on 2026-12-09. The researcher ratified these points:

- Anagraphe defines a field of the index only when its role in an index holds in every domain;
- every field that the generator reads from the members is bindable under one rule: its default
  key is its own name, a project rebinds it, and `null` removes an optional field;
- the field `description` replaces `purpose`, and the vault keeps `purpose` in its notes by a
  binding until a later stage of its migration;
- the list of clauses below an entry is the field `details`; the vault binds it to
  `contribution`;
- the configuration names the keys in `indexes.field_keys`, a flat map from field to key, and
  the default index type in `indexes.default_index_type`; Anagraphe ships no preset;
- a bound key is a top-level key or a field path of [ADR 0008](0008-field-paths.md);
- a name in `show`, `sort`, `where`, `order` and `nest` is a key of the members, and the item of
  the slot `files` takes the key bound to `description`;
- the finding kind `missing-purpose` becomes `missing-description`;
- Anagraphe ships the neutral index type `plain`; when the configuration sets no default index
  type, an index takes `plain` silently;
- the locations that fix the type of an index move from `x-location` in the index-type schemas
  to an ordered map of the configuration, as the [decision of Geonexus on tool roles][tool-roles]
  requires;
- the configuration format becomes `anagraphe:configuration@4`;
- the tasks of the vault migrate to records of Horai, after which `blocked_by` leaves Anagraphe;
- the uncalled check of the pattern of `blocked_by` is deleted now.

The drafter derived the remaining rules from these points and from accepted records. The
researcher has not ratified them separately:

- the field `id`, and the title read under `aliases`;
- the required fields, and the errors of the configuration;
- the scope of the warning on undeclared keys;
- the name `index_type_locations`, the first match among its globs, and the retirement of
  `x-location`;
- the format raise at the removal of `blocked_by`.

The ratified points amend the division of the metadata schema in the [decision of Geonexus on tool
roles][tool-roles], as its status records, and item 8 of [ADR 0002](0002-collection-owned-order.md).

**Amended** on 2026-12-09 by [ADR 0014](0014-index-type-scope.md): the entries of
`x-expected-files` lose `required` and `role`, and the resolution of the type of an index moves
into `anagraphe-read`.

**Corrected** on 2026-12-09: the order of the resolution of the type in answer 2 states the
behavior of the code, in which the location prevails over a declaration that disagrees with it.

---

## Problem Statement

The generator of the indexes reads keys of the members by literal names, and falls back to one
index type. Several of these names belong to the vault Geonexus: the [decision of Geonexus on
generated index entries][entries] chose `purpose`, `contribution` and `blocked_by`, and the type
`module` is a type of the vault. The code fixes these names and this type in these places:

- `indexes/notes.py` reads `role`, `status`, `aliases`, `index`, `purpose`, `contribution`,
  `blocked_by` and `date` into the fields of a note, and the generator reads `superseded_by`
  and the identifier `id` from the same frontmatter;
- `indexes/render.py` writes `purpose` after the title, `status` and `blocked_by` in parentheses,
  and each clause of `contribution` on a line of its own below the entry;
- `indexes/blocks.py` admits closed names in the parameter `show` of the control block, the
  generated block that lists the control files of a folder: `purpose`, `status`, `blocked_by`
  and `contribution`;
- `indexes/generator.py` names `purpose`, `blocked_by` and `superseded_by` in its checks, among
  them `missing-purpose`, `unknown-task` and `unarchived-superseded`;
- `indexes/types.py` falls back to the type `module`, and refuses a folder of index types that
  lacks it. It also reads `x-location` in each index-type schema: the glob of the indexes whose
  location fixes the type;
- `indexes/configuration.py` bounds `archived_statuses` by the enumeration of the key `status`;
- `indexes/slots.py` admits `purpose` as an item key of the slot `files`;
- `indexes/relocation.py` and the refactoring read `index` and `aliases` when a file moves.

`indexes/fields.py` also defines a check of the pattern of `blocked_by`. No module calls that check.

These facts bear on the place of these names:

- the same names serve the vault and the research projects, and future artistic or cultural
  projects will name some of their keys otherwise;
- an index names member keys in `show`, `sort`, `where`, `order` and `nest`, and many groups of
  the vault display `purpose`;
- [ADR 0005](0005-text-bindings.md) already maps a role read by a tool to the key holding it;
- the [decision of Geonexus on tool roles][tool-roles] moves the policy of a consumer, such as
  `x-location`, out of the schemas into the configuration of the consumer;
- Horai records tasks as YAML records, and rejects the notation of the Obsidian Tasks plugin that
  declares the identifiers named by `blocked_by`.

**Questions to be addressed**:

1. Which fields does Anagraphe read from the members, and under which keys?
2. How does a configuration name these keys and the type of each index?
3. What does a name in the declaration of an index refer to?

---

## Decision Drivers

- **Mechanism apart from policy**: the code of Anagraphe fixes no name that a consumer selects.
- **One rule for every field**: the fields that the generator reads share one rule of binding.
- **Reuse across domains**: a project of any domain adopts the defaults without configuration,
  and replaces each name that differs.
- **The vocabulary of the consumer in its indexes**: an index names the keys that its notes
  carry, and a binding requires no change of an index.

---

## Considered Options

1. **Names in code**: the current design. The places above keep their names.

   ```python
   # indexes/types.py
   DEFAULT_TYPE = "module"
   ```

2. **Fixed protocol keys**: Anagraphe fixes the names of the keys whose meaning holds in every
   domain, and the configuration binds the other fields.

   ```yaml
   indexes:
     entry_fields:
       results: {key: contribution}
   ```

3. **Configuration presets**: as option 2, and Anagraphe ships presets of the bindings that a
   configuration extends, after the pattern of ESLint.

   ```yaml
   indexes:
     extends: research
   ```

4. **Field keys**: every field that the generator reads has a default key equal to its name,
   and the configuration rebinds or removes it.

   ```yaml
   _schema: anagraphe:configuration@4
   indexes:
     default_index_type: module
     index_type_locations:
       conferences/*/_index.md: event
     field_keys:
       description: purpose
       details: contribution
   ```

---

## Analysis of Options

### Individual Assessment

1. **Names in code**
   - Cons: the code fixes `contribution` and `module`; a project cannot rename a key.
2. **Fixed protocol keys**
   - Pros: the consumer names its own fields.
   - Cons: a fixed protocol key, such as `purpose`, keeps a name of the vault in code; sibling
     fields follow two rules, and a project cannot remove `date`.
3. **Configuration presets**
   - Pros: a project adopts shared bindings by one line.
   - Cons: as option 2; a preset would hold a few lines, and the defaults already carry the names
     shared by every domain.
4. **Field keys**
   - Pros: one rule binds every field; a project removes an optional field; the rename of
     `purpose` becomes a binding, so no note changes before the vault migrates.
   - Cons: each research project writes the same few lines.

### Summary: Comparison by Criteria

- **Mechanism apart from policy**
  - **Names in code**: LOW (`contribution` and `module` in code)
  - **Fixed protocol keys**: MEDIUM (`purpose` in code)
  - **Configuration presets**: MEDIUM (`purpose` in code)
  - **Field keys**: HIGH (defaults only)
- **One rule for every field**
  - **Names in code**: LOW (no rule)
  - **Fixed protocol keys**: LOW (two rules)
  - **Configuration presets**: LOW (two rules)
  - **Field keys**: HIGH (one rule)
- **Reuse across domains**
  - **Names in code**: LOW (one vocabulary)
  - **Fixed protocol keys**: MEDIUM (fixed names for every domain)
  - **Configuration presets**: MEDIUM (fixed names for every domain)
  - **Field keys**: HIGH (defaults and bindings)
- **The vocabulary of the consumer in its indexes**
  - **Names in code**: LOW (literal names)
  - **Fixed protocol keys**: MEDIUM (bound fields only)
  - **Configuration presets**: MEDIUM (bound fields only)
  - **Field keys**: HIGH (every name is a key of the members)

---

## Conclusions

### Decision

**Chosen option**: Field keys.

**Justification**: Field keys score highest on every driver. A preset would save each research
project a few lines, at the cost of a second layer of merge and a mechanism of extension.

**Discarded options**:

- **Names in code**: the code fixes names that one consumer selected.
- **Fixed protocol keys**: one field alone stays bindable, and the names of the vault stay in code.
- **Configuration presets**: the built-in defaults carry the shared names, and a preset would hold
  a few lines.

### Final Answers

1. Which fields does Anagraphe read from the members, and under which keys?
   Anagraphe reads the fields below. Each field takes its own name as default key, except the
   title, which takes the first item of `aliases`. A required field can be rebound, not removed.

   | Field | Default key | Required | Use |
   | --- | --- | --- | --- |
   | `index` | `index` | yes | link of a member to its index; rewritten when a file moves |
   | `title` | first item of `aliases` | yes | text of the link; sort key `title` |
   | `id` | `id` | no | identifier of a file when the check of the targets resolves none |
   | `role` | `role` | no | class of a file; expected control files, `unlisted_roles` |
   | `status` | `status` | no | displayed in parentheses; bounded by `archived_statuses` |
   | `superseded_by` | `superseded_by` | no | link of an archived member to its successor |
   | `date` | `date` | no | sort key; a date at the start of the file name stands in |
   | `description` | `description` | no | displayed after the title |
   | `details` | `details` | no | each clause displayed on a line below the entry |
   | `blocked_by` | `blocked_by` | no | displayed in parentheses, until it moves to Horai |

2. How does a configuration name these keys and the type of each index?
   The section `indexes` takes these new keys:
   - `field_keys` maps a field to a key of the members, or to `null`, which removes the field;
   - `default_index_type` names the type of an index that declares no type or an unknown type and
     stands outside every location fixing a type. Without it, such an index takes the built-in
     type `plain`: the mode `registry`, no expected control files, and no frontmatter schema;
   - `index_type_locations` maps a glob of index paths to a type; `*` matches within one folder
     name. The first glob that matches an index fixes its type, and an index that declares
     another type is reported as `index-type`.

   Therefore, the type of an index is the type fixed by its location, else its declared type, else
   the default index type. An index-type schema describes the content of its type, and no longer
   its locations.

   Each of these cases is an error of the configuration:
   - an unknown field, or the removal of a required field;
   - two fields on one key, the default keys included;
   - a bound key that [ADR 0002](0002-collection-owned-order.md) retires, `group` or `cites`;
   - a setting that reads a removed field: `archived_statuses` or `superseded_by` without
     `status`, `unlisted_roles` without `role`, `task_states` without `blocked_by`;
   - a `default_index_type`, or a type of `index_type_locations`, that names no loaded type;
   - an index-type schema that still holds `x-location`; the message names the entry of
     `index_type_locations` that replaces it.

   When a metadata schema is configured, Anagraphe warns on each effective key that the schema
   does not declare.

3. What does a name in the declaration of an index refer to?
   A name in `show`, `sort`, `where`, `order` and `nest` is a key of the members. The generator
   inverts `field_keys` to find the field of a key, and gives that key the rendering or the sort
   of its field. Under the binding of the vault, `show: [purpose]` displays the description after
   the title, and `sort: date` keeps the date of the file name. A key bound to no field
   keeps the generic rendering and sort. The item of the slot `files` takes the key bound to
   `description`.
   *Amended on 2026-12-19*: a name in `show` may also be a field path into a key of the members, as
   [ADR 0008](0008-field-paths.md) defines it, so that an entry displays a field held inside a
   record, such as `authors[*].name`.

---

## Implications

- **Code**:
  - `notes.py`, `render.py`, `order.py`, `blocks.py`, the checks of `generator.py`,
    `relocation.py` and the refactoring read each field through the resolved map of keys;
  - `types.py` ships the type `plain`, no longer requires `module`, and reads the locations from
    `index_type_locations`; `x-location` leaves the keywords that Anagraphe declares to Kleisis.
    *Amended on 2026-12-09*: the resolution moves into `anagraphe-read`, as ADR 0014 decides;
  - `configuration.py` bounds `archived_statuses` by the enumeration of the key bound to
    `status`, which amends item 8 of ADR 0002;
  - the kind `missing-purpose` becomes `missing-description`;
  - the check `check_blocked_by` and the pattern `TASK_ID` of `fields.py` are deleted.
- **Configuration**: the format becomes `anagraphe:configuration@4`. The format constant lives in
  `anagraphe-read`, so the version of `anagraphe-read` rises, as
  [ADR 0011](0011-read-distribution.md) requires. The messages for `@2` and `@3` name every
  migration up to `@4`.
- **Consumers**: the vault and each research project with a section `indexes` migrate by these
  changes:
  - write `default_index_type: module`;
  - move each `x-location` of their index-type schemas into `index_type_locations`;
  - bind `description` to `purpose` and `details` to `contribution`.

  A project without that section changes `_schema` only. The renamed kind voids the baselines
  that name it, so each consumer regenerates them once.
- **Description**: once the notes of the vault declare `description`, the vault removes its
  binding; Anagraphe needs no change.
- **Tasks**: Horai fixes the form of the blocking relation. The [decision of Geonexus on generated
  index entries][entries] chose a key of the file that names the tasks blocking its status. Its
  ground is that a task naming a file does not always block it; the form in Horai keeps that
  ground and amends that decision. Once the tasks of the vault migrate to Horai, the field
  `blocked_by` leaves Anagraphe with its checks `unknown-task` and `finished-blocker` and the key
  `indexes.task_states`. Then a binding of the removed field becomes an error, so the removal
  takes a new format.
- **Documentation**: the [index specification](../guide/index-specification.md) and the
  [configuration guide](../guide/configuration.md) describe the fields, `field_keys`,
  `default_index_type`, the type `plain` and the errors of the configuration.

---

## See Also

### Related Decisions

- [ADR 0001](0001-repository-boundary.md): Refines. Each consumer owns its vocabulary and its
  index types; the defaults of the fields carry no name of one consumer.
- [ADR 0002](0002-collection-owned-order.md): Amends item 8. The archived statuses belong to the
  enumeration of the key bound to `status`.
- [ADR 0004](0004-findings-output.md): Relates to. The renamed kind changes one rule identifier,
  against the stability of kinds that ADR 0004 keeps for the baselines.
- [ADR 0005](0005-text-bindings.md): Relates to. `field_keys` maps fields as `bindings` maps
  roles, without the inheritance along the directories that bindings carry.
- [ADR 0008](0008-field-paths.md): Uses. A bound key may be a field path.
- [ADR 0014](0014-index-type-scope.md): Amended by. The index types keep the facts of rendering
  alone, and `anagraphe-read` publishes the resolved type.

### References and Resources

- [Decision of Geonexus on tool roles][tool-roles]

[tool-roles]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/tool-roles.md
[entries]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/generated-index-entries.md
