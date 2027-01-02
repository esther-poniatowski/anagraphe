# Logical targets

A record of one tool often refers to a record held by another tool, or to a unit inside that record, possibly in another repository. A contact profile names an audience, and a notation entry denotes a quantity of a model. Such a reference is written as a **logical target**, which names the record by its identifier rather than by its path, so that a move of the file leaves the target valid. The form of a target is published by Anagraphe, which also checks the targets of a repository. The reason for each choice is recorded in the [decision on logical targets](../adr/0006-logical-targets.md), and the reading of a target by any tool is fixed by the [specification of the targets](../specification/logical-targets.md).

## Write a target

A target is a mapping with at most three keys:

| Key | Content | Required |
| --- | --- | --- |
| `repository` | the identifier of a repository, derived from its remote or its folder, or declared in its `anagraphe.yml` | no; an absent repository names the repository holding the citing file |
| `id` | the identifier of a record, unique within its repository | yes, unless the target names a repository |
| `unit` | the identifier of a unit inside the record | no; an absent unit names the whole record |

The same mapping is written in a YAML record and in the frontmatter of a Markdown note. A target inside a list should take the flow form on one line:

```yaml
# a record of the same repository
profile: {id: kriegeskorte_nikolaus}
# a unit of a record of another repository
source: {repository: mixture-input-encoding, id: ans.grokking.slow-structured-representation, unit: eta_rep}
# a repository, and thereby the project that it holds
project: {repository: mixture-input-encoding}
```

A target must not hold a path, a URL, a title or an alias. Identifiers are compared case by case, so `N` and `n` name two units.

## Declare the identifiers

The identifier of a repository is derived, so most repositories need not declare one. The derivation takes the first of these names:

1. the override `repository.id` of `anagraphe.yml`, when the configuration declares it;
2. the name of the remote `origin`, without `.git`: `git@github.com:lab/geonexus.git` names `geonexus`;
3. the name of the folder of the root.

A name is kept only when it is a repository identifier: lowercase letters and digits, in groups joined by single hyphens. Without such a name, the repository has no identity. The identifier can be overridden in the section `repository` of `anagraphe.yml`, which also lists the former identifiers of the repository:

```yaml
repository:
  id: symmetry-lens-on-representations   # optional; a fork declares the identifier it continues
  retired: [symmetry-lens]               # former identifiers, never reused
```

Every command stops with a configuration error on a section holding another key, an identifier outside the pattern, or a list `retired` holding the override. Every command that derives the identity stops on a list `retired` holding the derived identifier. Without an override, the warning `identity-disagreement` is raised by a remote and a folder naming two different identifiers; the identifier of the remote is kept until the identifier is declared in the section. The manifest `repository.yml`, which declared the identifier before, is retired. A `repository.yml` left at the root is reported as `retired-repository-manifest`; when it declares another identifier or other former identifiers than the configuration, the finding names the section to write before deleting the file.

The identifier of a record is declared in the field named by `x-identifier`, a dotted path of property names, at the root of the schema of its contract:

```yaml
x-identifier: identity.id
properties:
  identity:
    properties:
      id: {type: string}
```

A record whose schema declares no `x-identifier`, and a note without a schema, take the key `id` of the metadata source declared for the file in the section `metadata` of `anagraphe.yml`, as stated in the [configuration guide](configuration.md). The built-in sources read the frontmatter of a note, and the top level of a YAML or JSON document, then its block `metadata`. A TOML document is a record when a `toml` source is declared for it by a rule.

When `id` is held by several key paths of the source, the identifier is given by the first path in the declared order. A later path holding another value is reported as `invalid-identifier` at that path, and the record keeps the identifier of the first path:

```yaml
# a YAML record under the built-in source: its identifier is first, and /metadata/id is reported
id: first
metadata: {id: second}
```

## Declare the units

A unit is a place inside a record that can be named by a target:

- in a YAML record, an item of an array, whose definition carries `x-identifier` naming the field of the identifier of each item;
- in a YAML record, an object held by a property, whose definition carries `x-identifier` naming the field of its identifier, which makes the object a single unit;
- in a Markdown note, a block anchor, named without its caret: `{id: mixture-input, unit:
  definition}` names the block `^definition` of the note declaring `id: mixture-input`.

A heading is not a unit. The units of one record share one namespace, so an identifier held by two units is reported by the check as `duplicate-unit`. An identifier of an item or of a single object outside the pattern of a unit identifier, such as `eta.rep`, is no unit, and is reported by the check as `invalid-identifier` at the field of the identifier. The keyword `x-identifier` is not read inside a branch of `anyOf` or `oneOf`.

