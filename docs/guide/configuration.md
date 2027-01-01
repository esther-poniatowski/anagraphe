# Configuration

Anagraphe is bound to one repository by the configuration file `anagraphe.yml`. Without the option `--config`, `anagraphe.yml` is read by a command at the one place of the repository root that holds it: the root itself, its subfolder `.config/`, or its subfolder `config/`. When the file is held by two places, the command stops with an error naming both. A file named by `--config` is read from the current folder, and its absence is an error. The root and the places are resolved by Hodegos, as stated in its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md), and the search of the root by a command is described in the [CLI reference](cli-reference.md). No other folder is searched: a file kept in another folder, such as `config/tools/`, must be named by `--config`.

The configuration of a state of another repository, read by the record resolver, lies at the same places of that state. When the states of a root keep the file at another place, that place can be named once for all of them by the key `resolution.config`, read in each selected state that holds no file at the accepted places. The place of one declared state can be named by the key `config` of its entry of `resolution.repositories`, and is then read alone. Both keys are described in the [targets guide](targets.md). The format of the file must be named under `_schema`, as its first key, and a command stops with status 2 when the key is absent or holds another value than `anagraphe:configuration@4`. The file also declares one section per capability: `indexes` to generate the indexes, `references` to check the references between files, `bindings` to resolve the bindings of texts, and `targets` to check the logical targets between records and the versions declared by the other read sides. The record registry is named by the section `records`, which enables its commands. A capability is disabled when its section is left out. The identifier derived by Anagraphe for the repository can be overridden in the optional section `repository`, which also lists its former identifiers and enables no command. Each declared path is relative to the repository root selected by the root option. Absolute paths and paths that resolve outside that root are invalid.

## Layout of the file

In a configuration enabling the indexes and the references, these parts are declared: the sources of metadata, the shared exclusions, the section `indexes` with its index types and its metadata schema, and the section `references` with its defaults:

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

The contract `anagraphe:configuration@4` is published as a JSON Schema, [`configuration.v4.schema.yml`](../../packages/read-python/src/anagraphe_read/data/schemas/configuration.v4.schema.yml). A repository that selects this contract in its configuration of Kleisis can validate its own `anagraphe.yml` as any other record. The keys and the form of each value are stated in the schema. The conditions that depend on the repository, such as the existence of a file, are verified by the commands.

On a configuration in a former format, the command stops. Each change to write is named in the message of the command. The keys added by the format `anagraphe:configuration@4` are stated in the sections "Place the index types", "Bind the fields to keys" and "Close the metadata of an index" below. The changes from `anagraphe:configuration@2` are listed in the section "Migrate from a vocabulary".

The metadata sources and the shared `exclude` apply to every section, and each section may exclude further files under its own `exclude`, as stated in the next sections. The keys of the section `references` are stated in the [reference specification](references.md), those of the section `bindings` in the [bindings guide](bindings.md), and those of the sections `targets`, `records`, `resolution` and `repository` in the [targets guide](targets.md). The keys of the section `indexes` are stated in the rest of this page.

## Metadata sources

The metadata of a file holds the fields tested by the filters `where` of the exclusions and of the conventions, such as `status` or `role`. The place of these fields in a file is named by a metadata source. Under the rules below, the fields of TOML files are read under the table `project`, those of JSON records under their key `meta`, and those of the notes of a legacy folder from no source at all:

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

The rules cascade after built-in rules, and the source is named by the last rule whose condition holds. Under the built-in rules, the fields are read from the frontmatter of a Markdown note, and from the top level of a YAML or JSON document overridden by its block `metadata`, as written by `{yaml: [., metadata]}` and `{json: [., metadata]}`. The source also marks the **metadata region** of a file, where a pointer takes the conventions of the metadata. That region is the block of a frontmatter, each YAML node at a declared path, or the whole of a JSON or TOML document whose top level is declared.

The source also gives the **default identifier** of a record whose schema declares no `x-identifier`: the key `id` at the first declared key path that holds it, as stated in the [targets guide](targets.md). A TOML document is a record of the check of the targets only when its source is `toml`.

## Exclusions

Files such as tool state, generated output, archived notes or decision records can be kept out of a capability by an exclusion. An excluded file is neither indexed, nor checked, nor rewritten by a move. The file stays a valid target, so a link to an archived note still resolves. Files are selected by path and by metadata in the exclusion below:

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

