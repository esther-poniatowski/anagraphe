# ADR 0014: Scope of index types

**Status**: Accepted by the researcher on 2026-12-09. The researcher ratified these points:

- an index type states how its index renders: its ordering mode, its frontmatter schema, and the
  control files that its control block lists, in their order;
- an index type no longer states which files a folder requires, nor the `role` that a control
  file declares. The keys `required` and `role` leave `x-expected-files`, and the finding kinds
  `missing-control-file` and `control-file-role` are removed;
- a layout tool, such as the layout of Stelion, checks the required files of a folder and
  their roles;
- `anagraphe-read` publishes two resolved facts, the type of an index and the key bound to each
  field of the index protocol, so that a layout tool reads both instead of restating them.

The drafter derived the remaining rules from these points and from accepted records. The
researcher has not ratified them separately:

- the names `index_type` and `field_key` of the two readers, and their returns;
- the error raised by an index-type schema that still holds `required` or `role`;
- the removal within the format `anagraphe:configuration@4` of [ADR 0013](0013-index-field-keys.md).

---

## Problem Statement

An index type of Anagraphe holds facts of two audiences. The reader of an index needs three of
them:

- the ordering mode `x-default-mode`;
- the frontmatter schema;
- the names of `x-expected-files`, listed by the control block.

The maintainer who checks the structure of a repository needs the two others:

- the key `required` of an expected file, read by the check `missing-control-file`;
- the key `role` of an expected file, read by the check `control-file-role`.

No other part of Anagraphe reads `required` or `role`.

A layout tool checks the structure of every folder of a repository, including folders without an
index. The layout of Stelion declares the kinds of folder and the kinds of file that each
requires. The same layout fixes the `role` of each kind of file. Its checks `folder/missing-kind`
and `kind/role` report the same defects as the two checks of Anagraphe. A consumer of both tools
states each requirement twice, and then receives two findings for one missing file.

A layout tool also needs two facts computed by Anagraphe. The first is the type of an index.
Anagraphe resolves it from the location of the index, the key `index_type` and the default index
type. Therefore, when a layout reads the raw key, it misses each index typed by its location
alone. The second is the key under which the members hold the field `role`. The map
`indexes.field_keys` of ADR 0013 may rebind it, so a layout that declares its own role key
restates that binding.

**Questions to be addressed**:

1. Which facts of a folder does an index type state?
2. How does another tool read the type of an index and the key of a field?

---

## Decision Drivers

- **Separation of concerns**: one tool checks each defect of a repository, so a missing file
  yields one finding.
- **No duplication**: a consumer states each requirement, each location of a type and each key
  once.
- **Encapsulation**: a tool that needs the type of an index or the key of a field receives the
  value that Anagraphe resolves, and re-implements no rule of Anagraphe.
- **Decoupling**: Anagraphe generates and checks indexes without a layout tool, and a layout tool
  checks folders without indexes.
- **Correctness**: a layout classifies an index by the type with which Anagraphe renders it.

---

## Considered Options

1. **Keep**: the index types keep `required` and `role`, as ADR 0013 leaves them. A layout tool
   declares its own requirements and reads the raw key `index_type`.
2. **Leave without readers**: `required`, `role` and their two checks leave Anagraphe. A layout
   tool classifies folders by its own globs and by the raw key `index_type`, and declares its own
   role key.
3. **Leave with published facts**: as option 2, and `anagraphe-read` publishes the resolved type
   of an index and the key bound to a field. A layout tool may classify a folder by the type of
   its index, and reads the role key from Anagraphe.

   ```python
   repository = open_repository(root)
   repository.index_type("conferences/2026-11_meeting/_index.md")  # "event"
   repository.field_key("role")  # "role", or the key that field_keys binds
   ```

4. **Take all**: Anagraphe adds the folders that may hold a file and the requirements met by
   subfolders, and a layout tool drops its own requirements.
5. **Shared format**: a new format declares each class of folder, its location and its index
   type, and both tools read it.

---

## Analysis of Options

### Individual Assessment

1. **Keep**
   - Pros: a user of Anagraphe alone keeps the check of required files (decoupling).
   - Cons: a missing file yields one finding from each tool (separation of concerns); the
     consumer declares each requirement in both tools (no duplication); the raw key misses the
     indexes typed by their location (correctness).
2. **Leave without readers**
   - Pros: one tool checks each structural defect; Anagraphe changes least.
   - Cons: a consumer restates the locations of types as globs of folders, and the role key in
     each layout (no duplication); the raw key misses the indexes typed by their location
     (correctness).
3. **Leave with published facts**
   - Pros: one tool checks each structural defect. The consumer states a location of a type and
     the role key once, in the configuration of Anagraphe. The layout tool reads the type and the
     key as Anagraphe resolves them (encapsulation, correctness).
   - Cons: two readers widen the interface of `anagraphe-read`, whose version rises.
4. **Take all**
   - Pros: one tool holds every requirement of an indexed folder.
   - Cons: a folder without an index, such as a source folder, escapes every requirement. Then a
     layout tool keeps requirements of its own, and the duplication returns (decoupling).
     Rules on the structure of a repository enter a tool of indexes (separation of concerns).
5. **Shared format**
   - Pros: one file states each class.
   - Cons: both tools depend on a new format and its reader, owned by neither (decoupling); each
     tool parses the format, and neither resolves a class as its owner (encapsulation).