```yaml
properties:
  ideas:
    type: array
    items: {$ref: '#/$defs/idea'}
  sought:
    x-identifier: id
    type: [object, 'null']
    properties:
      id: {type: string}
$defs:
  idea:
    x-identifier: id
    properties:
      id: {type: string}
```

## Declare a reference to a unit of the same record

A field whose value names a unit of the same record must declare `x-units`, the list of the units admitted by the field. Each entry is a field path from the root of the record, as stated in the [field-path specification](../specification/field-paths.md), and names either an array whose items declare `x-identifier`, or an object that declares `x-identifier` as a single unit; an entry naming a single object must end on a key. The value of the field is the identifier of a unit named by one of these entries, or an array of such identifiers:

```yaml
properties:
  sought:
    x-identifier: id
    properties:
      id: {type: string}
  moves:
    type: array
    items: {$ref: '#/$defs/move'}
  posits:
    type: array
    items: {$ref: '#/$defs/posit'}
$defs:
  move:
    x-identifier: id
    properties:
      id: {type: string}
      inputs:
        x-units: [moves, posits]
        type: array
        items: {type: string}
      determines:
        x-units: [sought, moves]
        type: string
  posit:
    x-identifier: id
    properties:
      id: {type: string}
```

In a record of this schema, each entry of `inputs` names a move or a posit of the same record, and `determines` names the single sought or a move. Each identifier that names no admitted unit is reported by the check of the targets, as listed in the section "Check the targets" below.

An array of units may be nested in the items of another array. That array is then named in every item by the wildcard `[*]`: in a record whose `messages` each hold an array `moves`, the moves of every message are admitted by the entry `messages[*].moves`. The reading of the keyword is stated in the [logical targets specification](../specification/logical-targets.md).

## Declare a reference to a field of the same record

A field whose value names a field of the same record must declare `x-own-field: true`. The value is a field path from the root of the record, or an array of such paths. For example, a list of decisions may name the fields fixed by each decision:

```yaml
decisions:
  type: array
  items:
    properties:
      affects:
        x-own-field: true
        type: array
        items: {type: string}
```

In a record of this schema, `affects: [identity.label, scope.questions]` names two fields of the record. A path that reaches no field is reported by the check as `unknown-field-reference`.

## Declare a target field

A target field is declared in a consumer schema by a reference to the definition `target` of the resource of Anagraphe, through its absolute URI. The contracts admitted for the record of the target are listed under `x-target-contract`:

```yaml
profile:
  $ref: 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml#/$defs/target'
  x-target-contract: ['geonexus:contact', 'homilia:contact']
  not: {required: [unit]}
```

An entry `namespace:name` admits every version of that contract, and an entry `namespace:name@n` admits that version only. A field whose tool reads the fields of the target record should therefore pin the version. A field that admits a record of any contract, or a Markdown note, must omit `x-target-contract`. A unit, or a repository, can be required or forbidden in a field by `required` and `not` beside the `$ref`, as enforced by every validator of the consumer.

The consumer must also select Anagraphe as a source of resources in its own record of schema resources, so that the resource is materialized by Kleisis. The definition is recognized by Anagraphe through its URI, and the materialized copy is not read.

## Check the targets

The check is enabled by the section `targets` of `anagraphe.yml`. The schema registry through which records reach the schemas of their contracts is declared in this section, as in the section `bindings`:

```yaml
targets:
  records:
    registry: specs/schema-registry.yml
```

| Key | Content | Default |
| --- | --- | --- |
| `records.registry` | the schema registry of Kleisis, relative to the root | no record reaches a schema: the check reads the default identifiers and the identity only |
| `records.binding` | the key of a record naming its contract | `_schema` |
| `records.required` | a [condition](configuration.md) on the records that must name a contract, such as `{types: [yml], paths: [/contacts/]}` | no record is required to name one |
| `exclude` | files left out of the check, after the shared exclusions | none |
| `read_sides` | the places where other read sides declare their implemented versions, each `{path, pointer}`, as stated in the section "Compare the read sides" below | none |

A record that names no contract has no schema, so it is skipped by every rule declared by a schema. The records that must name a contract are selected by the key `records.required`, and the reason of its form is recorded in [ADR 0019](../adr/0019-records-without-contract.md).

To find the identifiers, the command `anagraphe targets check` reads every Markdown note, every YAML or JSON document, and every TOML document with a `toml` source of the repository. The command `anagraphe check` does the same, beside the checks of the other declared sections. A file of a nested repository, such as a submodule, belongs to that repository and is not read. The identifiers and the targets of the selected files are then reported by the check:

| Kind | Level | Issue |
| --- | --- | --- |
| `invalid-target` | error | a target field holds a value that is not a mapping, holds another key, names neither a record nor a repository, holds a unit without a record, or holds a component outside its pattern |
| `invalid-identifier-declaration` | error | `x-identifier` is not a dotted path of property names, or names no property of its schema |
| `invalid-target-contract` | error | `x-target-contract` is not a non-empty list of contract identifiers |
| `invalid-units-declaration` | error | `x-units` is not a non-empty list of field paths, each naming an array of the record whose items declare `x-identifier` or an object that declares it; the field is not checked |
| `invalid-own-field-declaration` | error | `x-own-field` holds a value other than `true`; the field is not checked |
| `missing-identifier` | error | a record of a contract whose schema declares `x-identifier` holds no value there |
| `invalid-identifier` | error | an identifier lies outside the pattern of a record identifier, the identifier of an item or of a single object lies outside the pattern of a unit identifier, or a later key path of the metadata source holds another identifier; reported at the field |
| `duplicate-identifier` | error | one identifier is held by two records of the repository; reported at each record |
| `duplicate-unit` | error | one identifier is held by two units of one record; reported at the identifier of each declared unit, or once at the record when it is held by block anchors only |
| `identity-disagreement` | warning | no override is declared, and the remote and the folder name two different identifiers; reported at the configuration file |
| `retired-repository-manifest` | warning | a `repository.yml` is left at the root |
| `unknown-record` | error | the identifier of a target of the same repository is held by no record of the repository, and is not retired |
| `renamed-repository` | warning | the target names a former identifier of the repository, listed under `repository.retired` of `anagraphe.yml`; the target is resolved in the repository |
| `renamed-target` | warning | the target names an identifier retired with a successor |
| `retired-target` | error | the target names an identifier retired without a successor, or whose successors reach no record |
| `unknown-unit` | error | the record of a target holds no unit of its identifier |
| `ambiguous-unit` | error | two units of the record of a target hold its identifier |
| `unknown-unit-reference` | error | a value of a field declaring `x-units` names no unit admitted by the field; reported at the value |
| `unknown-field-reference` | error | a value of a field declaring `x-own-field` names no field of its record; reported at the value |
| `target-contract-mismatch` | error | the contract of the record of a target matches no entry of `x-target-contract` |
| `unbound-target` | error | the field declares `x-target-contract`, and the record of its target declares no contract |
| `unbound-record` | error | a record selected by `records.required` names no contract under the binding key, so no rule of a schema applies to it; reported at that key |
| `unreadable-record` | error | the frontmatter or the document of a record cannot be parsed |
| `invalid-key` | error | a mapping of a record holds a key that is not a string, such as a plain `true` or `1`, and no field path can name the key; reported at the mapping holding the key |
| `unresolved-schema-reference` | error | a `$ref` of a schema names no readable node of the repository |
| `unreadable-schema` | error | the schema of a contract of the registry cannot be read |

A target of the same repository is one without `repository`, or one whose repository equals the identifier of the repository or one of its former identifiers. A repository without identity therefore resolves only its targets without `repository`, and those naming one of its former identifiers. Every other target is read by the record resolver, with the findings listed in the section "Resolve targets into other repositories" below. A target naming a duplicated identifier receives no finding of its own, since its cause is reported by `duplicate-identifier`. A target naming a duplicated unit is reported as `ambiguous-unit`, beside the `duplicate-unit` of its record, because the record may belong to a repository not read in full by the check.

The record registry is named by the section `records`, so the retired identifiers are read by the check only when that section is declared. For a target naming an identifier retired by a rename, the successors are followed by the check to the record holding the last one. That record is named by the finding `renamed-target`, which also states the target to write instead. The unit and the contract of the target are then applied to that record. When the registry is absent or invalid, no retired identifier is read, so a target naming one is reported as `unknown-record`.

Each finding names its file and the JSON Pointer of the target, of the identifier, or of the declaring keyword of a schema, and that pointer is printed in the text report at the start of the detail. A note does not change the exit status, and its severity is decided by the gate that reads the findings log. When a record or a schema cannot be read, the run is declared incomplete in the findings log.

The same record may be validated against its schema by a domain tool, which may report an invalid target as well. The finding `invalid-target` is still reported by Anagraphe, which can thus be used without that tool. In a gate running both tools, one of the two findings should be removed through the suppressions of the gate.

## Compare the read sides

A repository may hold a second read side of the addressing: a host that bundles the TypeScript package `@anagraphe/read`, such as the Obsidian plugin Ekphrasis once the package is adopted by this plugin. The two read sides must implement the same versions of the specification, so the host must write the `IMPLEMENTED_SPECIFICATION` of the package into a file, and that file must be named in the section `targets` under `read_sides`:

```yaml
targets:
  read_sides:
    - {path: .obsidian/plugins/ekphrasis/manifest.json, pointer: /anagrapheRead}
```

| Key | Content |
| --- | --- |
| `path` | the JSON or YAML file holding the declaration, relative to the root; a suffix `.json` selects JSON |
| `pointer` | the JSON Pointer of the declaration in the file, the empty pointer for the whole file |

The declaration maps the keys `addressing` and `registry` to strings, as defined in the [logical targets specification](../specification/logical-targets.md) under "Versioning". In the manifest of such a plugin, the declaration stands beside the keys of the manifest:

```json
{
  "anagrapheRead": {
    "addressing": "https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml",
    "registry": "anagraphe:record-registry@1"
  }
}
```

Until the release that follows 0.10.0, the declaration also held the key `repository`, the contract of the retired manifest. A read side of 0.10.0 therefore differs on that key, and is reported by the comparison until both read sides take the same release.

Each declaration is compared, key by key, with the `IMPLEMENTED_SPECIFICATION` of Anagraphe by the commands `anagraphe targets check` and `anagraphe check`, even when only some files are selected by the command. Each finding names the declared file, and the declared pointer as its locus:

| Kind | Level | Issue | Repair |
| --- | --- | --- | --- |
| `read-side-mismatch` | error | the declaration differs from the versions of Anagraphe; the detail names each differing key, with the declared and the implemented value | align the releases of the two read sides |
| `unreadable-read-side` | error | the file cannot be read or parsed, the pointer names an absent node, or the value is other than a mapping of strings to strings | correct the file or the pointer |

On a malformed key `read_sides`, such as a pointer holding `~2` or a path outside the repository, the command stops as on any invalid configuration. The comparison covers the identifiers of the versions only: a definition added to the resource `addressing.v1` keeps its `$id`, so two read sides declaring that `$id` may still differ by such an addition, as the field paths of [ADR 0008](../adr/0008-field-paths.md) are.

## Keep the record registry

The records of a repository cannot be walked by a resolver in another repository, so a repository must commit a **record registry** once it declares a record identifier, or once one of its records is targeted by another repository. The registry maps the identifier of each record to its file, and keeps every retired identifier permanently. The reason for each choice is recorded in the [decision on the record registry](../adr/0007-record-registry.md).

### Write the registry

The registry is enabled by the section `records` of `anagraphe.yml`, which requires the section `targets`, whose walk supplies the records. The schema registry of the contracts, named by the key `registry` of the section `targets`, is another file:

```yaml
targets:
  records:
    registry: specs/schema-registry.yml
records: {}
```

| Key | Content | Default |
| --- | --- | --- |
| `path` | the file of the registry, relative to the root | `.record-registry.yml` at the root |

The default name is hidden, since tools alone read and write the registry. The file must still be committed, because its retired identifiers can be recovered by no command. In a repository that holds the former default, `record-registry.yml`, the file must either be renamed to `.record-registry.yml` or be declared by `records: {path: record-registry.yml}`. Until then, every command that reads the configuration stops with the two remedies.

Once the section is declared, the registry is created by the command `anagraphe records write`, and the file must then be committed. The registry is generated from the walk of the command `anagraphe targets check`, with its exclusions and with the identifier fields declared by `x-identifier`. The retired identifiers of the current file are carried over. The registry is a YAML document of the contract `anagraphe:record-registry@1`, whose two mappings are keyed by identifier and sorted:

```yaml
# Generated by anagraphe records write; do not edit by hand.
_schema: anagraphe:record-registry@1
repository: geonexus
records:
  andre_jean-baptiste: {path: contacts/andre_jean-baptiste.yml, format: yaml}
  mixture-input: {path: notes/mixture-input.md, format: markdown}
retired:
  former-id: {date: 2026-11-20, replaced_by: mixture-input}
  removed-id: {date: 2026-11-21}
```

The key `repository` holds the identifier of the repository. When that identifier changes, such as after a renamed remote, the registry is reported by the check as stale, so an identity never changes silently. Each entry of `records` holds the path of its record and its format, `markdown`, `yaml`, `json` or `toml`. An entry holds no digest of the bytes of its record, so it changes only when its record appears, disappears, moves or changes its identifier. The same bytes are yielded by a second write. Beyond its schema, the contract requires that no chain of `replaced_by` return to an identifier already left by that chain.

The file is left unchanged by the write when the records or the registry hold a defect:

- a record cannot be read, or holds a missing, invalid, duplicate or retired identifier;
- an identifier of the current registry names no record, and is not retired;
- a `replaced_by` names neither a record nor a retired identifier;
- the current registry cannot be read or parsed, or violates its contract;
- the repository has no identity, reported as `unidentified-repository`;
- a schema of the schema registry cannot be read, and the walk misses the identifiers declared through that schema.

