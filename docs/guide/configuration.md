# Configuration

The configuration file `anagraphe.yml` binds Anagraphe to one repository. Without the option `--config`, a command reads `anagraphe.yml` at the one place of the repository root that holds it: the root itself, its subfolder `.config/`, or its subfolder `config/`. When two places hold the file, the command stops with an error naming both. A file named by `--config` is read from the current folder, and its absence is an error. Hodegos resolves the root and the places, as its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states, and the [CLI reference](cli-reference.md) states how a command finds the root. No other folder is searched: a file kept in another folder, such as `config/tools/`, is named by `--config`.

The configuration of a state of another repository, read by the record resolver, lies at the same places of that state. A root whose states keep the file at another place names that place by the key `resolution.config`, read in each selected state that holds no file at the accepted places. The key `config` of an entry of `resolution.repositories` names the place of one declared state, read alone. The [targets guide](targets.md) states both keys. The file names its format under `_schema`, as its first key, and a command stops with status 2 when the key is absent or holds another value than `anagraphe:configuration@4`. The file also declares one section per capability: `indexes` to generate the indexes, `references` to check the references between files, `bindings` to resolve the bindings of texts, and `targets` to check the logical targets between records and the versions declared by the other read sides. The section `records` names the record registry and enables its commands. A section left out disables its capability. The optional section `repository` overrides the identifier that Anagraphe derives for the repository, and lists its former identifiers; it enables no command. Each declared path is relative to the repository root selected by the root option. Absolute paths and paths that resolve outside that root are invalid.

## Layout of the file

A configuration enabling the indexes and the references declares the sources of metadata, the shared exclusions, the section `indexes` with its index types and its metadata schema, and the section `references` with its defaults:

```yaml
_schema: anagraphe:configuration@4
metadata:
  - when: {types: [toml]}
    from: {toml: [project]}
exclude:
  paths: [build/]
indexes:
  entry_point: _index.md
  index_types: config/index-types
  default_index_type: module
  metadata_schema: specs/schemas/metadata.schema.yml
references: {}
```

The contract `anagraphe:configuration@4` is published as a JSON Schema, [`configuration.v4.schema.yml`](../../packages/read-python/src/anagraphe_read/data/schemas/configuration.v4.schema.yml). A repository that selects this contract in its configuration of Kleisis can validate its own `anagraphe.yml` as any other record. The schema states the keys and the form of each value. The commands also verify the conditions that depend on the repository, such as the existence of a file.

A configuration in a former format stops the command. The message of the command names each change to write. The format `anagraphe:configuration@4` adds the keys stated in the sections "Place the index types", "Bind the fields to keys" and "Close the metadata of an index" below. The section "Migrate from a vocabulary" lists the changes from `anagraphe:configuration@2`.

The metadata sources and the shared `exclude` apply to every section, and each section may exclude further files under its own `exclude`, as the next sections state. The [reference specification](references.md) states the keys of the section `references`, the [bindings guide](bindings.md) those of the section `bindings`, and the [targets guide](targets.md) those of the sections `targets`, `records`, `resolution` and `repository`. The rest of this page states the keys of the section `indexes`.

## Metadata sources

The metadata of a file holds the fields tested by the filters `where` of the exclusions and of the conventions, such as `status` or `role`. A metadata source names the place of these fields in a file. The rules below read the fields of TOML files under the table `project`, of JSON records under their key `meta`, and of the notes of a legacy folder from no source at all:

```yaml
metadata:
  - when: {types: [toml]}
    from: {toml: [project]}
  - when: {types: [json]}
    from: {json: [meta]}
  - when: {paths: ["/legacy/"]}
    from: none
```

A rule holds a condition under `when`, on `paths` and `types`, and a source under `from`:

