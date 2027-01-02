# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- Forms that use `addressing.v1` display lowercase labels and link each field description to its specification.

### Changed (unanalyzed targets)

- **Breaking.** In `anagraphe-read` 0.21.0, `open_repository()` returns a `RepositoryReader`. Import `RepositoryReader` in place of `Repository`.

- **Breaking.** When a section cannot parse a file, the findings log reports the file under a rule `target/<reason>`, and the run is complete, as the findings profile of Elenchos requires. Five rules change their identifier:
  - the rule `indexes/unreadable-metadata` becomes `target/unreadable-metadata`;
  - the rule `references/unreadable-file` becomes `target/unreadable-file`;
  - the rule `bindings/unreadable-binding-source` becomes `target/unreadable-source`;
  - the rules `targets/unreadable-record` and `migration/unreadable-record` become `target/unreadable-record`.

  When a gate suppresses a result of one of these rules, the gate must declare the rename. An unreadable schema and an invalid record registry still make the run incomplete. The [decision on the findings output](docs/adr/0004-findings-output.md) states the new rules.

### Added

- The check of the targets reports the finding `invalid-key` at a mapping of a record holding a key that is not a string, such as a plain `true` or `1`. No field path names such a key, so every walk of the fields would skip its value.
- The read package `@anagraphe/read` reports the finding `invalid-key` as the Python check reports it: `RecordReading.invalidKeys` lists each key of a mapping of a record that is not a string, with the pointer of the mapping, the written key as discriminator and the detail, and the constant `INVALID_KEY` names the kind. The functions `readsAlike` and `scalar` of `@anagraphe/read` decide the rule of writing of the YAML scalars specification as `reads_alike` and `scalar` of `anagraphe-read` decide it, the option `flow` of `scalar` included, and the tests of the package run the cases of `specs/conformance/yaml-scalars.yml`.
- `RepositoryReader.mentions(path)` of `anagraphe-read` returns the `Mention` of each path written in a file, as `anagraphe move` reads it. A mention is a candidate of any syntax, with or without a file at its path, or a bare path outside the spans of the syntaxes. A mention naming no file carries every path that a move tries for it, such as the path from the folder of the file and the path from the root. The read distribution `anagraphe-read` takes the version 0.20.0. The [ADR 0023](docs/adr/0023-mentions-of-a-path.md) records the decision.

### Changed

- **Breaking.** Anagraphe reads every YAML file of a repository, a record and the frontmatter of a text alike, by the core schema of YAML 1.2, as the [YAML scalars specification](docs/specification/yaml-scalars.md) states. The value of a scalar changes in five cases:
  - the words `yes`, `no`, `on` and `off`, in each of their cases, read as strings in place of booleans;
  - a day or a moment reads as a string in place of a date, so a record naming an impossible day, such as `2026-02-30`, is read;
  - the scalar `017` reads as the integer 17 in place of 15, and the scalar `0o17` as the integer 15 in place of a string;
  - the scalar `1e5` reads as a float in place of a string, and the scalars `10:00`, `1_000` and `0b101` read as strings in place of integers;
  - a scalar under the non-specific tag `!`, such as `! 12`, reads as a string in place of a plain scalar.

  A file holding an explicit tag outside the seven tags of the core schema, such as `!!set`, `!!merge` or `!!timestamp`, is unreadable, as a file with a YAML error is. So is a file holding an anchor or an alias whose name holds a character other than a letter, a digit, `-` or `_`, such as `&a:`. The read distribution `anagraphe-read` takes the version 0.22.1, whose interface adds the functions `load_yaml`, `reads_alike` and `scalar`.
- **Breaking.** `readYaml` of `@anagraphe/read` reads every YAML text by the core schema of YAML 1.2, as the Python read side reads it, in place of the resolvers of PyYAML. The values change as on the Python side, and a plain `<<` reads as a string key in place of a merge key. The reading fails on an explicit tag outside the core schema, `!!timestamp` included, and on the name of an anchor or an alias that PyYAML reads apart, as the Python read side fails. The option `timestamps` of `YamlOptions` is removed, since a day and a moment always read as strings. Each entry of `YamlReading.nonStringKeys` is a `NonStringKey`, which holds the written key and its type beside the pointer of its mapping. `formatTarget` writes each identifier through `scalar`, so a target `{id: no}` is written `{id: 'no'}`.
- Every writer of Anagraphe writes a string plain only when the core schema of YAML 1.2 reads it as each source of YAML 1.1 reads it, the type repository and PyYAML, and when its characters meet the conditions of the specification on a plain string. Hence a target `{id: no}` is written `{id: 'no'}`. The commands `anagraphe move`, `anagraphe repository rename` and `anagraphe records write` quote a value such as `y`, `0o17`, `1e5`, `-.5` or `1.5_0`, keep plain a value such as `.` or `1.2.3`, which both sources read as a string, and write a string holding a byte order mark in double quotes.
- The writer of the package `elenchos-profile` builds the findings log of `check`, `indexes check` and `refs check`, and Anagraphe requires that package in place of the extra `test`. The log takes the canonical form of the findings profile. Hence a run without results omits `columnKind`.
- `anagraphe move` reads the pattern of a bare path and the readings of a target from `anagraphe-read`. The mentions read the same definitions, and the move rewrites the same paths.
- A bare token without a slash counts as a path only when the text after its last dot holds a letter, for `anagraphe move` as for the mentions. Therefore, a number such as `1.5` names no file, although an SVG drawing may hold millions of them.
- The syntax `markdown` parses a text only when the text holds `](`, and the syntax `wikilink` parses a text only when the text holds `[[`. Merismos finds a link of each syntax only at its marker.

## [0.23.1] - 2026-12-24

### Fixed

- `anagraphe --version` and `anagraphe -v` print the version and exit with status 0. The flag used to stop with `Missing command`, since Click required a command before the callback of the group read the flag.
- `anagraphe refs check` reports references in YAML files with a list at the root. The reader `anagraphe-read` 0.19.1 skips a metadata path when a list or scalar blocks the next key. The lookup used to raise an exception.

## [0.23.0] - 2026-12-24

### Added

- The key `build_products` of the section `references` lists the folders that a build writes, as patterns in the syntax of `.gitignore`. A path naming no file below such a folder is not `broken` while the folder is absent, so a fresh clone that lacks the generated files passes the check. `Resolution.sought` of `anagraphe-read` lists the paths sought for a target. The read distribution `anagraphe-read` takes the version 0.19.0, whose schema of `anagraphe:configuration@4` declares the new key. The [ADR 0022](docs/adr/0022-build-products.md) records the decision.
- The keyword `x-path` of a record schema marks a field whose string values are paths to files of the repository, and names the path style of the field. The built-in syntax `record-path` reads these values in the records whose contract the schema registry holds, and `anagraphe refs check` reports an invalid mark as `invalid-path-declaration`. `anagraphe move` rewrites a marked value in the style of its mark, a base folder of the mark included. A rule of `conventions` governs the syntax only when its `syntaxes` name `record-path`. The [ADR 0021](docs/adr/0021-path-fields-of-records.md) records the decision.

### Changed