### Summary: Comparison by Criteria

- **Separation of concerns**
  - **Keep**: LOW (two findings per defect)
  - **Leave without readers**: HIGH (one checking tool)
  - **Leave with published facts**: HIGH (one checking tool)
  - **Take all**: LOW (structure rules in the index tool)
  - **Shared format**: MEDIUM (no owner of requirements)
- **No duplication**
  - **Keep**: LOW (requirements twice)
  - **Leave without readers**: LOW (globs and role key twice)
  - **Leave with published facts**: HIGH (stated once)
  - **Take all**: LOW (folders without an index)
  - **Shared format**: HIGH (one file)
- **Encapsulation**
  - **Keep**: LOW (raw key)
  - **Leave without readers**: LOW (raw key)
  - **Leave with published facts**: HIGH (readers of the owner)
  - **Take all**: MEDIUM
  - **Shared format**: LOW (no resolving owner)
- **Decoupling**
  - **Keep**: HIGH
  - **Leave without readers**: HIGH
  - **Leave with published facts**: HIGH (optional reads)
  - **Take all**: LOW (folders without an index need a second tool)
  - **Shared format**: LOW (new shared dependency)
- **Correctness**
  - **Keep**: LOW (raw key)
  - **Leave without readers**: LOW (raw key)
  - **Leave with published facts**: HIGH (resolved type)
  - **Take all**: HIGH
  - **Shared format**: MEDIUM

---

## Conclusions

### Decision

**Chosen option**: Leave with published facts.

**Justification**: An index type serves the reader of an index. The required files of a folder
serve the maintainer of the structure of a repository. That structure includes folders without
an index. Only a layout tool reaches every folder, so the requirements go to it. The type of
an index and the key of a field stay facts computed by Anagraphe. Therefore, Anagraphe publishes
them, and the layout tool does not restate them.

**Discarded options**:

- **Keep**: one missing file yields two findings, and no reader of `required` exists outside the
  removed check.
- **Leave without readers**: the consumer restates the locations of types and the role key, and
  the raw key misses the indexes typed by their location.
- **Take all**: folders without an index still need a layout tool.
- **Shared format**: a format owned by neither tool, whereas the [decision of Geonexus on tool
  roles][tool-roles] gives each convention to the tool whose public contract it forms.

### Final Answers

1. Which facts of a folder does an index type state?
   An index type states the ordering mode, the frontmatter schema, and the control files that
   the control block lists, in their order. Each entry of `x-expected-files` holds the key `name`
   alone. When an entry still holds `required` or `role`, the loading of the index types fails
   with an error that names the retired key. A layout tool checks the required files and their
   roles.
2. How does another tool read the type of an index and the key of a field?
   Through two readers of `Repository` in `anagraphe-read`:
   - `index_type(path)` returns the name of the type of the index at `path`, taken from the first
     source that applies:
     1. the first glob of `indexes.index_type_locations` that matches `path`;
     2. the declared `index_type`, when it names a loaded type;
     3. `indexes.default_index_type`;
     4. the built-in type `plain`.

     When a declaration disagrees with a matching glob, the glob fixes the result, and the command
     line reports the declaration as `index-type`;
   - `field_key(field)` returns the key bound to a field of the index protocol: its own name by
     default, or `None` when the configuration removes the field.

   The resolution of the type moves from `indexes/types.py` into `anagraphe-read`.
   [ADR 0011](0011-read-distribution.md) places there the readers of the facts owned by Anagraphe.

---

## Implications

- **Code**:
  - `ExpectedFile` keeps `name`; `_control_issues` of `generator.py` and the kinds
    `missing-control-file` and `control-file-role` of `kinds.py` are removed;
  - the loader of the index types rejects `required` and `role` in `x-expected-files`;
  - `anagraphe-read` gains `Repository.index_type` and `Repository.field_key`, and the command
    line resolves the type of an index through the same reader.
- **Configuration**: the change lands in the format `anagraphe:configuration@4` of ADR 0013. No
  release has published that format yet. The version of `anagraphe-read` rises once for both
  decisions.
- **Findings**: the removed kinds void the baselines that name them, together with the kind that
  ADR 0013 renames.
- **Consumers**: a consumer removes `required` and `role` from its index-type schemas, and
  declares the same requirements and roles in its layout tool. A layout tool may classify a
  folder by `index_type` of its index, and reads the role key through `field_key("role")`.
- **Documentation**: the [index specification](../guide/index-specification.md) drops the two
  kinds, and the [configuration guide](../guide/configuration.md) describes `x-expected-files`
  with `name` alone.

---

## See Also

### Related Decisions

- [ADR 0001](0001-repository-boundary.md): Refines. The consumer owns its index types; the
  structure of its folders is checked outside Anagraphe.
- [ADR 0004](0004-findings-output.md): Relates to. Two finding kinds are removed, against the
  stable kinds that ADR 0004 keeps for the baselines.
- [ADR 0011](0011-read-distribution.md): Extends. The read package gains two readers.
- [ADR 0013](0013-index-field-keys.md): Amends. The index types lose `required` and `role`, and
  the resolution of the type moves into `anagraphe-read`.

### References and Resources

- [Decision of Geonexus on tool roles][tool-roles]

[tool-roles]: https://github.com/esther-poniatowski/geonexus/blob/main/docs/_decisions/tool-roles.md