Each defect is printed by a refused write at its file, under the kind reported for it by the check of the targets or of the registry.

### Rename or remove a record

An identifier can leave `records` only through the command `anagraphe records retire`. The identifier is moved by this command into `retired`, with the date of the day. Therefore, a rename of a record takes three steps:

1. change the identifier in the record;
2. retire the former identifier with its successor, `anagraphe records retire former-id
   --replaced-by new-id`;
3. write the registry with `anagraphe records write`.

A record is removed in the same steps: delete the record, retire its identifier without `--replaced-by`, then write the registry. The identifier is refused by the command `retire`, which changes no file, when:

- the registry does not exist, or is invalid;
- a schema of the schema registry cannot be read, and the identifier may be held unseen by a record;
- the identifier is still held by a record;
- the identifier is already retired;
- the identifier is not listed under `records`;
- the successor is neither a record nor a retired identifier;
- the successors of the successor return to the identifier.

A retired identifier must not be reused, and is removed from `retired` by no command.

### Check the registry

The registry is compared with the records of the walk by the command `anagraphe records check`, which writes no file; this check is also run by the command `anagraphe check` when the section `records` is declared. Each finding names the registry, and the JSON Pointer of the entry or of the value at fault, such as `/records/mixture-input` or `/retired/former-id`. A finding of the whole file holds the empty pointer:

| Kind | Level | Issue | Repair |
| --- | --- | --- | --- |
| `invalid-record-registry` | error | the registry cannot be read or parsed, or violates `anagraphe:record-registry@1`; no other comparison runs | restore the last valid registry from Git, then write the registry |
| `stale-registry` | error | the registry is absent; `records` omits a record, lists it with another path or format, or lists a retired identifier; `repository` differs from the identifier of the repository; or the file holds the generated entries in another written form | write the registry |
| `vanished-identifier` | error | an identifier of `records` names no record, and is not retired | retire the identifier, with its successor after a rename |
| `reused-identifier` | error | a retired identifier is held by a record | give the record another identifier |
| `unknown-successor` | error | a `replaced_by` names neither a record nor a retired identifier | give the successor back to the record that replaced it, then rename that record in three steps |

Each defect is reported under one kind. Therefore, an entry naming no record is `vanished-identifier` when its identifier is not retired, and `stale-registry` when it is. An identifier held by two records is not compared, since that defect is reported by `duplicate-identifier` of the check of the targets. The entry of a record that cannot be read is not compared either.

## Migrate the contracts of the records

When a domain tool publishes a new version of a contract, that tool must migrate the fields of its records, while Anagraphe rewrites the contract named by each record under its binding key, `_schema` by default. Each former contract and its successor must be listed in a migration plan, in the contract `anagraphe:migration-plan@1`:

```yaml
_schema: anagraphe:migration-plan@1
contracts:
  - {from: 'geonexus:contact@16', to: 'geonexus:contact@17'}
  - {from: 'geonexus:audience@1', to: 'geonexus:audience@2'}
```

The plan is read by the command `anagraphe records migrate --plan PATH`, which then rewrites the binding key of every record of the walk of the check of the targets that names a `from`. The mappings apply simultaneously: each record takes the `to` of the contract named by it before the migration, and no mapping is chained. The characters of the value alone are replaced, in the frontmatter of a note, in a YAML or JSON document, or at the top level of a TOML document, so the comments, the quoting, the order of the keys and the line breaks of each file are kept. The record registry and the plan itself, when it lies in the repository, are never rewritten. The command requires the section `targets` with its schema registry under `records`, and rejects the plan, with status `2`, when:

- the plan cannot be parsed, or violates `anagraphe:migration-plan@1`;
- a `from` or a `to` is not a contract identifier, under the grammar of Kleisis;
- a `from` equals its `to`, or is listed twice;
- a `to` is also a `from`, so the order of the two mappings would be ambiguous;
- a `to` is no contract of the schema registry of the records.

Each rewritten record is parsed again, and must read as the record before with its new contract. A record that cannot be rewritten so is reported as `unmigratable-record`, such as a frontmatter written with Windows line breaks, or a key written twice. A record that cannot be read is reported as `unreadable-record`, since it may name a migrated contract. The migration is blocked by either issue, and then writes no file and exits with status `1`. Otherwise, every changed file is replaced at once, and all are restored when one replacement fails. Each changed file is printed on one line, `path:line: _schema: from -> to`.