- The packaged schema of the retired contract `anagraphe:repository@1` is renamed `repository.v1.schema.yml`, after the major version of its contract, as the other packaged schemas are named. It takes the `$id` `https://github.com/esther-poniatowski/anagraphe/schemas/repository.v1.schema.yml`, and the schema registry `specs/schema-registry.yml` lists it among the resources.
- The detail of a `broken` pointer names each starting point from which `anagraphe refs check` sought its path, a base folder and the end of a path included. A path opening on a slash is sought from the repository root alone.

### Fixed

- `anagraphe move` leaves unedited a value of a JSON or TOML document that the text spells with an escape, such as `"notes\/a.md"`. The move used to overwrite the first characters of the document.

## [0.22.0] - 2026-12-21

### Added

- The key `control_files` of the section `indexes` names the control files common to the indexes of every type. The control block lists them after the files of the type. The [ADR 0020](docs/adr/0020-common-index-keys.md) records the decision.
- The read distribution `anagraphe-read` takes the version 0.18.0, whose schema of `anagraphe:configuration@4` declares the new key.

### Changed

- Under `closed_metadata`, an index may hold the keys `index_type`, `groups`, `files`, `external` and `context_relations` without any declaration. An index-type schema therefore declares only the keys of its own type.
- **Breaking.** `anagraphe indexes check` reports a malformed common key as `malformed-groups` in an index without generated region too. The command also reports a text written as a list or a mapping, such as the heading of a group.

### Fixed

- A group whose `show` or `sort` is a number, or another value that is neither a name nor a list of names, is reported as `malformed-groups`. Such a value used to stop the command.

## [0.21.0] - 2026-12-20

### Added

- The key `records.required` of the section `targets` selects the records that must name a contract. `anagraphe targets check` reports a selected record that names none as `unbound-record`, an error. The [ADR 0019](docs/adr/0019-records-without-contract.md) records the decision.
- The contract `anagraphe:configuration@4` is published as a JSON Schema, so that a repository validates its `anagraphe.yml` as any other record.
- The read distribution `anagraphe-read` takes the version 0.17.0.

## [0.20.0] - 2026-12-19

### Added

- The key `show` of a group admits a field path, such as `authors[*].name`, and displays the values that it names in each member. A name that opens a bracket without being a field path is reported as `malformed-groups`.
- The Boolean setting `indexes.ordered_metadata` compares the keys of each frontmatter with the order of the `properties` at the root of the metadata schema. `anagraphe indexes check` and `anagraphe check` report a frontmatter that breaks this order as `unordered-keys`, whether or not an index lists its file. The [ADR 0017](docs/adr/0017-ordered-metadata.md) records the decision.
- An entry of `x-units` admits the wildcard `[*]`, so that `messages[*].moves` names the units of the arrays nested in the items of `messages`. The field `path` of a `UnitList` is now a field-path pattern in both read sides.
- The schema keyword `x-own-field: true` declares a field whose values are field paths of the same record. `anagraphe targets check` reports a value that names no field as `unknown-field-reference`, and another value of the keyword as `invalid-own-field-declaration`.
- The [ADR 0018](docs/adr/0018-references-within-one-record.md) records the decision on the references within one record.
- The read distribution `anagraphe-read` takes the version 0.16.0.

### Changed

- **Breaking.** `anagraphe targets check` reports a unit identifier that two units of one record hold as `duplicate-unit`, an error, whether or not a target names it. The check read such a repetition only through a target before, as `ambiguous-unit`.

## [0.19.0] - 2026-12-19

### Added

- `Repository.metadata_schema` of `anagraphe-read` returns the file that `indexes.metadata_schema` names, so that a validator reads the metadata schema of a repository without parsing its configuration. `open_repository` now rejects a path that leaves the repository; the command line already rejected it. The read distribution `anagraphe-read` takes the version 0.15.0.

## [0.18.0] - 2026-12-18

### Added

- The read distribution `anagraphe-read` has a conda recipe of its own, which the publication builds before the recipe of the command line.

### Changed