In the syntax of `.gitignore`, `build/` excludes every folder named `build`, `/drafts/` excludes the folder `drafts` of the root, and `*.tmp` excludes every file of that suffix. A path can be admitted again by a pattern opening on `!`, such as the index of a folder whose other files are excluded. The files inside an excluded folder cannot be admitted again, so the example excludes `utils/macros/*`, the files of the folder, instead of the folder itself.

A filter has the form of the filter `where` of a group: each key admits one value or a list of values, and a file is selected when every key holds an admitted value. A file is tested by the fields read from its metadata source.

A hidden file or folder, whose name opens on a dot, is excluded before any declared pattern, and an exception such as `!.github/` admits it again. The folder `.git` is never read. The patterns of a section follow the shared patterns, so a file excluded by the shared patterns can be admitted again by an exception of a section. The filters of both apply. When the configuration holds one of the keys `directories`, `files` and `basenames` of earlier releases, the command stops, and its message names the pattern replacing that key.

### Files ignored by Git

Every file ignored and not tracked by Git is excluded by the key `git_ignored`. The rules of every `.gitignore` and of `.git/info/exclude` are read by Git. The global excludes file of the machine is never passed to Git by Anagraphe, so the exclusions do not depend on the global configuration of the machine. The two keys on `.gitignore` differ in two ways:

- `gitignore` reads the root `.gitignore` alone, and excludes a tracked file matched by its patterns;
- `git_ignored` asks Git, and Git never ignores a tracked file.

The key serves a working tree shared by several sessions. When a session holds an unfinished file, that session should list the file in `.git/info/exclude`. That list is kept by Git in the clone and never committed. Listed there, the file stays out of the indexes, the record registry and every check, while links to it still resolve. An ignored file is added by Git only under `git add -f`. By that refusal, the session is reminded to complete the file first. Once the file is tracked by Git, it is no longer excluded by the key, and its checks resume without an edit of the configuration:

```sh
echo "notes/draft.md" >> .git/info/exclude   # excluded while unfinished
git add -f notes/draft.md                    # tracked, so checked again
```

A rule of `.git/info/exclude` is recorded by no commit, so a file could be hidden by such a rule from every check without notice. Therefore, every file or folder excluded by such a rule alone is reported by each command, as a note of the kind `locally-excluded` under the section `exclusions`. No commit is gated by a note:

```text
notes/draft.md:1: note: locally-excluded: a rule of .git/info/exclude leaves the file out of every check, until Git tracks it
```

A rule of a committed `.gitignore` raises no note, since it is recorded by its commit.

When the root lies in no Git work tree, a command whose configuration declares the key stops with a configuration error.

## Required inputs

The file name of an index, such as `_index.md`, must be declared in the section `indexes` under its required key `entry_point`. The index-type JSON Schemas are located by the optional key `index_types`, which names one directory or a list of directories, such as one folder per owner of delivered types. A schema found in two directories under one `$id` loads once when both copies are equal; otherwise, the command stops. A part of another directory can be composed by a type through the absolute `$id` of that part.

An index type is declared by a schema when two conditions hold: the filename of the schema ends in `.schema.yaml`, and the schema holds the annotation `x-default-mode`. That annotation gives the default mode of the groups of the type, `registry` or `sequence`. On any other value, the retired mode `construction` included, the command stops. The name of a type is the last segment of its `$id`, without `.schema.yaml`. The name `plain` belongs to the built-in type, whose mode is `registry` and which expects no control file. Because the name is reserved, the command stops on a type schema named `plain`. The loaded types are the type schemas of `index_types` and the built-in type `plain`.

The control files of a type are listed by its annotation `x-expected-files`, each entry naming one file as `{name: TODO.md}`. The control files present in the folder of an index are listed by its control block, the region `<!-- index control -->`. The keys displayed beside each title are named by the parameter `show` of that block, as in `<!-- index control show=description,status -->`. These keys must be bound to a displayed field (`description`, `status`, `blocked_by` or `details`). When an entry of `x-expected-files` declares `required` or `role`, the command stops. The files required in a folder, and their roles, belong to a layout tool.

The control files common to the indexes of every type, such as a task list, are named by the optional key `control_files`. These files are listed by the control block after the files of the type, and a file of both lists is named once. Each name must be the name of a file, without a folder:

```yaml
indexes:
  control_files: [tasks.yml, plan.md]
```