| Option | Effect | Status |
| --- | --- | --- |
| none | applies the plan | `0`, or `1` when an issue blocks the migration |
| `--dry-run` | lists the changes, and writes no file | `0`, or `1` when an issue would block the migration |
| `--check` | reports each record to migrate as `pending-migration`, and writes no file; takes `--format sarif` and `--output` | `1` when a record would change, or an issue blocks |

After the records are migrated by the domain tool, a gate should run the command `anagraphe records migrate --plan PATH --check`, so that no record keeps a former contract. When the two contracts declare their identifier in different fields, the identifiers change with the contract; the registry is then reported as stale by the command `anagraphe records check`, and must be written again by the command `anagraphe records write`.

## Resolve targets into other repositories

A target into another repository is read by the record resolver at a selected state of that repository: a full commit, never a branch, a tag or a working tree. That state is selected for each repository identifier by the resolution context of the checked root:

- each submodule of the root yields an entry. The commit is selected by the gitlink in the index, and the repository is named by the identity of the state at that commit: the override `repository.id` of its `anagraphe.yml`, else the name of the remote of the submodule;
- the other repositories are declared in the section `resolution`, each with a full commit and a remote address.

```yaml
resolution:
  repositories:
    mixture-input-encoding:
      commit: 0123456789abcdef0123456789abcdef01234567
      remote: https://github.com/lab/mixture-input-encoding.git
      config: settings/anagraphe.yml
  local: .anagraphe-repositories.yml
  config: settings/anagraphe.yml
```

| Key | Content | Default |
| --- | --- | --- |
| `repositories` | each cited repository identifier with its `remote`, an address in the form `https://`, `http://`, `ssh://`, `git://` or `user@host:path`, without credentials; optionally its `commit`, 40 or 64 hexadecimal digits, which selects the state to read; and optionally, with `commit`, its `config`, the path of `anagraphe.yml` in the selected state, relative to the root of that repository | no declared repository |
| `local` | the machine file of the local clones, relative to the root, which must be ignored by Git | no machine file |
| `config` | the default place of `anagraphe.yml` in every selected state, submodules included, relative to the root of that state, read only when the file is held by no accepted place of the state | no default place |

The command stops when a repository declared under `repositories` is also held as a submodule, or when an entry names the repository of the root. The command also stops on a key `config`, of an entry or of the section, that is not a path inside the repository, such as an absolute path or a path climbing above its root. The commit of a declared repository moves only when it is edited by the researcher, so the same states are selected in two clones of one commit.