| Source | Fields read |
| --- | --- |
| `frontmatter` | the YAML block opening the file between two lines `---` |
| `{yaml: [paths]}` | the mappings of a YAML document at the listed key paths, merged in order, `.` naming the top level |
| `{json: [paths]}` | the same for a JSON document |
| `{toml: [paths]}` | the same for a TOML document, such as `[tool.notes]` at the path `tool.notes` |
| `none` | no field |

The rules cascade after built-in rules, and the last rule whose condition holds names the source. The built-in rules read the frontmatter of a Markdown note, and the top level of a YAML or JSON document overridden by its block `metadata`, as `{yaml: [., metadata]}` and `{json: [., metadata]}` write it. The source also marks the **metadata region** of a file, where a pointer takes the conventions of the metadata. That region is the block of a frontmatter, each YAML node at a declared path, or the whole of a JSON or TOML document whose top level is declared.

The source also gives the **default identifier** of a record whose schema declares no `x-identifier`: the key `id` at the first declared key path that holds it, as the [targets guide](targets.md) states. A TOML document is a record of the check of the targets only when its source is `toml`.

## Exclusions

An exclusion keeps files out of a capability: tool state, generated output, archived notes or decision records. An excluded file is neither indexed, nor checked, nor rewritten by a move. The file stays a valid target, so a link to an archived note still resolves. The exclusion below selects files by path and by metadata:

```yaml
exclude:
  paths:
    - build/
    - /drafts/
    - "*.tmp"
    - utils/macros/*
    - "!utils/macros/_index.md"
  where:
    - {status: archived}
    - {role: [audit, decision]}
  gitignore: false
  git_ignored: true
```

| Key | Value | Default |
| --- | --- | --- |
| `paths` | patterns in the syntax of `.gitignore`, a later pattern prevailing over an earlier one | none |
| `where` | a list of metadata filters; a file is excluded when one filter selects it | none |
| `gitignore` | whether the patterns of the root `.gitignore` apply before the declared ones | `false` |
| `git_ignored` | whether every file ignored and not tracked by Git is excluded | `false` |

In the syntax of `.gitignore`, `build/` excludes every folder named `build`, `/drafts/` excludes the folder `drafts` of the root, and `*.tmp` excludes every file of that suffix. A pattern opening on `!` admits a path again, such as the index of a folder whose other files are excluded. The files inside an excluded folder cannot be admitted again, so the example excludes `utils/macros/*`, the files of the folder, instead of the folder itself.

A filter has the form of the filter `where` of a group: each key admits one value or a list of values, and a file is selected when every key holds an admitted value. A file is tested by the fields read from its metadata source.

A hidden file or folder, whose name opens on a dot, is excluded before any declared pattern, and an exception such as `!.github/` admits it again. The folder `.git` is never read. The patterns of a section follow the shared patterns, so an exception of a section admits a file that the shared patterns exclude. The filters of both apply. The keys `directories`, `files` and `basenames` of earlier releases stop the command with the pattern replacing each of them.

### Files that Git ignores

The key `git_ignored` excludes every file ignored and not tracked by Git. Git reads the rules of every `.gitignore` and of `.git/info/exclude`. Anagraphe never passes the global excludes file of the machine to Git, so two clones of one commit exclude the same files. The two keys on `.gitignore` differ in two ways:

- `gitignore` reads the root `.gitignore` alone, and excludes a tracked file matched by its patterns;
- `git_ignored` asks Git, and Git never ignores a tracked file.

The key serves a working tree shared by several sessions. When a session holds an unfinished file, it lists the file in `.git/info/exclude`. Git keeps that list in the clone and never commits it. Listed there, the file stays out of the indexes, the record registry and every check, while links to it still resolve. Git adds an ignored file only under `git add -f`. That refusal reminds the session to complete the file first. Once Git tracks the file, the key stops excluding it, and its checks resume without an edit of the configuration:

```sh
echo "notes/draft.md" >> .git/info/exclude   # excluded while unfinished
git add -f notes/draft.md                    # tracked, so checked again
```