A type schema need only declare the keys of its own type. The keys read by Anagraphe in every index need no declaration: `index_type`, `groups`, `files`, `external` and `context_relations`. Their values are checked by the parsers of Anagraphe, as stated in the [index specification](index-specification.md). Therefore, a complete type can be published by a tool, and loaded by a repository without composing it. The decision is recorded in [ADR 0020](../adr/0020-common-index-keys.md).

## Place the index types

The default mode of the groups of an index and the names of its control files are supplied by the type of the index. The types are placed by these optional keys:

- `index_type_locations` maps a glob of index paths to a type. A `*` matches within one folder name, and the type of an index is fixed by the first glob matching it;
- `default_index_type` names the default type.

The type of an index is the first of these types that applies:

1. the type fixed by its location;
2. its declared type, if that type is loaded;
3. the default index type;
4. the built-in type `plain`.

An index whose declared type is overridden by this order is reported as `index-type`, as stated in the [index specification](index-specification.md). The command stops when `default_index_type` or `index_type_locations` names no loaded type. In the configuration below, the index of each artifact folder has the type `artifact`, and every other index has the type `module`:

```yaml
indexes:
  index_types: config/index-types
  default_index_type: module
  index_type_locations:
    "artifacts/*/_index.md": artifact
```

When an index-type schema still holds the retired annotation `x-location`, the command stops. The entry of `index_type_locations` to write instead is named in the message of the command. In Python, the type of an index is returned by the method `RepositoryReader.index_type` of the distribution `anagraphe-read`.

## Members of an index

An index lists the files of its folder whose type is admitted in the section `indexes` under `members`, a list of conditions on `paths`, `types`, `where` and `keys`; one holding condition suffices. Under `keys`, a condition lists the keys that a file must declare at its top level to meet that condition: in its frontmatter, or in the top-level mapping of its document. By default, the Markdown notes and the YAML records are admitted by `members`:

```yaml
indexes:
  members:
    - {types: [md, yml, yaml]}
    - {types: [pdf], paths: ["/papers/"]}
    - {types: [json], where: [{role: dataset}]}
```

The fields of a member, such as its title, are read from its metadata source, under the keys bound by `indexes.field_keys`. A YAML record therefore joins its index whether its fields stand at its top level or in its block `metadata`. A member without a metadata source, such as a PDF, is titled by its file name and raises no issue about its fields. A YAML file that holds no record, such as the configuration of a tool, can be kept out by an exclusion pattern, such as `environment.yml`, or by a condition on its declared keys. Under the rule below, a YAML file is listed only when it declares the block `metadata`, so a new configuration file stays out without an edit:

```yaml
indexes:
  members:
    - {types: [md]}
    - {types: [yml, yaml], keys: [metadata]}
```

## Bind the fields to keys

The fields below are read by Anagraphe from each member, each under one key of its metadata:

| Field | Default key | Use |
| --- | --- | --- |
| `index` | `index` | the link of a member to its index, rewritten when the file moves |
| `title` | the first item of `aliases` | the text of the link of the entry, and the sort key `title` |
| `id` | `id` | the identifier of a file when the configuration declares no section `targets` |
| `role` | `role` | the class of a file, read by `unlisted_roles` |
| `status` | `status` | displayed in parentheses, and bounded by `archived_statuses` |
| `superseded_by` | `superseded_by` | the link of an archived member to its successor |
| `date` | `date` | the date sort; a date opening the file name replaces a missing date. The meaning of the date is stated in the schema of the file |
| `description` | `description` | displayed after the title |
| `details` | `details` | each clause displayed on a line below the entry |
| `blocked_by` | `blocked_by` | the tasks blocking the status, displayed in parentheses |

A field can be mapped to another key, written as a [field path](../specification/field-paths.md), under the optional key `field_keys`. The field is removed by the value `null`. The fields `index` and `title` are required: they may be rebound, and must not be removed. In the binding below, the description and the details are read under the keys `purpose` and `contribution`, and the blockers are removed:

```yaml
indexes:
  field_keys:
    description: purpose
    details: contribution
    blocked_by: null
```

The command stops on each of these bindings:

- a value of `field_keys` that is not a mapping;
- a name that is no field of the index protocol;
- a value that is neither a field path nor `null`;
- a required field mapped to `null`;
- two fields on one key, the default keys included;
- a field bound to `group` or `cites`, the member keys retired by [ADR 0002](../adr/0002-collection-owned-order.md);
- the field `superseded_by` kept while `status` is removed;
- a setting that reads a removed field: `archived_statuses` reads `status`, `unlisted_roles` reads `role`, and `task_states` reads `blocked_by`.