- **Breaking.** Both distributions require Hodegos, Kleisis and Merismos by version ranges instead of Git commits. pip finds these tools on no index, so a consumer that installs through pip names each of them at a commit of its own, as the [installation guide](docs/guide/installation.md#pin-the-distributions-in-a-consumer) shows. The read distribution `anagraphe-read` takes the version 0.14.0.
- The command line no longer requires Hodegos and Merismos directly, since its code imports neither. The read distribution, which imports both, still installs them.

### Fixed

- The key `nest` of a group reads a parent written as a logical target, such as `{id: pastry-cooks}`. The generator took the target for an unknown name, so the member stood at the first level.
- The conda recipes require the sibling tools by version ranges. The recipe of the command line used to pass the Git URLs of Hodegos and Kleisis to conda, which rejects them, so the channel received no release after 0.10.0.

## [0.17.0] - 2026-12-17

### Added

- The path style `document` resolves a LaTeX path from the folder in which LaTeX compiles the file: the folder of each main document that reaches the file, and for a graphic also each folder of `\graphicspath` ([ADR 0016](docs/adr/0016-latex-compile-folder.md)). The built-in conventions admit `document` and `relative` for LaTeX. The Python read package `anagraphe-read` 0.13.0 carries the style.
- The warning `unevaluated-search-path` replaces `broken` for a LaTeX graphic found in no searched folder when a macro or an input leaving the repository hides a folder of the search.

### Fixed

- The check no longer reports as `broken` an input of an included LaTeX file written from the folder of its main document. The check used to resolve the path only from the folder of the included file and from the root.
- A move now rewrites such an input from the folder of its main document. The move used to leave the input unchanged, because the input named no file under the styles of the move.

## [0.16.3] - 2026-12-17

### Fixed

- A generated region writes a displayed value that is one link to a file, such as `superseded_by`, with its path relative to the index. It copied the frontmatter value, whose path starts at the repository root, so the link of the region left its folder.

## [0.16.2] - 2026-12-15

### Fixed

- A move keeps the entry of an explicit list, `members` or `sequence`, whose file did not belong to the index before the move, such as a nested index renamed to the entry point. It dropped every listed file whose new path lay outside the folder of the index. A list now drops a member only when the move takes it out of the index: a member is a file of the folder of the index or the index of a direct subfolder ([ADR 0003](docs/adr/0003-pointers-across-moves.md)).
- A generated region spells `!` in a link destination as written, as the rewriting of the pointers does. It wrote `%21`, so a region whose links a move rewrote differed from its rendering.

## [0.16.1] - 2026-12-15

### Fixed

- `anagraphe move` leaves the files of the key `exclude` unchanged when the configuration declares no section `references`, as the [configuration guide](docs/guide/configuration.md) states. It rewrote them before, so a move changed the file names held by a record of an earlier move or by code; it now reports each old path that such a file keeps.

## [0.16.0] - 2026-12-15

### Added

- An entry of `resolution.repositories` may omit `commit`, and then names its repository by its `remote` alone, without selecting a state of it ([ADR 0009](docs/adr/0009-record-resolver.md#repositories-named-by-their-address)). A target that names that repository itself, such as a connected project, resolves without reading the repository and without a finding, so the gate of a root needs no access to a private repository that it only names. A target naming a record of that repository receives `unknown-repository`, since no state holds the record. The key `config` of such an entry stops the command with status `2`, `anagraphe states fetch` skips the entry, and a submodule of the same repository stops the command. The format `anagraphe:configuration@4` admits the entry in place; an earlier release stops on it. The Python read package `anagraphe-read` takes the version 0.12.0.

## [0.15.0] - 2026-12-14

### Changed

- The record registry defaults to the hidden file `.record-registry.yml`, in place of `record-registry.yml`, in the command line, in `anagraphe-read` and in the constant `REGISTRY_FILE` of `@anagraphe/read`. The key `records.path` still names any other file ([ADR 0007](docs/adr/0007-record-registry.md)). To migrate, a repository renames its file, or declares `records: {path: record-registry.yml}`. A configuration that names no path while only the former file exists stops the command, which protects the retired identifiers from a new generation. The resolver still reads the former file in a selected commit. A host of `@anagraphe/read` must read the hidden file and report its changes to the index, and takes the former name from the new constant `FORMER_REGISTRY_FILE`.
- The Python read package `anagraphe-read` takes the version 0.11.0.

## [0.14.0] - 2026-12-10

### Added

- The Boolean setting `indexes.closed_metadata` restricts each index to the keys that the schema of its type or the metadata schema declares, and `anagraphe indexes check` reports each other key as `undeclared-index-key`, a blocking kind that also stops `anagraphe indexes write`. The setting requires `indexes.metadata_schema`, and reads the keys of both schemas by one walk ([ADR 0015](docs/adr/0015-closed-index-metadata.md)).

## [0.13.1] - 2026-12-10

### Changed

- The command line and the Python read package `anagraphe-read` 0.10.2 require Kleisis 0.2.0, so that a consumer selecting resources by their `$id` installs one Kleisis with Anagraphe.

## [0.13.0] - 2026-12-10

### Added

- `anagraphe indexes check` validates the metadata of each index against the schema of its type, and reports each error as `index-schema` at its key.

### Changed

- The type and the metadata of an index are checked whether or not the index holds a generated region, so `index-type` is also reported on an index without a region.

## [0.12.1] - 2026-12-10

### Changed

- Anagraphe and `anagraphe-read` pin Kleisis at its release 0.1.0, so that a consumer running that release resolves one Kleisis; `anagraphe-read` takes the version 0.10.1.

## [0.12.0] - 2026-12-09

### Added

- The key `indexes.field_keys` binds each field of the index protocol to a key of the members, or removes it with `null`, as ADR 0013 decides. Each field takes its own name as default key, and the title takes the first item of `aliases`. Each key named by a group is a key of the members, except the sort names `title` and `file`. The keys bound to `description`, `status`, `blocked_by` and `details` take the display of their field, and the key bound to `date` sorts by date. An entry of `files` takes its description under the key bound to `description`.
- The keys `indexes.default_index_type` and `indexes.index_type_locations` place the index types, as the configuration guide states. An index placed by no key takes the built-in type `plain`, a registry without control files.
- The distribution `anagraphe-read` publishes `Repository.index_type(path)` and `Repository.field_key(name)`, and resolves the type of an index for the command line, as ADR 0014 decides.
- The warning `undeclared-field-key` reports each key bound to a field and absent from the configured metadata schema.
- The key `indexes.index_types` names one folder of index types, or a list of folders. A type composes a part of another folder by the absolute `$id` of that part, and one `$id` found in two folders loads once when both copies are equal.

### Changed

- The configuration format becomes `anagraphe:configuration@4`. A configuration in the format `@3` stops the command, and its message names each change to write, among them:
  - `x-location` moves to `indexes.index_type_locations`;
  - `default_index_type: module` keeps the former default type;
  - `field_keys: {description: purpose, details: contribution}` keeps the former keys.
- The fields `purpose` and `contribution` become `description` and `details`, and the kind `missing-purpose` becomes `missing-description`. The archived statuses must lie among the enumerated values of the key bound to `status`.
- The configuration rejects a setting that reads a removed field: `archived_statuses` and `superseded_by` read `status`, `unlisted_roles` reads `role`, and `task_states` reads `blocked_by`.
- The key `indexes.index_types` becomes optional, and a repository no longer needs the type `module`.
- Among the keywords declared to Kleisis, `x-expected-files` names the control files alone.
- The parameter `show` of the control block names the keys bound to `description`, `status`, `blocked_by` and `details`, so under the default keys a control block writes `show=description` in place of `show=purpose`.
- The TypeScript tests of `@anagraphe/read` read each schema registry through `@kleisis/registry`, the TypeScript reader that Kleisis owns, and keep no reading of the format of their own. The tarball of a release of Kleisis pins the reader as a development dependency, by its URL and its integrity hash. In the tests, a registry that Kleisis rejects now maps no contract, and a registry that declares `keywords` reads. The package itself reads no schema registry, so its runtime dependencies are unchanged.
- The shared conformance cases name no tool and no repository that reads them. Their sample data takes the repository identifiers `lab` and `other-lab` and the contract namespaces `lab` and `team`, in `specs/conformance/targets.yml`, `specs/conformance/identity.yml` and `specs/conformance/record-registry.yml`, and a note of `specs/conformance/field-paths.yml` names no tool. The record identifiers, persons, units, topics and audiences that the cases had copied from consumers become neutral values, such as `doe_jane`, `sample-note` and `rate_max`. The test schemas of `specs/conformance/targets.yml` and `specs/conformance/resolution.yml` declare neutral fields, `test:recipe@1` and `test:course@1`, in place of the fields of consumer schemas, and the field paths of `specs/conformance/field-paths.yml` read `subject.parts` and `progress["task.main_goal"]`. Each case keeps its identifier and its verdict. A consumer that runs the cases at an earlier tag keeps the former sample data.
- Two messages of the configuration name no tool: a role is exemplified as `lab.shade`, and the retired configuration `anagraphe:configuration@2` states that `schema.frames` and `roles` are no longer read.
- The samples take no value from a dependent or a consumer, a value held inside a compound included. The field path `relations[2].target` becomes `items[2].name` in `specs/conformance/field-paths.yml`, under the case identifier `key-position-key` in place of `profile-example`, and the parts of its expansion case are named `first part` and `second part`. The roles of the text bindings take the neutral names `lab.shade` and `lab.tiers`, with the keys `shade` and `tiers` and the values `t1`, `t2` and `t3`, in `specs/conformance/bindings.yml`, in the tests and in the docstrings, and the message on a role named without its tool cites `lab.shade`. The records of the samples hold their identifier at `about.id` in place of `identity.id`, in the shared cases and the tests, and the message on an identifier path that is not a dotted path of property names cites `about.id`, in Python and in TypeScript. The contract names `lab:contact` and `lab:audience` become `lab:example` and `lab:sample`, with their versions, the folder `contacts/` becomes `persons/`, and the records of `packages/read/tests/live-index.test.ts` bind `t:entry@1` and `t:folder@1`. The role and status values of the samples of metadata and of exclusions become `memo`, `sketch` and `new`. The kinds, groups, keys, relations and dates of the samples of indexes become neutral values, such as `major`, `minor`, `minors`, `labels`, `pairs-with` and `2001-02-03`. The samples of the files that the other files must not cite declare the statuses `open` and `queued`. The target field `profile` of the citing samples becomes `planner`. Each case keeps its verdict; the offset of the case `below-an-absent-key` follows its shorter pointer. A consumer that runs the cases at an earlier tag keeps the former sample data.

### Removed

- The command stops on an index-type schema holding `x-location`, and on an entry of `x-expected-files` holding `required` or `role`. The files required in a folder, and their roles, belong to a layout tool, so the kinds `missing-control-file` and `control-file-role` are removed.
- The keyword `x-location` leaves the keywords declared to Kleisis.
- The uncalled check `check_blocked_by` and its pattern `TASK_ID` are deleted.

## [0.11.0] - 2026-12-07

### Added

- The kind `raw-anchor` of the section `references`: `anagraphe refs check` reports a block anchor token `^name` written in the prose of a Markdown file, where a link to its block is due. A token closing its line after a space declares an anchor, and raises nothing. The check reads the prose through the regions of Merismos, so a token inside a link, a code span, a code block, mathematics or the frontmatter raises nothing. A caret after a word or a closing bracket, such as `x^2`, and a footnote `[^1]` open no token. The issue blocks, and `references.ignore` silences the kind. Its locus is empty, and its token is its discriminator. The references guide states the rule.
- The command `anagraphe repository rename OLD NEW [--repository PATH] [--dry-run] [--yes]
  [--format text|json]`, which renames a repository identifier, as ADR 0012 decides. In the renamed repository, the identifier `OLD` joins the list `repository.retired`, and an override `repository.id` equal to `OLD` becomes `NEW`. The key `repository` of its record registry becomes `NEW` when it names `OLD`. In the root and in each submodule checked out under it, the keys of `resolution.repositories` and the logical targets naming `OLD` name `NEW`. Each value is edited in place, and every changed file is written at once, or none is. The rename is refused, with status `1`, in four cases:
  - the identifier `NEW` is a former identifier of the renamed repository;
  - the renamed repository is identified as neither `OLD` nor `NEW`, or another repository of the scope is identified as `OLD` or `NEW`;
  - a configuration of the scope already declares `NEW` under `resolution.repositories`;
  - the identity, the registry or the context cannot be rewritten in place.

  Under the option `--format json`, the command prints the plan as one JSON object. The command commits nothing, and the researcher commits the files that the plan lists, one commit per repository. The command renames no folder, remote or submodule, and runs independently of the rename of Architekta, as ADR 0012, accepted on 2026-11-20, states.
- The keyword `x-units`, declared under `keywords` in `config/kleisis.yml` and exported by the registry of Anagraphe, which now owns it. On the field of a record, it lists the field paths, from the root of the record, of the arrays whose units the value of the field names; the value is the identifier of a unit of one of them, or an array of such identifiers. The check of the targets reports `unknown-unit-reference` for a value naming no unit of the admitted arrays, and `invalid-units-declaration` for a declaration that is no non-empty list of field paths, each naming an array whose items declare `x-identifier`. The logical targets specification states the keyword. The distribution `anagraphe-read` raises its version to `0.7.0`.
- `@anagraphe/read` reads the keyword `x-units` as `anagraphe-read` reads it. `readDeclarations` lists each valid declaration under `references`, and reports an invalid declaration as `invalid-units-declaration`. `readRecord` lists under `unknownUnitReferences` each string naming no unit of the admitted arrays, the finding `unknown-unit-reference`. The package exports `INVALID_UNITS_DECLARATION`, `UNKNOWN_UNIT_REFERENCE` and the types `UnitList` and `UnitReference`. The cases of `x-units` in `specs/conformance/targets.yml` hold both read sides to one reading.
- An entry of `x-units` names either an array whose items declare `x-identifier`, or an object whose definition, reached by the field path through properties, declares `x-identifier`. The object is then a single unit of the record, whose identifier must match the pattern `unit-id`, as the identifier of an item must; a target from another record names it as any other unit. An entry whose last segment is a position names no single object. One declaration may mix both forms, such as `x-units: [sought, subordinate]`. `invalid-units-declaration` reports an entry that names neither form. Both read sides read the new form: `UnitList` gains the field `single` in `anagraphe-read` and in `@anagraphe/read`. The logical targets specification, the targets guide, the description of the keyword in `config/kleisis.yml` and the cases of `specs/conformance/targets.yml` state the reading. The distribution `anagraphe-read` raises its version to `0.9.0`.
- The key `config` of an entry of `resolution.repositories` names the configuration of Anagraphe inside the selected state of that repository, by its path relative to the root of the repository, such as `settings/anagraphe.yml`. The record resolver then reads the identity and the record registry of the state from that file, through the port of Hodegos over the state. Without the key, the accepted places of the state are searched, as before. A key naming no file of the state yields `invalid-target-repository`, whose detail names the repository, the commit and the path; a key that is no path inside the repository stops the command with status `2`. The format `anagraphe:configuration@3` gains the key in place, since no release has published it. The distribution `anagraphe-read` raises its version to `0.6.0`.
- The key `resolution.config` names the default place of `anagraphe.yml` in every selected state, submodules included, relative to the root of that state. The resolver reads it in a state only when no accepted place of the state holds the file, and the key `config` of an entry replaces it for that entry. A default place holding no file in a state leaves the state without configuration, as before: its identity derives from its remote, and a state without identity yields `invalid-target-repository`, or leaves a submodule unnamed. A key that is no path inside a state stops the command with status `2`. The format `anagraphe:configuration@3` gains the key in place. The distribution `anagraphe-read` raises its version to `0.8.0`.
- `anagraphe-read` publishes the field paths in its interface: their parsing, their printing, their conversions to and from a JSON Pointer and the expansion of a pattern, so that every tool converts a field path through Anagraphe.
- The command `anagraphe records migrate --plan PATH [--dry-run | --check]`, which rewrites the contract named by the binding key of the records under a migration plan in the new contract `anagraphe:migration-plan@1`, keeping every other byte of each file. A plan is rejected when a contract lies outside the grammar of Kleisis, a `from` equals its `to` or is listed twice, a `to` is also a `from`, or a `to` is absent from the schema registry of the records. The findings `pending-migration`, `unmigratable-record` and `unreadable-record` form the section `migration` of the findings log. The schema `migration-plan.v1.schema.yml` is packaged and exported by the registry of Anagraphe.
- A TOML document is a record of the check of the targets and of the record registry when the section `metadata` declares a `toml` source for it, and the registry admits the format `toml`.
- The finding `invalid-identifier` also reports a declared item identifier outside the pattern `unit-id`, which is no longer kept as a unit, and a later key path of the metadata source holding another identifier than the first.
- `@anagraphe/read` takes the metadata source of each file from the host, through the options `metadata` and `toml` of `RepositoryIndex`, and exports `builtInSource`, `defaultIdentifier` and the type `MetadataSource`.
- The distribution `anagraphe-read`, in `packages/read-python`, with its own version `0.8.0`. The distribution holds the Python read side of Anagraphe and depends on no part of the command line. Its module `anagraphe_read` is its whole interface:
  - `open_repository` locates and loads the configuration of a repository, derives its identity and builds its resolution context; a root without `anagraphe.yml` opens with an empty configuration;
  - `Repository` exposes `root`, `identity`, `configuration`, `roles`, `binding`, `schema_registry`, `records`, `references`, `metadata`, `exempt`, `resolve`, `read` and `bindings`;
  - `RecordFile`, returned by `records`, holds the path of a record, the contract that it names, its data and its declared identifier, and gives the line and the column of each node of its data;
  - `references(path)` returns the `Pointer` of each target written in a file, found by the syntaxes of the section `references` and resolved as `anagraphe refs check` resolves it. A pointer holds the file that it names, and the path that it names under the conventions of the repository, which a broken link keeps; `metadata(path)` reads the metadata of a file from its declared source, and `exempt(path)` tells whether the shared exclusions leave it out. The syntaxes, the conventions and the resolution of the references move into the distribution, which therefore requires Merismos;
  - the value types of the targets, the resolutions, the bindings and the state providers, with `git_provider` and `ConfigurationError`;
  - the kinds of the findings carried by the results;
  - `ADDRESSING_ID`, `addressing_schema` and `IMPLEMENTED_SPECIFICATION`.

  Each release attaches the wheel and the sdist of the distribution. A consumer pins it by `anagraphe-read @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>#subdirectory=packages/read-python`.

### Changed

- **Breaking**: `x-identifier` on a definition reached as the value of a property is read, where it was ignored. It declares a single unit, so the check validates the declaration as `invalid-identifier-declaration`, reports an identifier outside `unit-id` as `invalid-identifier`, and counts the unit in the namespace of the record, where a repeated identifier is ambiguous.
- **Breaking:** Hodegos locates the root of a command and the file `anagraphe.yml`, as its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states, in the command line, in `open_repository`, and in each state of another repository that the record resolver reads. The file lies at the root, in its subfolder `.config/`, or in its subfolder `config/`, and two places holding a file is an error. `config/tools/anagraphe.yml` is no longer read, also at a state: name it with `--config`, or move it to `config/`. Hodegos reads the variable `ANAGRAPHE_ROOT`, which the help of `--root` no longer shows as an environment variable of the option. A root holding no configuration stops a command with `no configuration:
  write anagraphe.yml at the root, in .config/ or in config/, or name it with --config`. `discover_configuration` of `anagraphe_read._core.configuration` replaces `find_root`, `locate_config`, `holds_config` and `CONFIG_LOCATIONS`. The distribution `anagraphe-read` requires Hodegos.
- **Breaking:** Hodegos is pinned at `a151a28`, which reads `config/` and no longer reads a declaration `hodegos.yml`. A folder that an unreleased `hodegos.yml` declared, such as `config/tools/`, is no longer searched, in a working tree and in a state: its file is named by `--config`, or moves to `config/`. The configuration of a state is read through the port `FileSystem` of Hodegos over the state provider, instead of a copy of the state in a temporary folder, so the read side imports no private name of Hodegos. A link or a folder at `config/anagraphe.yml` of a state makes its configuration unreadable, as at the other places. The distribution `anagraphe-read` raises its version to `0.5.0`, and both distributions pin Kleisis at `b098f5e`; the tests pin Elenchos at `33160b2`. The configuration of Kleisis of this repository moves from `config/tools/kleisis.yml` to `config/kleisis.yml`.
- The configuration format is `anagraphe:configuration@3`, and the section `indexes` no longer reads a vocabulary. The closed value sets of `key_values` become the enumerations of the metadata schema named by `indexes.metadata_schema`: the `enum` of `properties.K`, or of `properties.K.items`, in its order, which also orders a group sorted by the key. Its `$ref` resolve within the repository, and an absolute one through the `resources` of the schema registry of the records. The relations of `context_relations` become the enumeration of `properties.context_relations.items.properties.relation`; without it, every relation is admitted. The settings become keys of the section: `entry_point`, required, `generated_areas`, `archived_statuses`, checked against the enumeration of `status`, and `unlisted_roles`, for the roles that declared `listed: false`. A configuration in `anagraphe:configuration@2` stops with a message naming each change to write.
- The default identifier of a record whose schema declares no `x-identifier` is the key `id` read through the metadata source that `anagraphe.yml` declares for its file, as ADR 0006 states since its amendment of 2026-11-19. The first key path holding `id` gives the identifier. Under the built-in sources, a key `id` at the top level of a YAML document is now its identifier, read before its block `metadata`, and the same holds for a JSON document, which gains a built-in source.
- A nested group of an index designates a parent by the identifier that the check of the targets resolves, through `x-identifier` when the section `targets` is declared, instead of the key `id` of the merged metadata.
- The record resolver reads the default identifier of a record through the metadata source that the configuration of its state declares.
- `IMPLEMENTED_SPECIFICATION`, in Python and in TypeScript, no longer names `repository`, since no read side reads the contract `anagraphe:repository@1`. A read side of 0.10.0 therefore differs from this release on that key.
- The block anchor of `anagraphe.core.anchors` derives its name from the pattern `unit-id` of the resource, read by the new module `anagraphe.core.published`, which `anagraphe.targets.resource` now imports.

- The schema registry is read through `kleisis.registry`, the public reader of Kleisis, now a dependency. A registry of the legacy form `schema_version: 1` holding `resources` is rejected, as Kleisis rejects it, and a missing `resources` reads as an empty map.
- The identifier of a repository is derived, as ADR 0006 states since 2026-11-19. It is the override `repository.id` of `anagraphe.yml`, else the name of the remote `origin`, else the name of the folder of the root, each name kept only under the pattern `repository-id`. The former identifiers come from `repository.retired` of `anagraphe.yml`. The configuration keeps the format `anagraphe:configuration@2`, since the section `repository` is optional, and an invalid section stops a command with status 2. The function `anagraphe.targets.repository_identity` returns the identity, and `derive_identity` holds the derivation without Git.
- The check of the targets reports `identity-disagreement`, a warning, when the remote and the folder name two different identifiers without an override, and `retired-repository-manifest`, a warning, for a `repository.yml` left at the root. That finding names the section `repository` to write when the derived identifier or the configured former identifiers differ from those of the manifest.
- The record registry compares its key `repository` with the derived identifier, so a change of the identity makes it stale, and `anagraphe records write` refuses a repository without identity as `unidentified-repository`.
- The record resolver names a selected state by the override of its configuration, else by the name of its remote, and reads its former identifiers from that configuration.
- `@anagraphe/read` exports `deriveIdentity` and `readDeclaredIdentity`, and `RepositoryIndex` takes the identifier of the repository from the host, through its option `repository` and its method `setRepository`.
- The read side moves from `anagraphe` to the private subpackages of `anagraphe_read`, and the distribution `anagraphe` requires `anagraphe-read==0.8.0`. A consumer imports the names of `anagraphe_read` instead of the moved modules:
  - the modules `configuration`, `conditions`, `filters`, `exclusions`, `git_state`, `issues`, `json_text`, `metadata`, `published`, `schemas`, `anchors` and `files` of `anagraphe.core` move to `anagraphe_read._core`;
  - the modules of `anagraphe.targets` except `service` and `migration` move to `anagraphe_read._targets`, and `anagraphe.targets.registry.configuration` and `.contract` move to `anagraphe_read._targets.registry`;
  - `anagraphe.resolution` becomes `anagraphe_read._resolution`;
  - the modules of `anagraphe.bindings` except `service` move to `anagraphe_read._bindings`;
  - the packaged schemas move to `anagraphe_read/data/schemas`.
- Three modules are split, since each both read and wrote files: `write_atomically` moves to `anagraphe.core.writes`, `fetch_states` with `FetchStatus`, `Fetched` and `STATE_REFERENCES` to `anagraphe.states`, and `RecordRegistry.render()` becomes the function `anagraphe.targets.registry.rendering.render`.
- The packages `anagraphe.targets`, `anagraphe.targets.registry` and `anagraphe.bindings` export only their checks and writers: `TargetChecker`, `RegistryService` with `RetireRefused` and `WriteResult`, and `BindingChecker`.
- `TargetChecker` and `RegistryService` take the composition of the read side, `anagraphe_read._repository.Composition`. The function `load_config` takes an optional state provider and returns a `RepositoryConfig`, whose attribute `reading` holds the `Composition`.
- The distribution `anagraphe` no longer declares `pathspec`; the read distribution requires it.
- The tests of the findings logs check each log of Anagraphe with the profile interface `elenchos.profile`: `violations` judges its conformance, and `identities` states the identity of each result. The validator of `tests/test_sarif.py`, written from the text of the profile, is deleted with its planted breaches, since Elenchos tests its own rules. The extra `test` and `environment.yml` pin Elenchos by commit, without its extra `validate`.

### Fixed

- A string of a field declaring `x-units` that names a declared item identifier outside the pattern `unit-id` is reported as `unknown-unit-reference`, since such an identifier is no unit. Both read sides admitted it. The distribution `anagraphe-read` raises its version to `0.8.1`.
- A target that the process may not examine, such as a path below a folder of another user named by a target opening on `/`, names no file. `anagraphe refs check` stopped there with a `PermissionError`.

### Removed

- The key `indexes.vocabulary`, with `load_vocabulary`, `validate_vocabulary` and `RETIRED_VOCABULARY`, `Settings.from_vocabulary`, `FieldRules.from_vocabulary`, `declared_values`, and the frames of the prose fields: `Frame`, `frame_of`, `FieldRules.check_purpose` and `FieldRules.check_contribution`. Hermeneia checks the form of a prose field, and the section `roles` of a vocabulary is no longer read.

- The manifest reader `anagraphe.targets.manifest`, with `Manifest`, `ManifestReading`, `read_manifest` and `check_manifest`, and the kinds `invalid-repository-manifest` and `legacy-repository-manifest`. The schema of `anagraphe:repository@1` stays packaged and registered until the files bound to it migrate.
- `manifest.ts` of `@anagraphe/read`, with `readManifest`, `MANIFEST_FILE`, the kinds of the manifest, the types `Manifest`, `ManifestProblem` and `ManifestReading`, and the getter `RepositoryIndex.manifest`.

## [0.10.0] - 2026-11-17

### Added

- The Git provider of ADR 0010, `anagraphe.resolution.git.GitProvider`. It reads each selected state from the objects of its commit, in the clone of its entry, then in the cache of the machine, and hashes every object that it reads against its identifier.
- The command `anagraphe states fetch`, which fetches into the cache each selected state that no Git store of the machine holds, and the environment variable `ANAGRAPHE_CACHE`, which names the cache.
- The remote of each submodule in the resolution context, read from `.gitmodules`.

### Changed

- The check of the targets reads the states of other repositories through the Git provider. A target into a submodule whose clone holds its commit is verified without the network.
- A remote address beginning with `-` is rejected, since Git would read it as an option.

## [0.9.0] - 2026-11-17

### Added

- The record resolver of ADR 0009, in the module `anagraphe.resolution`. Its operation `resolve` locates the record of a target into another repository at a selected state, and its operation `read` returns the verified bytes of that record with their provenance. A provider of the states implements the protocol `StateProvider`; the class `MemoryProvider` serves the states of tests.
- The section `resolution` of `anagraphe.yml`, which declares each cited repository with a full commit and a remote address, and names the machine file of the local clones under `local`. The environment variable `ANAGRAPHE_REPOSITORIES` names a machine file outside the repository.
- The kinds `renamed-repository`, `unknown-repository`, `invalid-target-repository`, `linked-target-path`, `escaping-target-path`, `stale-target-registry`, `invalid-target-state` and `unreadable-target-state` of the section `targets`.
- The conformance cases of the resolver, `specs/conformance/resolution.yml`.

### Changed

- The check of the targets resolves each target into another repository through the context of the root, instead of noting it as `unverified-target`. This release installs no provider of the states, so each target into a repository of the context receives the warning `unreadable-target-state`. A target into a repository that the context does not select receives the error `unknown-repository`.
- The note `unverified-target` keeps two legitimate gaps: a state holding no record registry, and a record whose contract has no schema in the checked repository.
- A target naming a former identifier of the checked repository receives the warning `renamed-repository`, and is checked in that repository.

## [0.8.1] - 2026-11-16

### Fixed

- The note `locally-excluded` leaves out a path that a hidden name or a declared pattern already excludes, since a rule of `.git/info/exclude` does not alone keep that path out of the checks.

## [0.8.0] - 2026-11-16

### Changed

- The key `git_ignored` reads the rules of the `.gitignore` files and of `.git/info/exclude` only, never the global excludes file of the machine. Therefore, two clones of one commit exclude the same files.

### Added

- The note `locally-excluded` of the section `exclusions`. Each command reports every file or folder excluded by a rule of `.git/info/exclude` alone, since no commit records that rule.

## [0.7.0] - 2026-11-16

### Added

- The key `git_ignored` of an `exclude` mapping, `false` by default. When it is `true`, every file ignored and not tracked by Git is excluded. Git reads the rules of every `.gitignore`, of `.git/info/exclude` and of the global excludes file. A session sharing a working tree lists an unfinished file in `.git/info/exclude`, and the file stays out of every check until Git tracks it.

## [0.6.0] - 2026-11-15

### Added

- The field paths of ADR 0008, `docs/adr/0008-field-paths.md`, with their specification, `docs/specification/field-paths.md`. The definitions `field-path` and `field-path-pattern` of the resource `addressing.v1` state the grammar of a field path, such as `subject.foils[1].symbol`, and of a pattern holding the wildcards `[*]` and `*`. The conformance cases `specs/conformance/field-paths.yml` fix the parsing, the canonical printing, the conversions to and from a JSON Pointer, and the expansion of a pattern.
- The module `anagraphe.targets.field_paths`, exported from `anagraphe.targets`, and the module `field-path` of `@anagraphe/read`. Both parse and print field paths and patterns, convert them to and from JSON Pointers within a document, and expand a pattern, with the checks derived from the patterns of the resource.
- The key `read_sides` of the section `targets`. The key names each file holding the versions implemented by another read side of the repository, with the JSON Pointer of that declaration. `anagraphe targets check` compares each declaration with `IMPLEMENTED_SPECIFICATION`, and reports `read-side-mismatch` and `unreadable-read-side`.
- The TypeScript package `@anagraphe/read`, in the directory `packages/read`. The package reads the addressing as the Python read side reads it (targets, identifier declarations, units, manifest and record registry), and passes the conformance cases of `specs/conformance/targets.yml` and `specs/conformance/record-registry.yml`. A host supplies adapters for three ports: the binding of a record, the loading of a schema, and the files. The live index of the package resolves a target of the open repository against its records, then against the retired identifiers of the registry. Each release attaches the package as a tarball.
- The constant `anagraphe.targets.IMPLEMENTED_SPECIFICATION`. The constant names the versions of the addressing, of the manifest and of the record registry implemented by the Python read side, and the TypeScript package exports the same mapping.
- The definitions `contract-entry` and `property-path` of the resource `addressing.v1`, which state the grammar of an entry of `x-target-contract` and of the path of `x-identifier`. Both read sides read these patterns from the resource.
- The specification of the record registry, `docs/specification/record-registry.md`: how a read side reads the registry and looks up an identifier in it.
- The record registry of ADR 0007. Each repository commits a registry in the contract `anagraphe:record-registry@1`, whose schema `https://github.com/esther-poniatowski/anagraphe/schemas/record-registry.v1.schema.yml` the package ships and the registry `specs/schema-registry.yml` exports. The registry maps each record identifier to the path and the format of its record, and keeps the retired identifiers with their date and their successor. The conformance cases `specs/conformance/record-registry.yml` fix its reading and the findings of its check.
- The section `records` of `anagraphe.yml`, whose key `path` names the registry, `record-registry.yml` at the root by default. The section requires the section `targets`.
- The command `anagraphe records write`, which generates the registry from the walk of the check of the targets and carries over its retired identifiers. The write changes no file when the records, the registry or `repository.yml` hold a defect, such as a missing, invalid, duplicate or retired identifier, an identifier of the registry naming no record and not retired, or a schema that cannot be read.
- The command `anagraphe records check`, which `anagraphe check` also runs, and which reports `invalid-record-registry`, `stale-registry`, `vanished-identifier`, `reused-identifier` and `unknown-successor` at the JSON Pointer of each entry.
- The command `anagraphe records retire ID [--replaced-by NEW]`, which moves an identifier that no record holds from `records` into `retired`, with the date of the day and an optional successor. The command refuses while a schema cannot be read, since a record may hold the identifier unseen.

### Changed

- When the section `records` is declared, `anagraphe targets check` reads the retired identifiers of the registry. A target naming an identifier retired by a rename is reported as `renamed-target`, a warning, and is checked against the record of its last successor. A target naming an identifier retired without a successor is reported as `retired-target`, an error. Both findings replace `unknown-record` for a retired identifier.
- An atomic write of the core creates a file that does not exist yet, and removes it if a later file of the same write cannot be replaced.

### Fixed

- The patterns of the packaged schemas close on `$(?!\n)`, so that a validator of Python, which reads `$` before a final line break, refuses an identifier, a path or a date closed by a line break, as ECMA-262 does.
- A JSON document holding `NaN`, `Infinity` or `-Infinity`, which RFC 8259 excludes, is no longer read as JSON by the Python read side, as the TypeScript read side rejects it.
- The TypeScript read package orders the keys of a mapping holding a merge key `<<` as PyYAML orders them.
- A YAML timestamp naming an impossible date, such as `2026-02-30`, no longer stops Anagraphe with a `ValueError`. A frontmatter or a manifest holding one is reported as unreadable, a configuration or a schema registry holding one is a configuration error, and a scalar reading as one is quoted.

## [0.5.0] - 2026-11-14

### Added

- The logical targets of ADR 0006. A record names a record, a unit inside it, or a repository by the mapping `{repository, id, unit}`, defined in the schema resource `https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml`, which the package ships with the contract `anagraphe:repository@1` of `repository.yml`. The registry `specs/schema-registry.yml` of Anagraphe maps both for Kleisis.
- The section `targets` of `anagraphe.yml`, and the command `anagraphe targets check`, which `anagraphe check` also runs. The check reads `repository.yml`, the identifier of every record through `x-identifier` or the default key `id`, and the units of each record, then reports each finding of the first version of ADR 0006. A target into another repository is reported as `unverified-target`, at the level `note`.
- The package `anagraphe.targets` reads, normalizes and compares targets, and matches the entries of `x-target-contract`. The conformance cases `specs/conformance/targets.yml` fix each reading.
- An issue may take the level `note`, which the text report prints as `note:` and the findings log as the level `note`. A note does not block, and the summary line counts the notes when one is reported.

### Changed

- The walk of the schemas of record contracts moved from `anagraphe.bindings.schemas` to `anagraphe.core.schemas`, and the block anchors from `anagraphe.references.anchors` to `anagraphe.core.anchors`. The readings of the bindings are unchanged.

## [0.4.0] - 2026-11-11

### Changed

- **Breaking:** `anagraphe.yml` names its format under the key `_schema`, as its first key, with the value `anagraphe:configuration@2`. The key `schema_version` is retired: a command reading it stops with status 2 and names the value to write. A file without the key, or with another value, stops the same way.
- The schema registry of the section `bindings.records` is read in the format `_schema: kleisis:schema-registry@2`, which Kleisis now writes, and still in the legacy formats `schema_version: 1` and `schema_version: 2`.
- **Breaking:** a schema registry that declares no format stops the command with status 2 and names the value `_schema: kleisis:schema-registry@2`; version 0.3.0 read it as the format 1. A registry carrying both keys, or another value of either key, stops the same way.

## [0.3.1] - 2026-11-10

### Fixed

- When the target of an entry of `external` is a web address, Anagraphe keeps it whole and does not check that it exists. Version 0.3.0 read the address as a path and reported no file.

## [0.3.0] - 2026-11-10

### Added

- A condition of `indexes.members` may name under `keys` the keys that a member declares at its top level, such as the block `metadata` of a YAML record.
- Without `--config`, every command reads `config/tools/anagraphe.yml` or `anagraphe.yml` below the root. When both files exist, the command stops with status 2 and names both; when neither exists, the message names both places.
- Without `--root`, the root is read from the new environment variable `ANAGRAPHE_ROOT`, and otherwise is the nearest folder, from the current one upwards, holding one of both files, and otherwise the current folder.
- The short options `-r` for `--root`, `-c` for `--config`, and `-o` for `--output`.
- `anagraphe bindings show --format json` prints the bindings as JSON.
- `anagraphe move` asks for a confirmation on a terminal once its plan is printed, and `--yes` applies the plan without the question.

### Changed

- A given `--config` is read from the current folder, no longer from the root, and an absent file is an error. A call that runs from the root, such as `--root . --config config/anagraphe.yml`, reads the same file.
- The targets of every command, the arguments `OLD` and `NEW` of `move` and the argument `PATH` of `bindings show` are read from the current folder, no longer from the root.
- Without a terminal and without `--yes`, `anagraphe move` stops with status 2 and changes no file; a declined confirmation exits with status 1.

### Removed

- The option `--json` of `anagraphe bindings show`, replaced by `--format json`, with no alias.

### Fixed

- A group holding no member is no longer reported for a sort key that no member holds, since it sorts nothing.

## [0.2.2] - 2026-11-10

### Changed

- Read Markdown through Merismos at commit `feb6654`, which follows Obsidian 1.15.0: a wikilink runs to its first closing `]]`, `[[note\|alias]]` links to `note`, and an unclosed `$$` opening a line opens a formula running to the end of its container.

## [0.2.1] - 2026-11-04

### Fixed

- The package ships the marker `py.typed`, so the type checkers of consumers read its annotations.
- The Release workflow attaches the wheel and the sdist to each release, through the publish command of semantic-release.

## [0.2.0] - 2026-11-04

### Added

- The section `bindings` of `anagraphe.yml` and the commands `anagraphe bindings check` and `anagraphe bindings show` resolve the bindings of texts to the roles of tools along the directory chain, as [ADR 0005](docs/adr/0005-text-bindings.md) proposes. A record binds through the fields marked by `x-binds` in its schema, found through the schema registry of Kleisis. The check reports the kinds `unbound-text`, `invalid-binding`, `unreadable-binding-source`, `invalid-schema-binding`, `unresolved-schema-reference` and `unreadable-schema`. The contract `anagraphe:bindings@1`, with its specification and its conformance cases, fixes the readings of the bindings, and the JSON output of `bindings show` names it.

### Changed

- The syntaxes `markdown`, `wikilink` and `code` read the link destinations and the code spans of a Markdown file from [Merismos](https://github.com/esther-poniatowski/merismos), a new dependency, instead of regular expressions. Six readings change:
  - a destination holding balanced parentheses or escaped characters is read whole;
  - a destination between angle brackets, such as `[a](<my file.md>)`, is found;
  - a link is found when its text runs over two lines;
  - the outer link of a badge, `[![badge](image)](target)`, is found;
  - a link inside indented code is no longer read;
  - a code span holding mathematics, such as `` `notes/$x$` ``, no longer yields a path.
- The check of the prose units of an index reads its fenced code blocks from Merismos: a view fenced by tildes is admitted, a longer fence holds its inner fences, and a block inside a callout belongs to the callout.

## [0.1.0] - 2026-11-01

### Changed

- **Breaking:** the configuration `anagraphe.yml` takes `schema_version: 2`. This layout holds a shared `exclude`, then one section per capability: `indexes`, holding the former top-level keys, and `references`. The version 1 fails with a message naming the new layout.
- **Breaking:** the command line holds one group per section, as [ADR 0003](docs/adr/0003-pointers-across-moves.md) proposes. The command `anagraphe write` becomes `anagraphe indexes write`, and `anagraphe check` runs the check of every declared section.
- **Breaking:** the modules move into the subpackages `anagraphe.core`, `anagraphe.indexes` and `anagraphe.references`.
- **Breaking:** an exclusion selects files by patterns in the syntax of `.gitignore` under `paths`, exceptions included, and by metadata filters under `where`, such as `{status: archived}`. The key `gitignore` also applies the root `.gitignore`. The keys `directories`, `files` and `basenames` fail with the pattern replacing each of them. Hidden files and folders are excluded unless an exception admits them.
- **Breaking:** the summary line of a check names its section and counts each kind of issue, as in `indexes: processed 3 indexes holding blocks: 1 violations, 0 warnings (1 stale-block)`.
- **Breaking:** a target error is printed after `target:`, not after `configuration:`.
- **Breaking:** the index of a collection specifies the membership, the order and the nesting of its groups (e.g. the group keys `where`, `members`, `sort`, `order`, `sequence`), as [ADR 0002](docs/adr/0002-collection-owned-order.md) decides.
- **Breaking:** the title, then the path, break the ties of every sort key, the key `date` included.
- The check command reports each source of order ignored by the mode of its group.
- The check command reports a retired key under every index, whether or not it holds the region of groups.
- A key of the members sorts its numbers by value, before its other values.

### Added

- The section `references.unlinkable` declares the files that the other files must not cite, by path, type or metadata, such as `{status: archived}`, with the citing files exempted under `unless` and a warning level under `blocking: false`. A pointer citing such a file is reported as `unlinkable-target`, the kind of the Geonexus frontmatter checker.
- The indexes report a file whose metadata cannot be parsed as `unreadable-metadata`, in place of the missing fields that followed from its empty metadata, and the findings log declares the run incomplete.
- The commands `check`, `indexes check` and `refs check` write their findings as a SARIF 2.1.0 log of the findings profile of Elenchos under `--format sarif`, on standard output or at the path of `--output`, as [ADR 0004](docs/adr/0004-findings-output.md) proposes. Each issue carries a locus, such as `link:<target>` or the JSON Pointer of its key, and each section declares its kinds in a catalogue. The text report and the exit status are unchanged.
- The command `anagraphe refs check` reports the references that name no file or anchor, or break a convention. Its issue kinds are `broken`, `outside-repository`, `convention`, `broken-anchor`, `heading-fragment`, `foreign-scheme` and `unreadable-file`, each defined by the [reference specification](docs/guide/references.md).
- The conventions of the pointers under `references.conventions`: cascading rules that admit syntaxes, path styles (`relative`, `root`, `absolute`, `shortest`, `{base: folder}`) and the strictness of each syntax, by path pattern, file type, metadata filter, region or syntax. They replace the bases `markdown.body`, `markdown.frontmatter` and `records[].base`. The issue kinds `link-format` and `ambiguous-link` are added.
- The registry of syntaxes under `references.syntaxes`, replacing `references.markdown` and `references.records`: the built-in syntaxes `markdown`, `wikilink`, `code` (a backticked path) and `latex`, each redefinable, and further syntaxes declared by a pattern or by the keys of a YAML, JSON or TOML document.
- **Breaking:** an index lists the files of the types declared under `indexes.members`, by default its Markdown notes and its YAML records, and reads their entry fields from their metadata source. A YAML record without a block `metadata` is now listed; before, it was dropped without notice. A file of another type, such as a PDF, can be declared a member. A file declared under the index key `files` is listed once, by its declared entry.
- The metadata sources under the top-level key `metadata`: the frontmatter, or a YAML, JSON or TOML document at declared key paths, or none, by path and type. The filters of the exclusions and of the conventions read through them, and they mark the regions `metadata` and `content`.
- The command `anagraphe move` moves a file or a folder, rewrites every pointer to it, and updates the affected indexes, as the [usage guide](docs/guide/usage.md) describes.
- The index key `external` and the member key `superseded_by`, each resolved to a file. A note declaring `superseded_by` must hold an archived status.
- The vocabulary sections `key_values`, `context_relations` and `archived_statuses`.
- The configuration key `migrations`, to tolerate the retired key `cites` in declared files.
- The issue kinds `invalid-link`, `duplicate-member`, `unknown-filter-key`, `undeclared-value`, `unranked-value`, `ignored-order`, `nest-cycle`, `invalid-external`, `unarchived-superseded`, `retired-key` and `migration-key`, each defined by the [index specification](docs/guide/index-specification.md).

### Removed

- **Breaking:** every construction retired by ADR 0002 (e.g. the member key `group`, the mode `construction`). Each leftover fails with a message naming its replacement.
- **Breaking:** the core no longer parses typed citations, so the checks of citations and of goals are removed.
- **Breaking:** the issue kinds `unknown-target`, `missing-evidence`, `mirror-citation`, `order-conflict`, `unknown-goal`, `off-goal`, `redundant-sequence` and `unknown-sequence-entry` are removed. A redundant or unknown entry of a sequence is now reported as `ignored-order` or `invalid-link`.