No commit records a rule of `.git/info/exclude`, so such a rule could hide a file from every check without notice. Therefore, each command reports every file or folder excluded by such a rule alone, as a note of the kind `locally-excluded` under the section `exclusions`. A note gates no commit:

```text
notes/draft.md:1: note: locally-excluded: a rule of .git/info/exclude leaves the file out of every check, until Git tracks it
```

A rule of a committed `.gitignore` raises no note, since its commit records it.

When the root lies in no Git work tree, a configuration declaring the key stops with a configuration error.

## Required inputs

The section `indexes` declares the file name of an index under its required key `entry_point`, such as `_index.md`. The optional key `index_types` names one directory of index-type JSON Schemas, or a list of directories, such as one folder per owner of delivered types. A schema found in two directories under one `$id` loads once when both copies are equal; otherwise, the command stops. A type composes a part of another directory by the absolute `$id` of that part.

A schema declares an index type when two conditions hold: its filename ends in `.schema.yaml`, and it holds the annotation `x-default-mode`. That annotation gives the default mode of the groups of the type, `registry` or `sequence`. Any other value stops the command, and so does the retired mode `construction`. The name of a type is the last segment of its `$id`, without `.schema.yaml`. The name `plain` belongs to the built-in type, whose mode is `registry` and which expects no control file. Because the name is reserved, a type schema named `plain` stops the command. The loaded types are the type schemas of `index_types` and the built-in type `plain`.

The annotation `x-expected-files` of a type lists its control files, each entry naming one file as `{name: TODO.md}`. The control block of an index, the region `<!-- index control -->`, lists the control files present in its folder. Its parameter `show` names the keys displayed beside each title, as in `<!-- index control show=description,status -->`. These keys must be bound to a displayed field (`description`, `status`, `blocked_by` or `details`). When an entry of `x-expected-files` declares `required` or `role`, the command stops. The files required in a folder, and their roles, belong to a layout tool.

The optional key `control_files` names the control files common to the indexes of every type, such as a task list. The control block lists them after the files of the type, and names a file of both lists once. Each name is the name of a file, without a folder:

```yaml
indexes:
  control_files: [tasks.yml, plan.md]
```

A type schema declares only the keys of its own type. The keys that Anagraphe reads in every index need no declaration: `index_type`, `groups`, `files`, `external` and `context_relations`. The parsers of Anagraphe check their values, as the [index specification](index-specification.md) states. Therefore, a tool can publish a complete type that a repository loads without composing it. The [ADR 0020](../adr/0020-common-index-keys.md) records the decision.

## Place the index types

The type of an index supplies the default mode of its groups and the names of its control files. These optional keys place the types:

- `index_type_locations` maps a glob of index paths to a type. A `*` matches within one folder name, and the first glob that matches an index fixes its type;
- `default_index_type` names the default type.

The type of an index is the first of these types that applies:

1. the type fixed by its location;
2. its declared type, if that type is loaded;
3. the default index type;
4. the built-in type `plain`.

An index whose declared type is overridden by this order is reported as `index-type`, as the [index specification](index-specification.md) states. The command stops when `default_index_type` or `index_type_locations` names no loaded type. The configuration below gives the type `artifact` to the index of each artifact folder, and the type `module` to every other index:

```yaml
indexes:
  index_types: config/index-types
  default_index_type: module
  index_type_locations:
    "artifacts/*/_index.md": artifact
```

When an index-type schema still holds the retired annotation `x-location`, the command stops. Its message names the entry of `index_type_locations` to write instead. The distribution `anagraphe-read` returns the type of an index through the method `Repository.index_type`.

## Members of an index

An index lists the files of its folder whose type the section `indexes` admits under `members`, a list of conditions on `paths`, `types`, `where` and `keys`; one holding condition suffices. The key `keys` lists the keys that a member declares at its top level: the keys of its frontmatter, or of the top-level mapping of its document. By default, `members` admits the Markdown notes and the YAML records:

```yaml
indexes:
  members:
    - {types: [md, yml, yaml]}
    - {types: [pdf], paths: ["/papers/"]}
    - {types: [json], where: [{role: dataset}]}
```