When the section names a metadata schema, each key bound to a field, the default keys included, is compared by Anagraphe with the top-level properties of that schema. A field path takes part by its first segment. Each key absent from these properties yields the warning `undeclared-field-key`. The warning disappears when the key is declared by the schema, or when the field is removed in the configuration.

The names of a group are keys of the members, as stated in the [index specification](index-specification.md). In Python, the key of a field is returned by the method `RepositoryReader.field_key` of the distribution `anagraphe-read`.

## Generated areas and unlisted roles

The top-level folders whose every index must hold the region of its groups are listed under the optional key `generated_areas`, so an index written by hand there is reported as `ungenerated-index`. Some notes, such as a work-state file, are reached by an index through its control block alone, never through an entry. The roles of these notes are listed under the optional key `unlisted_roles`:

```yaml
indexes:
  generated_areas: [docs, conferences]
  unlisted_roles: [worklog]
```

## Categorical values

A categorical key sorts the members of a group in the order of its declared values. The values of a key are the enumeration of that key in the metadata schema named by the optional key `metadata_schema`: a JSON Schema of the metadata of the files, written in YAML or JSON, and relative to the root. The values of a key `K` are the `enum` of `properties.K`, or of `properties.K.items` for a key holding a list, in their listed order:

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

The schema is read through `allOf`, `anyOf`, `oneOf` and `$ref`. A `$ref` by a path names a file of the repository, relative to the file holding it. An absolute `$ref` resolves through the `resources` of the schema registry of the records, under `targets.records.registry`, else `bindings.records.registry`. On a reference naming no readable node, the command stops. The values of a key are given by the first enumeration met in the order of the walk, and a key without an enumeration has no closed value set.

A value outside this set is reported by the check command in two cases. Either the value is named by a filter or an `order`, or it is held by a member under a categorical sort key of its group. The sort of a group by such a key is described in the [index specification](index-specification.md).

## Context relations

In an index, the distinctions between two members are stated under the key `context_relations`, each as a mapping `{source, relation, target, for}`. The admitted relations are the enumeration of the field `relation` of its items in the metadata schema. Without that enumeration, every relation is admitted:

```yaml
properties:
  context_relations:
    type: array
    items:
      properties:
        relation: {enum: [contrasts, visualizes]}
```

## Close the metadata of an index

By default, an index may hold any key admitted by the schema of its type. To restrict an index to the common keys, and to the keys declared by the schema of its type or by the metadata schema, enable the Boolean setting `closed_metadata` of the section `indexes`. Each other key is then reported by the command `anagraphe indexes check` as `undeclared-index-key`, at that key. Like every blocking issue, an undeclared key also stops the command `anagraphe indexes write`. The setting `closed_metadata` defaults to `false`, and requires the key `metadata_schema`:

```yaml
indexes:
  metadata_schema: specs/schemas/metadata.schema.yml
  closed_metadata: true
```

The keys declared by the schema of the type and by the metadata schema are determined by the same rule. A keyword declares keys, or applies further subschemas, as follows:

- `properties` declares the keys named by it;
- `patternProperties` declares the keys matched by one of its patterns;
- `additionalProperties` and `unevaluatedProperties` declare every key, unless they are `false`;
- `allOf` applies each of its subschemas, and `$ref` applies the subschema named by it;
- `dependentSchemas` applies the subschema of each key held by the index;
- `anyOf` applies each subschema matched by the index, and `oneOf` applies its subschema when the index matches exactly one;
- `if` and `then` apply when the index matches `if`, and `else` applies otherwise.

Only `anyOf`, `oneOf` and `if` depend on the values of the index, since they select a subschema by matching it. A key remains declared when its value breaks a subschema of `allOf`, of `$ref` or of `properties`. No error of these values is reported under `closed_metadata`, since they are checked by the validator of the repository.

Every other key of the index counts, including the keys bound to the fields, such as `role` or `status`. An index of the built-in type `plain` declares no key through its type, so each key held by such an index beside the common keys must be declared by the metadata schema.

In a metadata schema shared by every file, the keys of each role can be declared under a branch selected by the role. The branch must test the key bound to the field `role`, as stated in the section "Bind the fields to keys", and the index must hold that key:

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