A declared repository without `commit` is named by its address alone, and the context selects no state of it ([ADR 0009](../adr/0009-record-resolver.md#repositories-named-by-their-address)). A target that names the repository itself, such as a connected project, then resolves without any reading and without a finding, so a root may name a private repository that cannot be read by its gate. A target naming a record of that repository receives `unknown-repository`, since the record is held by no state. The entry admits no `config` and is skipped by the command `anagraphe states fetch`. Every command that reads the resolution context stops when the same repository is also held as a submodule:

```yaml
resolution:
  repositories:
    symmetry-lens-on-representations:
      remote: https://github.com/lab/symmetry-lens-on-representations.git
```

The machine file maps a repository identifier to the path of a local clone, relative to the folder of the file or absolute, as in `mixture-input-encoding: ../mixture-input-encoding`. Its paths belong to one machine, so the file must not be committed. A machine file outside the repository can be named by the environment variable `ANAGRAPHE_REPOSITORIES`, which replaces the key `local`. The command stops on a machine file inside the repository that is not ignored by Git. A file named by `local` may be absent, as on the host of a gate, whereas a file named by the variable must exist. The clones serve the declared repositories; a submodule is read from its own folder.

The state of the named repository is selected by the resolver, which then reads its configuration. The file is located inside the state by Hodegos, through its port of files: at the path named by the key `config` of a declared entry, read alone, as a file of a working tree is named by the option `--config`; else at the accepted places of the state, its root, `.config/` and `config/`; else, when the file is held by none of them, at the default place named by the key `config` of the section. When the states of a root keep the file at one place outside the accepted places, such as `settings/anagraphe.yml`, that place therefore needs to be named only once, and every selected state, submodule or declared repository, is read there. A default place holding no file in a state is no finding by itself: the state is read without configuration, as when it holds none. Its identity then derives from its remote: a state without identity yields `invalid-target-repository`, or leaves a submodule unnamed, and a state with identity leaves its targets unverified, as stated by `unverified-target`. The identity of the state is derived by the resolver from that configuration and the remote of the state. The record registry named by the section `records` is read next, and finally the registered record. A target without `id` names the repository itself, and resolves once the identity of the state equals the named identifier. A record of another repository follows a contract whose schemas are not carried by the selected state, so those schemas are read by the resolver through the schema registry of the checked repository. The findings of each step are added to those of the check:

| Kind | Level | Issue |
| --- | --- | --- |
| `renamed-repository` | warning | the target names an identifier retired in the configuration of a state of the context; the identifier is followed by the check to the current one |
| `unknown-repository` | error | the context selects no state of the named repository |
| `unreadable-target-state` | warning | the selected state is absent from the machine, or its access is denied; or a submodule whose state names no repository may hold the named repository |
| `invalid-target-state` | error | the bytes of the selected state fail the verification of the provider |
| `invalid-target-repository` | error | the state has no identity, or its identity differs from the named identifier; or the key `config` of its entry names no file of the state, and the detail states that place, the repository and the commit; or the state holds two configuration files, a link or a folder at a place of the configuration, a configuration that cannot be parsed, an invalid section `repository`, or a configuration naming no registry inside the repository |
| `unverified-target` | note | the state holds no configuration, no section `records`, or no registry at the declared path; or the schemas of the contract of the record, which may declare its identifier field, its units or further contracts, are not held by the checked repository |
| `invalid-record-registry` | error | the registry of the state violates `anagraphe:record-registry@1`, or names another repository |
| `unknown-record`, `renamed-target`, `retired-target` | as above | the identifier of the target, looked up in the registry of the state |
| `escaping-target-path` | error | the registered path leaves the state |
| `linked-target-path` | error | the registered path names a symbolic link, never followed by the resolver |
| `stale-target-registry` | error | the registered path names no file, or a record holding another identifier |
| `unreadable-record` | error | the record cannot be parsed in its registered format |
| `unknown-unit`, `ambiguous-unit`, `target-contract-mismatch`, `unbound-target` | error | as for a target of the same repository |

Each selected state is read by the Git provider from the objects of its commit, never from a working tree, in the first store of the machine holding the commit:

1. the clone of the entry: the folder of a submodule, or the clone named by the machine file for a declared repository;
2. the cache of the machine: one bare Git repository, `anagraphe/states` below the cache folder of the user, or the folder named by the environment variable `ANAGRAPHE_CACHE`.

Every object read by the provider is hashed: the commit, each tree along the path, and the file. The hash is then compared with the identifier that named the object. An object whose bytes differ yields `invalid-target-state`, and a commit held by no store yields `unreadable-target-state`, whose detail names the command for fetching it. A target into a repository outside the context receives `unknown-repository`.

The network is used only by the command `anagraphe states fetch`. Each state of the context held by no store of the machine is fetched into the cache, with the commit and its tree alone, from the remote of the context: the address of a declared repository, or the address of a submodule in `.gitmodules`, a relative address being resolved against the remote of the root. Credentials come from the configuration of Git on the machine, and are never requested by a prompt of Git. Each state is printed as `held`, `fetched`, `no-remote`, `unavailable`, `denied` or `failed`, and the command exits with status `1` when a state stays absent from the machine.

In the gate of a repository whose targets name another repository, the fetch must run before the check. To read a private repository, a workflow of GitHub can pass its token to Git as a header, here built from a secret `READ_TOKEN`:

```yaml
- name: Fetch the selected states
  env:
    READ_TOKEN: ${{ secrets.READ_TOKEN }}
  run: |
    header="Authorization: Basic $(printf 'x-access-token:%s' "$READ_TOKEN" | base64 | tr -d '\n')"
    git config --global http.https://github.com/.extraheader "$header"
    anagraphe states fetch
```

## Rename a repository

A repository identifier is renamed by the command `anagraphe repository rename OLD NEW`. The rename is recorded by this command in the renamed repository. The citers of `OLD` are then rewritten in every repository checked out under the root of the command, so that their targets and their resolution context name `NEW`.

No folder, remote or submodule is renamed by this command. These are renamed by a separate command of Architekta, which calls no tool of Anagraphe. The renamed repository is named by its folder in both commands, so either can run first.

### Run the rename

The root of the command is the composing repository whose submodules hold the projects. The root is located as for every command: by the option `--root`, else from the current folder upwards. A rename run inside a submodule therefore takes that submodule as its root, and rewrites no citer outside it. The folder of the renamed repository, read from the current folder, is named by the option `--repository PATH`, which defaults to the root. To print the plan of renaming `x-lab` at `projects/x` without changing any file, run the command below at the composing repository:

```sh
anagraphe repository rename x-lab x-hub --repository projects/x --dry-run
```

The plan holds one line per edited value, in the form `edit PATH:LINE: POINTER: OLD -> NEW`, at the path of the file from the root and the line of the value after the rename. An item added to a list reads `+ NEW` in place of `OLD -> NEW`, and a file created by the rename opens its line on `create`. Each warning follows on a line of its own, and the plan is closed by a summary line with the counts of the edits, the files and the repositories.

Without the option `--dry-run`, the command asks for a confirmation on a terminal. The plan is applied without the question under the option `--yes`. Without a terminal and without `--yes`, the command stops with status `2`, and a declined confirmation exits with status `1`. All changed files are written at once, or none, and the command commits nothing. The researcher must commit the files listed by the plan, in one commit per repository. The JSON form of the plan, printed under the option `--format json`, is described in the [CLI reference](cli-reference.md).

### Edited values

The scope of the rename is the root and each submodule of its index checked out in its folder. In that scope, four kinds of value are edited by the rename, each in place, so the comments, the quoting and the order of the keys of each file are kept:

- in the renamed repository, the identifier `OLD` joins the list `repository.retired`, and an override `repository.id` equal to `OLD` becomes `NEW`. The list, the section and the file `anagraphe.yml` are created when absent;
- in the renamed repository, the key `repository` of the record registry becomes `NEW` when it names `OLD`;
- in each repository of the scope, the key `OLD` of the mapping `resolution.repositories` becomes `NEW`, and the commit and the remote of the entry keep their values;
- in each repository of the scope, every logical target naming `OLD` names `NEW`, in the target fields declared by the schema registry of the repository.

A submodule of a submodule, a repository declared under `resolution.repositories` and a clone outside the root lie outside the scope, so their citers keep `OLD`. Once their context selects a state of the renamed repository under `NEW`, the resolver follows `OLD` to it with the warning `renamed-repository`.

A declared entry keeps its commit, and the researcher must move that commit to a state recording the rename. When the renamed repository declares an override, the state at the former commit is identified as `OLD`. Until the commit moves, `invalid-target-repository` is therefore reported by the resolver for the entry keyed `NEW`.

### Refusals and warnings

The rename is refused by the command, which writes no file and exits with status `1`, in five cases. Each refusal is printed on standard error after the prefix `rename: refused:`, and the five cases are:

- the identifier `NEW` is already a former identifier of the renamed repository;
- the renamed repository is identified as neither `OLD` nor `NEW`;
- another repository of the scope is identified as `OLD` or `NEW`;
- the identifier `NEW` is already declared under `resolution.repositories` by a configuration of the scope;
- the identity, the key of the record registry or the resolution context cannot be rewritten in place.

Each value left unchanged is printed by the rename as a warning, and a warning keeps the exit status at `0`. The warnings take the kinds below:

| Kind | Value left unchanged |
| --- | --- |
| `derived-identity` | the renamed repository derives `OLD` from its remote, or from its folder when it has no remote; every command in it stops until that name becomes `NEW` |
| `kept-clone` | a machine file maps `OLD` to a local clone; the file belongs to one machine, and must be updated by its owner |
| `unrewritable-target` | a target cannot be rewritten in place, such as a target of a TOML document, and keeps `OLD` |
| `unreadable-record` | a record cannot be read, so whether it names `OLD` is unknown |
| `unread-repository` | the configuration of a submodule other than the renamed repository cannot be loaded, so none of its citers is rewritten |
| `invalid-record-registry` | the record registry of the renamed repository cannot be read, so its key `repository` keeps `OLD` |
| the kind of the schema defect, such as `unreadable-schema` | a schema of the schema registry cannot be read, so the targets of the records bound to it are not read |

On an invalid configuration of the root or of the renamed repository, the command stops with status `2`, since both must be edited.

## Read targets from a tool

Targets can be read by a tool written in Python through the interface of the read distribution `anagraphe-read`, the module `anagraphe_read`. Two targets written in one repository are compared by the script below:

```python
from anagraphe_read import Target, open_repository

reader = open_repository(root)
own = reader.identity.id
same = Target.parse(a).normalized(own) == Target.parse(b).normalized(own)
```

The identity of the root derives from the section `repository` of the configuration, the remote of the root and its folder. `Target.parse` raises `InvalidTarget`, whose `reason` names the first failed check.

The record of a target into another repository is read by the same `reader`, through a provider of the states, the Git provider of the machine by default:

```python
from anagraphe_read import Outcome

resolution = reader.resolve(target)
if resolution.outcome is Outcome.RECORD:
    read = reader.read(resolution, contracts)
```

`resolve` returns the outcome, the target followed to its current identifiers, its provenance and its findings; `read` returns the bytes of the record, their provenance and the findings of its verification. A provider implements the protocol `StateProvider`, whose method `read(state, path)` returns a `Blob` with its mode, or the reason why the path cannot be read. The class `MemoryProvider` serves states declared in memory, for tests. The cases that must be passed by every resolver are held in the file `specs/conformance/resolution.yml`.