The fields of a member, such as its title, are read from its metadata source, under the keys bound by `indexes.field_keys`. A YAML record therefore joins its index whether its fields stand at its top level or in its block `metadata`. A member without a metadata source, such as a PDF, is titled by its file name and raises no issue about its fields. A YAML file that holds no record, such as the configuration of a tool, is kept out by an exclusion pattern, such as `environment.yml`, or by a condition on its declared keys. The rule below lists a YAML file only when it declares the block `metadata`, so a new configuration file stays out without an edit:

```yaml
indexes:
  members:
    - {types: [md]}
    - {types: [yml, yaml], keys: [metadata]}
```

## Bind the fields to keys

Anagraphe reads the fields below from each member, each under one key of its metadata:

| Field | Default key | Use |
| --- | --- | --- |
| `index` | `index` | the link of a member to its index, rewritten when the file moves |
| `title` | the first item of `aliases` | the text of the link of the entry, and the sort key `title` |
| `id` | `id` | the identifier of a file when the configuration declares no section `targets` |
| `role` | `role` | the class of a file, read by `unlisted_roles` |
| `status` | `status` | displayed in parentheses, and bounded by `archived_statuses` |
| `superseded_by` | `superseded_by` | the link of an archived member to its successor |
| `date` | `date` | the date sort; a date opening the file name replaces a missing date. The schema of the file states which day the date names |
| `description` | `description` | displayed after the title |
| `details` | `details` | each clause displayed on a line below the entry |
| `blocked_by` | `blocked_by` | the tasks blocking the status, displayed in parentheses |

The optional key `field_keys` maps a field to another key, written as a [field path](../specification/field-paths.md). The value `null` removes the field. The fields `index` and `title` are required: a binding may rebind them, not remove them. The binding below keeps the keys `purpose` and `contribution` for the description and the details. The same binding removes the blockers:

```yaml
indexes:
  field_keys:
    description: purpose
    details: contribution
    blocked_by: null
```

Each of these bindings stops the command:

- a value of `field_keys` that is not a mapping;
- a name that is no field of the index protocol;
- a value that is neither a field path nor `null`;
- a required field mapped to `null`;
- two fields on one key, the default keys included;
- a field bound to `group` or `cites`, the member keys that [ADR 0002](../adr/0002-collection-owned-order.md) retires;
- the field `superseded_by` kept while `status` is removed;
- a setting that reads a removed field: `archived_statuses` reads `status`, `unlisted_roles` reads `role`, and `task_states` reads `blocked_by`.

When the section names a metadata schema, Anagraphe compares each key bound to a field, the default keys included, with the top-level properties of that schema. A field path takes part by its first segment. Each key absent from these properties yields the warning `undeclared-field-key`. The warning disappears when the schema declares the key, or when the configuration removes the field.

The names of a group are keys of the members, as the [index specification](index-specification.md) states. The distribution `anagraphe-read` returns the key of a field through the method `Repository.field_key`.

## Generated areas and unlisted roles

The optional key `generated_areas` lists the top-level folders whose every index must hold the region of its groups, so an index written by hand there is reported as `ungenerated-index`. The optional key `unlisted_roles` lists the roles of the notes that an index reaches through its control block alone, never through an entry, such as a work-state file:

```yaml
indexes:
  generated_areas: [docs, conferences]
  unlisted_roles: [worklog]
```

## Categorical values

A categorical key sorts the members of a group in the order of its declared values. The values of a key are the enumeration of that key in the metadata schema that the optional key `metadata_schema` names: a JSON Schema of the metadata of the files, written in YAML or JSON, and relative to the root. The values of a key `K` are the `enum` of `properties.K`, or of `properties.K.items` for a key holding a list, in their listed order:

```yaml
# specs/schemas/metadata.schema.yml
properties:
  kind:
    enum: [keynote, talk]
  outputs:
    type: array
    items: {enum: [claim, method, question]}
  bearing:
    $ref: 'definitions.schema.yml#/$defs/bearing'
```

The schema is read through `allOf`, `anyOf`, `oneOf` and `$ref`. A `$ref` by a path names a file of the repository, relative to the file holding it. An absolute `$ref` resolves through the `resources` of the schema registry of the records, under `targets.records.registry`, else `bindings.records.registry`. A reference naming no readable node stops the command. The first enumeration met in the order of the walk gives the values of a key, and a key without an enumeration has no closed value set.

The check command reports a value outside this set in two cases. Either a filter or an `order` names the value, or a member holds it under a categorical sort key of its group. The [index specification](index-specification.md) states how a group sorts by such a key.

## Context relations

In an index, the key `context_relations` states the distinctions between two members, each as a mapping `{source, relation, target, for}`. The admitted relations are the enumeration of the field `relation` of its items in the metadata schema. Without that enumeration, every relation is admitted:

```yaml
properties:
  context_relations:
    type: array
    items:
      properties:
        relation: {enum: [contrasts, visualizes]}
```

## Close the metadata of an index

By default, an index may hold any key that the schema of its type admits. The Boolean setting `closed_metadata` of the section `indexes` restricts an index to the common keys, and to the keys declared by the schema of its type or by the metadata schema. `anagraphe indexes check` reports each other key as `undeclared-index-key`, at that key. Like every blocking issue, an undeclared key also stops `anagraphe indexes write`. `closed_metadata` defaults to `false`, and requires `metadata_schema`:

```yaml
indexes:
  metadata_schema: specs/schemas/metadata.schema.yml
  closed_metadata: true
```

The schema of the type and the metadata schema declare keys by one rule. A keyword declares keys, or applies further subschemas, as follows:

- `properties` declares the keys that it names;
- `patternProperties` declares the keys that one of its patterns matches;
- `additionalProperties` and `unevaluatedProperties` declare every key, unless they are `false`;
- `allOf` applies each of its subschemas, and `$ref` applies the subschema that it names;
- `dependentSchemas` applies the subschema of each key that the index holds;
- `anyOf` applies each subschema that the index matches, and `oneOf` applies its subschema when the index matches exactly one;
- `if` and `then` apply when the index matches `if`, and `else` applies otherwise.

Only `anyOf`, `oneOf` and `if` depend on the values of the index, since they select a subschema by matching it. A value that breaks a subschema of `allOf`, of `$ref` or of `properties` leaves its key declared. `closed_metadata` reports no error of these values, which the validator of the repository checks.

Every other key of the index counts, including the keys bound to the fields, such as `role` or `status`. An index of the built-in type `plain` declares no key through its type, so the metadata schema declares each key that such an index holds beside the common keys.

A metadata schema shared by every file can declare the keys of each role under a branch selected by the role. The branch tests the key bound to the field `role`, as the section "Bind the fields to keys" states, and the index holds that key:

```yaml
# specs/schemas/metadata.schema.yml
properties:
  role: {}
  aliases: {}
  tags: {}
anyOf:
  - required: [role]
    properties:
      role: {const: index}
      topic: {}
  - required: [role]
    properties:
      role: {const: talk}
      day: {}
```

Under this schema, an index of the type `series` whose `role` is `index` may hold the keys of the schema of `series`. The same index may also hold four keys of the metadata schema: `role`, `aliases`, `tags` and `topic`. `anagraphe indexes check` reports the key `day` on that index.

A branch of `anyOf` declares its keys only when the index matches the whole branch, its values included. To keep its keys declared, the branch of an index should constrain only the key that selects the branch. The keys under `then` count when the index matches `if`, even when their values break `then`. However, the walk that reads the categorical values gives a node under `then` no key path, so an `enum` under `then` gives no categorical values.

An index whose `index_type` names an unknown type, or a type other than the type that its location fixes, receives the issue `index-type` alone. The type that replaces the declared type may lack the keys that the index meant to hold.