Under this schema, an index of the type `series` whose `role` is `index` may hold the keys of the schema of `series`. The same index may also hold four keys of the metadata schema: `role`, `aliases`, `tags` and `topic`. The key `day` on that index is reported by the command `anagraphe indexes check`.

A branch of `anyOf` declares its keys only when the whole branch is matched by the index, its values included. To keep its keys declared, the branch of an index should constrain only the key that selects the branch. The keys under `then` count when the index matches `if`, even when their values break `then`. However, a node under `then` receives no key path from the walk that reads the categorical values, so no categorical values are given by an `enum` under `then`.

An index whose `index_type` names an unknown type, or a type other than the type fixed by its location, receives the issue `index-type` alone. The keys intended for the index may be absent from the type that replaces the declared type.


## Order the keys of the metadata

By default, the keys of a frontmatter may stand in any order. Their order can be fixed by the metadata schema through the Boolean setting `ordered_metadata` of the section `indexes`: the keys named by the `properties` of the root of the schema must then stand in the order of those properties. The setting `ordered_metadata` defaults to `false`, and requires a `metadata_schema` whose root lists keys under `properties`:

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

A key not named by the root may stand anywhere. This freedom covers a key declared under a branch selected by the role, and a key reached through a `$ref` or an `allOf`.

Every file whose metadata source is a frontmatter is read by the command `anagraphe indexes check`, whether or not the file is listed by an index. The files excluded from the indexes are left out, and so are the structured documents, whose top level also holds the keys of their content. The check can be limited by a target of the command to the files below that target. The order is not checked by the command `anagraphe indexes write`, since that command changes no frontmatter.

## Archived statuses

Only an archived note may declare `superseded_by`, the link to the note replacing it. The statuses marking a note as archived are listed under the key `archived_statuses` of the section `indexes`:

```yaml
indexes:
  archived_statuses: [archived]
```

A note declaring `superseded_by` must hold one of these statuses, as stated in the [index specification](index-specification.md). Without the key `archived_statuses`, every note declaring `superseded_by` is reported by the check command. When the values of the key bound to the field `status` are enumerated in the metadata schema, each archived status must be one of these values. On an archived status outside them, the command stops.

## Migrate from a vocabulary

Until the format `anagraphe:configuration@3`, a vocabulary, a YAML file or folder, was named in the section `indexes` under `vocabulary`. The entries formerly read by Anagraphe are listed below, and each entry with a place in the new format must be moved there:

| Entry of the vocabulary | Place in `anagraphe:configuration@4` |
| --- | --- |
| `schema.entry_point` | `indexes.entry_point` |
| `schema.generated_index_areas` | `indexes.generated_areas` |
| `key_values.K`, a list or a mapping of glosses | the `enum` of `properties.K`, or of `properties.K.items` for a list, in the metadata schema |
| `context_relations` | the `enum` of `properties.context_relations.items.properties.relation` |
| `archived_statuses` | `indexes.archived_statuses` |
| `roles.R.listed: false` | `R` listed under `indexes.unlisted_roles` |
| `schema.frames` | none: the form of a prose field is checked by Hermeneia |
| the rest of `roles` | none: no longer read by Anagraphe |

The other entries of a vocabulary, such as the statuses, the tags or the key order, belong to the tools of the repository that read them, and were never read by Anagraphe.

## Task states and build manifests

The task identifiers of the repository are mapped to completion booleans in the optional task-state file. Through this mapping, an unknown or already completed blocker can be reported for an entry, while the task syntax remains outside Anagraphe:

```yaml
indexes:
  task_states: build/task-states.yml
```

The build manifest of each folder whose order comes from an external build system is declared in the optional sequence mapping. Each path is relative to its folder, and the order taken by a sequence group from the manifest is described in the [index specification](index-specification.md):

```yaml
indexes:
  sequences:
    manuscript/sections:
      - introduction.md
      - results.md
      - discussion.md
```

The Boolean setting `inspect_git` of the section `indexes` defaults to `true`. When this setting is enabled, an index absent from `HEAD` must already contain a generated region.

## Migration classes

To keep the retired key `cites` in some of its files until a declared migration, a repository can declare a migration class. Each instance inside the class is reported as a warning naming the migration awaited, and each instance outside it remains a violation:

```yaml
indexes:
  migrations:
    - key: cites
      paths: ["models/*"]
      awaits: the conversion of the research notes into Gnomon records
```

Each pattern of `paths` follows the `fnmatch` syntax. In that syntax, the wildcard `*` also matches the separator `/`.