## Order the keys of the metadata

By default, the keys of a frontmatter stand in any order. The Boolean setting `ordered_metadata` of the section `indexes` fixes their order by the metadata schema: the keys that the `properties` of the root of the schema name stand in the order of those properties. `ordered_metadata` defaults to `false`, and requires a `metadata_schema` whose root lists keys under `properties`:

```yaml
indexes:
  metadata_schema: specs/schemas/metadata.schema.yml
  ordered_metadata: true
```

With the schema below, a frontmatter that writes `tags` before `role` is reported as `unordered-keys`:

```yaml
# specs/schemas/metadata.schema.yml
properties:
  role: {type: string}
  status: {type: string}
  tags: {type: array}
```

A key that the root does not name stands anywhere. This freedom covers a key declared under a branch selected by the role, and a key reached through a `$ref` or an `allOf`.

`anagraphe indexes check` reads every file whose metadata source is a frontmatter, whether or not an index lists the file. The command leaves out the files excluded from the indexes, and the structured documents, whose top level also holds the keys of their content. A target of the command limits the check to the files below it. `anagraphe indexes write` does not check the order, since it changes no frontmatter.

## Archived statuses

Only an archived note may declare `superseded_by`, the link to the note replacing it. The statuses marking a note as archived are listed under the key `archived_statuses` of the section `indexes`:

```yaml
indexes:
  archived_statuses: [archived]
```

A note declaring `superseded_by` must hold one of these statuses, as the [index specification](index-specification.md) states. Without the key, the check command reports every note declaring `superseded_by`. When the metadata schema enumerates the values of the key bound to the field `status`, each archived status must be one of these values. An archived status outside them stops the command.

## Migrate from a vocabulary

Until the format `anagraphe:configuration@3`, the section `indexes` named a vocabulary, a YAML file or folder, under `vocabulary`. Each entry that Anagraphe read moves as follows:

| Entry of the vocabulary | Place in `anagraphe:configuration@4` |
| --- | --- |
| `schema.entry_point` | `indexes.entry_point` |
| `schema.generated_index_areas` | `indexes.generated_areas` |
| `key_values.K`, a list or a mapping of glosses | the `enum` of `properties.K`, or of `properties.K.items` for a list, in the metadata schema |
| `context_relations` | the `enum` of `properties.context_relations.items.properties.relation` |
| `archived_statuses` | `indexes.archived_statuses` |
| `roles.R.listed: false` | `R` listed under `indexes.unlisted_roles` |
| `schema.frames` | none: Hermeneia checks the form of a prose field |
| the rest of `roles` | none: Anagraphe no longer reads it |

The other entries of a vocabulary, such as the statuses, the tags or the key order, belong to the tools of the repository that read them, and Anagraphe never read them.

## Task states and build manifests

The optional task-state file maps repository task identifiers to completion booleans. This mapping lets an entry report an unknown or already completed blocker without making Anagraphe own the task syntax:

```yaml
indexes:
  task_states: build/task-states.yml
```

The optional sequence mapping declares the build manifest of each folder whose order comes from an external build system. Each path is relative to its folder, and the [index specification](index-specification.md) states how a sequence group follows the manifest:

```yaml
indexes:
  sequences:
    manuscript/sections:
      - introduction.md
      - results.md
      - discussion.md
```

The Boolean setting `inspect_git` of the section `indexes` defaults to `true`. When enabled, an index absent from `HEAD` must already contain a generated region.

## Migration classes

A migration class lets a repository keep the retired key `cites` in some of its files until a declared migration. Each instance inside the class is reported as a warning naming the migration awaited, and each instance outside it remains a violation:

```yaml
indexes:
  migrations:
    - key: cites
      paths: ["models/*"]
      awaits: the conversion of the research notes into Gnomon records
```

Each pattern of `paths` follows the `fnmatch` syntax. In that syntax, the wildcard `*` also matches the separator `/`.
