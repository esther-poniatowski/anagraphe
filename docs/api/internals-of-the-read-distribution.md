<a id="internals-of-the-read-distribution"></a>

# Internals of the Read Distribution

The modules below are private to the distribution `anagraphe-read`. Their names and contents can change without a change of its version; a consumer imports `anagraphe_read` alone. Their entries are left out of the index, so that a reference to a public name resolves to the interface.

<a id="composition-of-the-read-side"></a>

## Composition of the Read Side

The composition of the read side of one repository, and the facade that the interface exposes.

The composition builds, from the configuration of a repository and a state provider, the objects
that every reader of the repository needs: the identity of the repository, the walk of its records
with the declarations of their contracts, the key binding a record to its contract, the resolution
context, the record resolver and the binding resolver. Each object is built at its first use, and
once. The command line of Anagraphe and `open_repository()` both build their objects through
`compose()`, so the wiring exists once.

### anagraphe_read._repository.git_provider(cache=None)

Return the Git provider of ADR 0010, which reads the clone of each state, then the cache.

The cache is the folder named by the variable `ANAGRAPHE_CACHE`, else `anagraphe/states`
below the cache folder of the user, unless `cache` names another bare repository. The
provider reads offline; `anagraphe states fetch` fills the cache.

### anagraphe_read._repository.addressing_schema()

Return a copy of the resource `addressing.v1`, whose `$id` is `ADDRESSING_ID`.

A consumer registers the resource under its `$id` in the schema registry of its validator, so
that a schema referencing the definition `target` resolves without a network access.

### Examples

```pycon
>>> addressing_schema()["$id"].endswith("addressing.v1.schema.yml")
True
```

### *class* anagraphe_read._repository.RecordFile(path, contract, data, identifier=None, problem=None, root=PosixPath('.'))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A record of the repository read as a file: its path, the contract that it names, its data.

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The path of the file, relative to the root, written with `/`.

#### contract *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The value of the binding key of the record, None when the record names no contract.

#### data *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The frontmatter of a note, or the top-level mapping of a document; empty when it holds none.

#### identifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The identifier of the record when its schema declares the field by `x-identifier` and the
record holds a string there, None otherwise.

#### problem *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Why the record cannot be read, None when it can.

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)* *= PosixPath('.')*

#### position(path)

Return the line and the column, from 1, where the node at a positional path opens.

A step that leaves the data, such as the name of a missing field, stops at the closest
existing ancestor. The data as a whole, and a file that cannot be composed, have no
position.

### *class* anagraphe_read._repository.Composition(root, configuration, provider)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The objects of the read side of one repository, each built at its first use.

* **Parameters:**
  * **root** (*Path*) – The root of the repository, resolved.
  * **configuration** ([*Configuration*](read-interface.md#anagraphe_read.Configuration)) – The sections of `anagraphe.yml` that the read side reads.
  * **provider** ([*StateProvider*](read-interface.md#anagraphe_read.StateProvider)) – The reader of the selected states of other repositories.

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### configuration *: [Configuration](read-interface.md#anagraphe_read.Configuration)*

#### provider *: [StateProvider](read-interface.md#anagraphe_read.StateProvider)*

#### *property* identity *: [Identity](read-interface.md#anagraphe_read.Identity)*

Return the identity of the repository, derived from the section `repository`, the
remote `origin` and the folder of the root.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the former identifiers list the derived identifier.

#### *property* walk *: RecordWalk | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the walk of the records of the section `targets`, None without the section.

The record registry named by the section `records` is no record of the walk.

#### *property* declarations *: Declarations | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the declarations of the contracts of the schema registry of the section
`targets`, None when the section declares no schema registry.

#### *property* binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the key of a record naming its contract, `_schema` by default.

#### *property* context *: ResolutionContext*

its submodules, named through the provider,
and the repositories of the section `resolution`.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If two entries select states of one repository, or an entry names the root itself.
* **Type:**
  Return the resolution context of the root

#### *property* resolver *: RecordResolver*

Return the record resolver of the root, its context built at the first call.

#### *property* metadata *: MetadataReader*

Return the reader of the metadata of the files, the built-in sources without a file.

#### *property* exclusions *: Exemptions*

Return the shared exclusions of the files, the hidden paths alone without a file.

#### *property* pointer_reader *: PointerReader*

Return the reader of the pointers of the files, the built-in syntaxes without a
section `references`.

#### *property* binding_resolver *: BindingResolver*

Return the resolver of the bindings of the texts.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration declares no section `bindings`.

### anagraphe_read._repository.compose(root, configuration, provider=None)

Return the composition of the read side of the repository at `root`.

Without a provider, the composition reads the states of other repositories through
`git_provider()`.

### *class* anagraphe_read._repository.RepositoryReader(composition)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the identity, targets, records and bindings of one repository.

`open_repository()` creates a reader for the repository. Each operation reads local files or
the selected states of other repositories through the provider; none writes a file.

#### *property* root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

Return the root of the repository, resolved.

#### *property* identity *: [Identity](read-interface.md#anagraphe_read.Identity)*

its identifier, its former identifiers, the
source of the identifier and its problems.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the former identifiers list the derived identifier.
* **Type:**
  Return the identity of the repository

#### *property* configuration *: [Configuration](read-interface.md#anagraphe_read.Configuration)*

Return the sections of `anagraphe.yml` that the read side reads.

#### *property* roles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

Return the roles that the section `bindings` declares, none without the section.

#### resolve(target)

Return the state, and the registered record, of a target.

A target of the repository itself, or of one of its former identifiers, resolves to the
outcome `local`, which the reader resolves in its own working tree.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the resolution context selects two states of one repository, or names the root.

#### read(resolution, contracts=())

Return the verified bytes of the record of a resolved target.

* **Parameters:**
  * **resolution** ([*anagraphe_read.Resolution*](read-interface.md#anagraphe_read.Resolution)) – The resolution of the target, whose outcome is `record`.
  * **contracts** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The entries of each `x-target-contract` declared on the citing field; none admits
    every contract.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the resolution places no record.

#### bindings(path, role)

Return the values bound to a text for a role, resolved along the directory chain.

* **Parameters:**
  * **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path of the text, relative to the root, written with `/`.
  * **role** ([*Role*](read-interface.md#anagraphe_read.Role)) – The role, with its merge rule.
* **Raises:**
  * [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration declares no section `bindings`, or no key for the role.
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### references(path)

Return the pointers written in one file, each resolved to the file that it names.

The syntaxes and the conventions are those of the section `references`, the built-in
ones without it. A candidate naming no file is a pointer only when its syntax reports
unresolved targets, as `anagraphe refs check` decides.

* **Parameters:**
  **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path of the file, relative to the root, written with `/`.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### mentions(path)

Return the paths written in one file, each with the paths that it may name.

A mention is every candidate of the syntaxes of the section `references`, the built-in
ones without it, and of the Markdown links and wikilinks, whether or not it names a file
and whatever the strictness of its syntax, and every bare path where no syntax took its
span, as `anagraphe move` reads them. A mention naming an existing file or folder names
it alone; otherwise its readings are every path that a move tries for it.

* **Parameters:**
  **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path of the file, relative to the root, written with `/`.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### metadata(path)

Return the metadata of one file, read from the source that the configuration declares.

The source is the frontmatter of a note, the top-level mapping or the declared key paths
of a document, the built-in sources without a declaration. A file that holds no metadata,
or cannot be read, yields an empty mapping.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### index_type(path)

Return the name of the type of the index at a repository-relative path.

The type is the one that the first matching glob of `indexes.index_type_locations`
fixes, else the `index_type` that the index declares when it names a loaded type, else
`indexes.default_index_type`, else the built-in type `plain`. A repository without the
section `indexes` loads no type, so each index takes `plain`. The key `index_type`
belongs to the index itself, so no field key rebinds it.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### field_key(name)

Return the key of the members that holds a field of the index protocol.

The key is the one that `indexes.field_keys` binds, else the name of the field, and
`aliases` for the field `title`. A field that the configuration removes has no key.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the name is no field of the index protocol.

#### *property* metadata_schema *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the file of the JSON Schema of the metadata of the files, which
`indexes.metadata_schema` names, None without the key.

#### exempt(path)

Return whether the shared exclusions leave a repository-relative file out.

The shared exclusions are the hidden paths, the top-level `exclude` of the
configuration, and the paths that Git ignores when the configuration says so.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### *property* binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the key of a record naming its contract, `_schema` by default.

#### *property* schema_registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the schema registry through which a record reaches the schema of its contract,
None when the section `targets` declares none.

#### records()

Return every record of the repository, in the sorted order of the walk.

The walk excludes the files that the configuration exempts, the record registry, and the
files of nested repositories.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration declares no section `targets`.

### anagraphe_read._repository.open_repository(root, \*, config=None, provider=None)

Return a reader for the repository at `root`.

The configuration is the file `config`, read from the current folder, else the file
`anagraphe.yml` that Hodegos locates at one place of the root: the root itself, its subfolder
`.config/`, or its subfolder `config/`. A root holding no file
at these places opens with the empty configuration, so that its submodules still resolve. The
provider reads the selected states of other repositories, `git_provider()` by default.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration is invalid, if `config` names no file, or if two places of the root
      hold a file.

The configuration of a repository, `anagraphe.yml`, as the read side reads it.

Hodegos locates the file, through `anagraphe_read._core.configuration.discover_configuration()`:
the file lies at `anagraphe.yml` below the root, in its subfolder `.config/`, or in its subfolder
`config/`, and two places holding a file is an error, unless the caller names another file. The file declares its format under `_schema`, the sources of the metadata of its files under `metadata`, and the files
that every section excludes under `exclude`. The read side parses these sections:

- `targets`, parsed by `anagraphe_read._targets.configuration`;
- `records`, parsed by `anagraphe_read._targets.registry.configuration`, which names the
  record registry. Its records are those of the walk of the section `targets`, so it requires
  that section;
- `bindings`, parsed by `anagraphe_read._bindings.configuration`;
- `resolution`, parsed by `anagraphe_read._resolution.configuration`, which declares the
  repositories that the targets name besides the submodules, and the machine file of their local
  clones;
- `repository`, parsed by `anagraphe_read._targets.identity`, which declares the override of
  the identifier of the repository and its former identifiers;
- `references`, of which `anagraphe_read._references.configuration` parses the syntaxes, the
  conventions, the schemes and the exclusions, which find and resolve the pointers of a file. Its
  syntax `record-path` reads the schemas of the records through the schema registry of
  `Configuration.record_schemas`;
- `indexes`, of which `anagraphe_read._indexes.configuration` parses the field keys and the
  index types, which resolve the key of a field and the type of an index.

The command line of Anagraphe parses the rest of `indexes` and of `references` from
`Configuration.document`. A section left out is None, so a repository
adopts each one apart.

### anagraphe_read._configuration.FORMAT_KEY *= '_schema'*

The key of `anagraphe.yml` naming its format.

### anagraphe_read._configuration.CONFIGURATION_FORMAT *= 'anagraphe:configuration@4'*

The format of `anagraphe.yml` read by this release.

### anagraphe_read._configuration.FORMER_FORMAT *= 'anagraphe:configuration@3'*

The former format, whose code fixed the keys of the fields of an index, with the changes to
write (ADR 0013 and ADR 0014).

### anagraphe_read._configuration.EARLIER_FORMAT *= 'anagraphe:configuration@2'*

The format before the former one, whose section `indexes` named a vocabulary.

### anagraphe_read._configuration.RETIRED_FORMAT_KEY *= 'schema_version'*

The key that named the version of the layout before `_schema`, rejected with its replacement.

### anagraphe_read._configuration.TOP_LEVEL_KEYS *= frozenset({'_schema', 'bindings', 'exclude', 'indexes', 'metadata', 'records', 'references', 'repository', 'resolution', 'targets'})*

The top-level keys of the format of `anagraphe.yml`.

### *class* anagraphe_read._configuration.Configuration(targets=None, bindings=None, records=None, resolution=ResolutionConfig(repositories={}, clones={}, machine_file=None, config=None), repository=None, metadata=None, exclusions=None, references=None, indexes=None, document=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The sections of `anagraphe.yml` that the read side reads, None for each section left out.

A repository without a configuration file reads as the empty configuration, `Configuration()`.

#### targets *: TargetConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the records whose targets are read, and their schema registry.

* **Type:**
  The section `targets`

#### bindings *: BindingConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the key of each role, and the files that must be bound.

* **Type:**
  The section `bindings`

#### records *: RecordsConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the place of the record registry.

* **Type:**
  The section `records`

#### resolution *: ResolutionConfig* *= ResolutionConfig(repositories={}, clones={}, machine_file=None, config=None)*

The repositories that the targets name besides the submodules, and their local clones.

#### repository *: DeclaredIdentity | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The override of the identifier of the repository and its former identifiers; None when the
section `repository` is left out.

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from the source that the repository declares for it.

#### exclusions *: Exemptions | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The files that every section excludes, declared under `exclude`.

#### references *: ReadReferences | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The section `references`, as far as it finds and resolves pointers.

#### indexes *: IndexReading | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The section `indexes`, as far as it binds the keys of the fields and places the types.

#### document *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The mapping read from the file, which also holds the sections of the command line.

#### *property* record_schemas *: RecordSchemas | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the schema registry of the records and their binding key, as the section
`targets` declares them, else as the section `bindings` does; None when neither does.

### anagraphe_read._configuration.record_schemas(targets_section, bindings_section)

Return the schema registry of the records declared by the section `targets`, else by the
section `bindings`; None when neither declares one.

### anagraphe_read._configuration.load_configuration(root, path)

Validate the configuration file of a repository, and parse the sections of the read side.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the file lies outside the repository, cannot be read, declares another format, holds an
      unknown top-level key, or holds an invalid section of the read side.

<a id="core-of-the-read-side"></a>

## Core of the Read Side

Primitives of the configuration of a repository, shared by every subpackage.

Each subpackage parses its own section of `anagraphe.yml` with these primitives, so that a
malformed value raises the same error, with the same wording, in every section.

Hodegos locates the file, as its specification states: the file lies at `anagraphe.yml` below the
root, in its subfolder `.config/`, or in its subfolder `config/`, and two places holding a file
is an error. A file kept in another folder is named by the configuration option. The specification
lies at [https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md).

### anagraphe_read._core.configuration.TOOL *= Tool(name='anagraphe', extensions=('yml',), pyproject=False, stacked=False)*

the file `anagraphe.yml` and the variable
`ANAGRAPHE_ROOT`.

* **Type:**
  The convention of Anagraphe for Hodegos

### anagraphe_read._core.configuration.CONFIG_FILE *= 'anagraphe.yml'*

The name of the configuration file.

### *exception* anagraphe_read._core.configuration.ConfigurationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report an invalid Anagraphe configuration with an actionable message.

### anagraphe_read._core.configuration.discover_configuration(root=None, config=None)

Return the root of a command and its configuration file, located through Hodegos.

The root is `root`, read from the current folder, else the folder named by the variable
`ANAGRAPHE_ROOT`, else the nearest folder, from the current one upwards, holding the file at
one of its places, else the current folder. The configuration is the file `config`, read from
the current folder, else the single place of the root holding `anagraphe.yml`.

* **Returns:**
  The root, resolved, and the configuration file, absolute, or None when no place of the
  root holds one.
* **Return type:**
  [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Path, Path | None]
* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If `config` names no file, or if two places of the root hold a file.

### anagraphe_read._core.configuration.mapping(value, field)

Return a mapping field, an absent field as an empty mapping, or raise.

### anagraphe_read._core.configuration.strings(value, field)

Return a list of strings as a frozen set, an absent field as an empty set, or raise.

### anagraphe_read._core.configuration.strings_in_order(value, field_name)

Return a list of strings in its order, an absent field as an empty tuple, or raise.

### anagraphe_read._core.configuration.known_keys(raw, allowed, field)

Reject a key outside the keys of a section, so that a misspelled key fails loudly.

### anagraphe_read._core.configuration.repository_path(root, value, field)

Resolve a declared path and require it to remain inside the repository.

### anagraphe_read._core.configuration.load_yaml(path)

Load one YAML mapping from disk.

Filters on the metadata of a file: the `where` of a group, and the `where` of an exclusion.

A filter maps each key to one admitted value or to a list of admitted values. A file matches when
every key holds an admitted value, and a key holding a list matches when the list holds one. Values
compare as text, booleans in lowercase, so `archived: false` matches the value `false`.

### anagraphe_read._core.filters.scalar(value)

Return a metadata value in the form that a filter compares, booleans in lowercase.

### anagraphe_read._core.filters.scalars(value)

Return the values that a filter compares: each element of a list, else the value itself.

### Examples

```pycon
>>> scalars(["x", True]), scalars(None)
(('x', 'true'), ('',))
```

### *class* anagraphe_read._core.filters.Filter(conditions=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The admitted values of each key of a filter.

### Examples

```pycon
>>> archived = Filter((("status", ("archived",)),))
>>> archived.selects({"status": "archived"}), archived.selects({"status": "new"})
(True, False)
>>> Filter((("tags", ("x",)), ("draft", ("false",)))).selects({"tags": ["y", "x"], "draft": False})
True
```

#### conditions *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]], ...]* *= ()*

#### selects(data)

Whether the metadata of a file holds an admitted value of every key.

### anagraphe_read._core.filters.parse_filter(value)

Parse a filter written as a mapping from keys to a value or a list of values.

### Examples

```pycon
>>> parse_filter({"role": ["memo", "sketch"]})
(Filter(conditions=(('role', ('memo', 'sketch')),)), [])
>>> parse_filter(["role"])[1], parse_filter({})[1]
(['must map keys to values'], ['must name at least one key'])
```

Conditions on a file: its path, its type, and its metadata, shared by every declared rule.

The metadata sources, the syntaxes of the pointers and their conventions are each declared as a
list of rules, and each rule applies under one condition written in the same form:

- `paths`: patterns in the syntax of `.gitignore`, matched against the repository-relative path;
- `types`: file suffixes, such as `md` or `tex`;
- `where`: metadata filters, one matching filter sufficing.

A part left out admits every file, and a file meets the condition when it meets every stated part.

### anagraphe_read._core.conditions.FILE_KEYS *= frozenset({'paths', 'types', 'where'})*

The keys of a condition on a file.

### *class* anagraphe_read._core.conditions.Condition(patterns=(), types=frozenset({}), filters=(), spec=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The files to which a rule applies; an absent part admits every file.

### Examples

```pycon
>>> condition = Condition(("/docs/",), frozenset({"md"}))
>>> condition.holds("docs/a.md"), condition.holds("docs/a.tex"), condition.holds("notes/a.md")
(True, False, False)
```

#### patterns *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### types *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

#### filters *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Filter, ...]* *= ()*

#### spec *: GitIgnoreSpec | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### holds(rel, metadata=None)

Whether a repository-relative file meets every stated part of the condition.

### anagraphe_read._core.conditions.parse_condition(value, field_name, allowed=frozenset({'paths', 'types', 'where'}))

Parse a condition, and return it with the keys that the caller admits beyond the file keys.

Exclusions: the files kept out of a capability, by path pattern and by metadata.

The patterns follow the syntax of `.gitignore`, read by the library `pathspec`, and the metadata
filters take the form of the filter `where` of a group, applied to the metadata that the declared
sources read. Under the key `git_ignored`, the files that Git ignores without tracking them are
excluded too, so that a file listed in `.git/info/exclude` stays out of every check of the clone
until Git tracks it. The rules are those of the `.gitignore` files and of `.git/info/exclude`,
never the global excludes file of a machine, and each file that a rule of `.git/info/exclude`
alone excludes is reported as a note, of the kind `LOCALLY_EXCLUDED`.

### anagraphe_read._core.exclusions.LOCALLY_EXCLUDED *= 'locally-excluded'*

A file that a rule of `.git/info/exclude` alone excludes from every check.

### anagraphe_read._core.exclusions.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='locally-excluded', description='A rule of .git/info/exclude, which no commit records, excludes a file from every check.', blocking=False, note=True),)*

Every kind of issue that the exclusions report.

### anagraphe_read._core.exclusions.HIDDEN *= ('.\*',)*

the hidden files and folders, which hold the state
of a tool. A declared exception, such as `!.github/`, admits one of them again.

* **Type:**
  The patterns excluded before any declared one

### *class* anagraphe_read._core.exclusions.Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The files excluded from every walk of the repository, by path and by metadata.

The patterns follow the syntax of `.gitignore`, read by the library `pathspec`, after the
pattern `.*` of the hidden paths. A later pattern prevails over an earlier one, so an
exception opening on `!` admits a path again. The filters exclude each file whose metadata
one of them selects. The paths that Git ignores without tracking them, a folder written with a
final `/`, are excluded with all they hold. The folder `.git` is never read.

### Examples

```pycon
>>> exemptions = Exemptions(("vendor/", "/build/", "lib/snippets/*", "!lib/snippets/_index.md"))
>>> [exemptions.contains(PurePosixPath(path)) for path in ("a/vendor/x.md", "build/x.md",
...  "a/build/x.md", "lib/snippets/x.md", "lib/snippets/_index.md", ".venv/x.md", "a.md")]
[True, True, False, True, False, True, False]
>>> ignored = Exemptions(ignored=frozenset({"notes/draft.md", "scratch/"}))
>>> [ignored.contains(PurePosixPath(path)) for path in ("notes/draft.md", "scratch/a/b.md",
...  "notes/a.md")]
[True, True, False]
```

#### patterns *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The declared patterns, in their order, after the hidden paths.

#### filters *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Filter, ...]* *= ()*

#### metadata *: [Callable](https://docs.python.org/3/library/typing.html#typing.Callable)[[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Return the metadata of a repository-relative file, read only when a filter is declared.

#### ignored *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The paths that Git ignores without tracking them, each folder with a final `/`.

#### local *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The paths of `ignored` that a rule of `.git/info/exclude` alone ignores, which the
commands report, since no commit records that rule.

#### spec *: GitIgnoreSpec*

#### excludes_directory(folder)

Return whether a repository-relative folder, and all it holds, is excluded by path.

#### excludes_path(path)

Return whether a repository-relative file is excluded by its path alone.

#### locally_excluded()

Return the paths that a rule of `.git/info/exclude` alone keeps out of the checks.

A path of `local` that a hidden name or a declared pattern already excludes stays out
of the checks without that rule, so it is left out.

### Examples

```pycon
>>> exemptions = Exemptions(("vendor/",), local=frozenset({"a.md", "vendor/b.md", ".w/"}))
>>> sorted(exemptions.locally_excluded())
['a.md']
```

#### contains(path)

Return whether a repository-relative file is excluded, by its path or by its metadata.

#### union(other)

Return the exemptions of a section added to the shared ones, the section patterns last.

A pattern of the section therefore prevails over a shared one, as a later line of a
`.gitignore` does, and the filters of both apply.

### anagraphe_read._core.exclusions.EXCLUDE_KEYS *= frozenset({'git_ignored', 'gitignore', 'paths', 'where'})*

The keys of an exclusion, and the retired keys with the pattern that replaces each of them.

### anagraphe_read._core.exclusions.exemptions(value, field_name, root, metadata=None)

Parse one `exclude` mapping: its patterns, its metadata filters, the reading of
`.gitignore`, and the exclusion of the files that Git ignores without tracking them.

The metadata reader is the one declared for the repository, so that a filter tests the fields
of a file where its source writes them.

### anagraphe_read._core.exclusions.local_issues(local)

Return one note for each path that a rule of `.git/info/exclude` alone excludes.

### Examples

```pycon
>>> [issue.format() for issue in local_issues(frozenset({"notes/draft.md"}))]
['notes/draft.md:1: note: locally-excluded: a rule of .git/info/exclude leaves the file out of every check, until Git tracks it']
```

The metadata of a file, read from the source that the repository declares for it.

A source names where the fields of a file are written:

- `frontmatter`: the YAML block opening a text file between two lines `---`;
- a structured document, `yaml`, `json` or `toml`, at declared key paths. The mappings found
  at those paths merge in their order, a later one overriding an earlier one, and the path `.`
  names the top level of the document;
- `none`: the file holds no metadata.

The repository declares its sources under `metadata`, as rules holding a condition on the path or
the type of a file. The rules cascade after the built-in ones, and the last matching rule names the
source. The built-in rules read the frontmatter of a Markdown note, and the top level of a YAML or
JSON document overridden by its block `metadata`. The metadata region of a file, where its fields are
written, tells a pointer of the metadata from a pointer of the content.

The default identifier of a file is the key `id` of its source, as `Identifier` states:
the first declared key path holding the key gives the identifier, and a later path holding another
value is a conflict.

### Examples

```pycon
>>> reader = MetadataReader(Path("."), parse_metadata([
...     {"when": {"types": ["toml"]}, "from": {"toml": ["tool.notes"]}}], "metadata"))
>>> reader.source_of("a.md").kind.value, reader.source_of("pyproject.toml").at
('frontmatter', ('tool.notes',))
```

### anagraphe_read._core.metadata.YAML_SUFFIXES *= ('.yml', '.yaml')*

The suffixes of a YAML document.

### anagraphe_read._core.metadata.TOP *= '.'*

The key path naming the top level of a document.

### anagraphe_read._core.metadata.IDENTIFIER_KEY *= 'id'*

The key holding the default identifier of a file in its metadata source.

### *class* anagraphe_read._core.metadata.SourceKind

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The kind of source holding the metadata of a file.

#### FRONTMATTER *= 'frontmatter'*

#### YAML *= 'yaml'*

#### JSON *= 'json'*

#### TOML *= 'toml'*

#### NONE *= 'none'*

### anagraphe_read._core.metadata.split_frontmatter(text)

Return the parsed frontmatter of a note and its body; an empty mapping when absent.

### Examples

```pycon
>>> split_frontmatter("---\nrole: memo\n---\n# Title\n")
({'role': 'memo'}, '# Title\n')
>>> split_frontmatter("# No frontmatter\n")
({}, '# No frontmatter\n')
```

### anagraphe_read._core.metadata.frontmatter_problem(text)

Return why the frontmatter of a note cannot be read, None when it is absent or readable.

### Examples

```pycon
>>> frontmatter_problem("---\nrole: memo\n---\n"), frontmatter_problem("# Title\n")
(None, None)
>>> frontmatter_problem("---\nrole: memo\n# Title\n")
'the frontmatter opens on --- and never closes'
>>> frontmatter_problem("---\n- a\n- b\n---\n")
'the frontmatter is not a mapping'
```

### *class* anagraphe_read._core.metadata.Source(kind, at=('.',))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One source of metadata: its kind and, for a document, the key paths merged in order.

### Examples

```pycon
>>> Source(SourceKind.YAML, (".", "metadata")).read("role: memo\nmetadata: {status: new}\n")
{'role': 'memo', 'status': 'new'}
>>> Source(SourceKind.JSON, ("project",)).read('{"project": {"status": "archived"}}')
{'status': 'archived'}
>>> Source(SourceKind.TOML, ("tool.notes",)).read('[tool.notes]\nrole = "memo"\n')
{'role': 'memo'}
```

#### kind *: SourceKind*

#### at *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('.',)*

#### read(text)

Return the metadata held by a text, an empty mapping when the source holds none.

#### top_level(text)

Return the top level of a text: its frontmatter, or the top-level mapping of its
document, whatever the declared key paths; an empty mapping when it holds none.

### Examples

```pycon
>>> sorted(Source(SourceKind.YAML, (".", "metadata")).top_level("metadata: {a: 1}\nb: 2\n"))
['b', 'metadata']
```

#### parse(text)

Return the metadata held by a text, and why it cannot be read, None when it can.

A text that cannot be parsed holds no metadata, so its mapping is empty.

### Examples

```pycon
>>> Source(SourceKind.JSON, (".",)).parse('{"status": "new"')[0]
{}
>>> Source(SourceKind.JSON, (".",)).parse('{"status": "new"')[1].split(":")[0]
'the document is not valid JSON'
```

#### region(text)

Return the spans of a text where its metadata is written, as character offsets.

A frontmatter spans its block. A YAML document spans each node at a declared path. A JSON
or TOML document spans the whole text when its top level is declared, and nothing
otherwise.

#### holders(document, key)

Return the keys and the value of each declared mapping of a parsed document that holds a
key with a value other than null, in the declared order of the key paths.

The document is the frontmatter of a note, or the top-level value of a structured document.
As in `parse()`, the path `.` holds no key naming the first segment of a deeper
declared path.

### Examples

```pycon
>>> source = Source(SourceKind.YAML, (".", "metadata"))
>>> source.holders({"id": "a", "metadata": {"id": "b"}}, "id")
[(('id',), 'a'), (('metadata', 'id'), 'b')]
>>> source.holders({"id": None, "metadata": {"id": "b"}}, "id")
[(('metadata', 'id'), 'b')]
>>> Source(SourceKind.NONE).holders({"id": "a"}, "id")
[]
```

### *class* anagraphe_read._core.metadata.Identifier(value, keys, conflicts=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The default identifier of a file: the key `id` of its metadata source.

The first key path of the source, in its declared order, whose mapping holds `id` with a
value other than null gives the identifier. Each later path holding another value is a
conflict, which the check of the targets reports as `invalid-identifier`. A source naming no
path, or the kind `none`, gives no identifier.

### Examples

```pycon
>>> source = Source(SourceKind.YAML, (".", "metadata"))
>>> found = Identifier.of(source, {"id": "a", "metadata": {"id": "b"}})
>>> found.value, found.keys, found.conflicts
('a', ('id',), ((('metadata', 'id'), 'b'),))
>>> Identifier.of(source, {"metadata": {"id": "b"}}).keys
('metadata', 'id')
>>> absent = Identifier.of(source, {"title": "T"})
>>> absent.value, absent.keys
(None, ('id',))
```

#### value *: [Any](https://docs.python.org/3/library/typing.html#typing.Any)*

The value of the identifier, None when no declared path holds the key.

#### keys *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

The keys of the field holding the identifier; the field of the first declared path when no
path holds the key, and no key for a source of the kind `none`.

#### conflicts *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...], [Any](https://docs.python.org/3/library/typing.html#typing.Any)], ...]* *= ()*

The keys and the value of each later path holding another value.

#### *classmethod* of(source, document)

Return the default identifier of a parsed document read through its source.

### *class* anagraphe_read._core.metadata.MetadataRule(condition, source)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A condition on the path or the type of a file, and the source of its metadata.

#### condition *: Condition*

#### source *: Source*

### anagraphe_read._core.metadata.BUILT_IN *= (MetadataRule(condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), source=Source(kind=SourceKind.FRONTMATTER, at=('.',))), MetadataRule(condition=Condition(patterns=(), types=frozenset({'yaml', 'yml'}), filters=()), source=Source(kind=SourceKind.YAML, at=('.', 'metadata'))), MetadataRule(condition=Condition(patterns=(), types=frozenset({'json'}), filters=()), source=Source(kind=SourceKind.JSON, at=('.', 'metadata'))))*

The built-in rules, before every declared rule.

### anagraphe_read._core.metadata.NO_SOURCE *= Source(kind=SourceKind.NONE, at=('.',))*

The source of a file that no rule names.

### *class* anagraphe_read._core.metadata.MetadataReader(root, rules=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the metadata of the files of one repository from their sources, each file once.

#### source_of(rel)

Return the source named by the last rule whose condition holds for a file.

#### declared_keys(rel)

Return the keys that a file declares at its top level, read from its source.

#### identifier(rel)

Return the default identifier of a file, None when its source holds none.

The identifier is read from the top level of the file, through the key paths of its
source, as `Identifier` states.

#### region(rel, text)

Return the spans of the text of a file where its metadata is written.

### anagraphe_read._core.metadata.metadata_of(rel, text)

Return the metadata of a file under the built-in sources, an empty mapping when it holds none.

### Examples

```pycon
>>> metadata_of("a.md", "---\nstatus: archived\n---\n")
{'status': 'archived'}
>>> metadata_of("r.yml", "role: memo\nmetadata: {status: new}\n")
{'role': 'memo', 'status': 'new'}
>>> metadata_of("r.yml", "- a list\n"), metadata_of("x.py", "status = 1\n")
({}, {})
```

### anagraphe_read._core.metadata.parse_metadata(value, field_name)

Parse the declared metadata rules, each a condition `when` and a source `from`.

Markdown links: their syntax, and the parts of their target.

A target splits into an optional URL scheme, a path and an optional fragment. Both subpackages
read link targets through this module: the indexes read the links of a frontmatter, and the
references split every target that they find, the links of a text being located by Merismos.

### anagraphe_read._core.links.VALUE_WIKILINK *= re.compile('^!?\\\\[\\\\[([^\\\\[\\\\]|\\\\n]+?)(?:\\\\|[^\\\\[\\\\]\\\\n]\*)?\\\\]\\\\]$')*

A whole value written as one wikilink, capturing its target.

### anagraphe_read._core.links.VALUE_LINK *= re.compile('^\\\\[[^\\\\]\\\\n]\*\\\\]\\\\(([^)\\\\s]+)(?:\\\\s+"[^"]\*")?\\\\)$')*

A whole value written as one Markdown link, capturing its target, an optional title excluded.

### anagraphe_read._core.links.SCHEME *= re.compile('^([a-zA-Z][a-zA-Z0-9+.-]\*):')*

A URL scheme opening a target.

### *class* anagraphe_read._core.links.Target(scheme, path, fragment)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The parts of a link target, its percent-encoding decoded.

### Examples

```pycon
>>> Target.parse("../b/a%20b.md#%5Eclaim")
Target(scheme=None, path='../b/a b.md', fragment='^claim')
>>> Target.parse("https://example.org/page#section").scheme
'https'
>>> Target.parse("#^local")
Target(scheme=None, path='', fragment='^local')
>>> Target.parse("b/a%20b.md", decode=False).path
'b/a%20b.md'
```

#### scheme *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The URL scheme in lowercase, None for a path.

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The path, empty for a fragment of the holding file.

#### fragment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The fragment without its `#`, empty when absent.

#### *classmethod* parse(raw, decode=True)

Split a raw target into its scheme, its path and its fragment.

A target written as a Markdown link is percent-encoded, so it is decoded first. A bare path
written in a record is read as written, with `decode=False`.

### anagraphe_read._core.links.value_link(value)

Return the target of a value written as one link, or None.

### anagraphe_read._core.links.link_target(value)

Return the repository-relative file named by a frontmatter link, its anchor removed.

A frontmatter link names its file from the repository root, so the path is normalized but
never resolved against the folder of the file holding the link.

### Examples

```pycon
>>> link_target("[Lemma](notes/a%20b.md#^proof)"), link_target("notes/a.md")
('notes/a b.md', None)
```

The regions of a Markdown file, read from Merismos, the span library.

Merismos segments a text into typed regions with exact offsets, under its Obsidian syntax. Both
capabilities read the regions through this module, so that the constructs of a file are located
once and alike: the references read its link destinations, its code spans and its prose, and the
indexes read its fenced code blocks.

### anagraphe_read._core.regions.MARKDOWN_SOURCE *= 'markdown'*

The source type under which Merismos segments a Markdown file.

### anagraphe_read._core.regions.FRONTMATTER_KIND *= 'frontmatter'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.LINK_KIND *= 'link'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.DESTINATION_KIND *= 'link-destination'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.CODE_KIND *= 'inline-code'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.FENCED_KIND *= 'fenced-code'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.QUOTATION_KIND *= 'quotation'*

The kinds of Merismos read by Anagraphe.

### anagraphe_read._core.regions.NON_PROSE_KINDS *= ('frontmatter', 'fenced-code', 'indented-code', 'inline-code', 'display-math', 'inline-math', 'link')*

the metadata, the code, the
mathematics, and each link with its text and its destination.

* **Type:**
  The kinds of Merismos whose regions lie outside the prose

### anagraphe_read._core.regions.segmentation_of(text)

Return the segmentation of a Markdown text, cached since several readers share each file.

### *class* anagraphe_read._core.regions.MarkdownRegion(kind, start, text, link=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A region of a Markdown file read by the references: a link destination or a code span.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The kind of Merismos of the region.

#### start *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The offset of the content of the region in the file.

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

the destination, or the text between the backticks.

* **Type:**
  The content of the region

#### link *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The syntax of Merismos of the link holding a destination, `markdown` or `wiki`; None for a
code span.

### anagraphe_read._core.regions.markdown_regions(text)

Return the link destinations and the code spans of a Markdown text, in the order of the text.

Merismos segments the text, so a link inside a code block, a code span or mathematics is
found by no syntax. Merismos reads the frontmatter as one opaque region, so each of its lines
is scanned as a paragraph of its own, and a link written in a value of the frontmatter is
found as in the body. The result is cached, since three syntaxes read each file.

### Examples

```pycon
>>> [(region.text, region.link) for region in
...  markdown_regions("[a](a.md)\n```\n[x](x.md)\n```\n`b.md` $[[c]]$ [[d]]\n")]
[('a.md', 'markdown'), ('b.md', None), ('d', 'wiki')]
```

### anagraphe_read._core.regions.prose(text)

Return the prose of a Markdown text: the text with each region of `NON_PROSE_KINDS`
replaced by spaces, of the length of the text and with its line breaks.

Each offset of the prose is therefore the offset of the same character in the text.

### Examples

```pycon
>>> prose("---\nup: ^a\n---\nSee ^b, `^c`, $^d$ and [^e](f.md#^g).\n```\n^h\n```\n")
'   \n      \n   \nSee ^b,     ,      and              .\n   \n  \n   \n'
```

### *class* anagraphe_read._core.regions.FencedBlock(first, last, language, quoted=False, indented=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A fenced code block, by its lines counted from 0 in the text split at each newline.

#### first *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the opening fence.

#### last *: [int](https://docs.python.org/3/builtins/functions.html#int)*

its closing fence, or the last line of an unclosed block.

* **Type:**
  The last line of the block

#### language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The first word of the info string, empty when the fence names no language.

#### quoted *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the block lies inside a quotation, such as the body of a callout.

#### indented *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the opening fence is indented, as in the item of a list.

### anagraphe_read._core.regions.fenced_blocks(text)

Return the fenced code blocks of a Markdown text, in the order of the text.

### Examples

```pycon
>>> text = "Text.\n\n~~~base\nviews: []\n~~~\n> ```\n> x\n> ```\n"
>>> [(block.first, block.last, block.language, block.quoted) for block in fenced_blocks(text)]
[(2, 4, 'base', False), (5, 7, '', True)]
>>> [block.indented for block in fenced_blocks("- item\n\n  ```\n  x\n  ```\n")]
[True]
```

Repository-relative paths in POSIX form, and the patterns that select them.

### anagraphe_read._core.paths.normalize(path)

Return a repository-relative path with dot segments resolved, in POSIX form.

### Examples

```pycon
>>> from pathlib import PurePosixPath
>>> normalize(PurePosixPath("notes/./a/../b.md"))
'notes/b.md'
```

### anagraphe_read._core.paths.matches(rel, patterns)

Whether a repository-relative path matches one pattern, in `fnmatch` syntax.

A `*` crosses `/`, so `specs/*.yml` also selects the files of the subfolders of
`specs`.

### Examples

```pycon
>>> matches("specs/tables/items.yml", ["specs/*.yml"]), matches("notes/a.md", ["*.yml"])
(True, False)
```

The model of a reference: one target written in one file, in one syntax, located exactly.

A reference records the place of its target in the holding file, by line and column, so that a
check reports it there and a rewrite replaces exactly those characters. The conventions of the
repository then state which formats and which path styles the reference admits.

### anagraphe_read._references.model.MARKDOWN *= 'markdown'*

The names of the built-in syntaxes; a repository may declare further syntaxes by name.

### anagraphe_read._references.model.RECORD_PATH *= 'record-path'*

The syntax of the values of the fields that the schema of a record marks by `x-path`.

### anagraphe_read._references.model.BARE *= 'bare'*

The syntax of a bare path, read by a move in every text file.

### *class* anagraphe_read._references.model.StyleKind

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The starting point from which the path of a reference resolves.

#### RELATIVE *= 'relative'*

The folder of the file holding the reference.

#### ROOT *= 'root'*

The root of the repository, without a leading slash.

#### ABSOLUTE *= 'absolute'*

The root of the repository, with a leading slash.

#### SHORTEST *= 'shortest'*

The shortest end of a path naming one file of the repository, as Obsidian writes wikilinks.

#### BASE *= 'base'*

A declared folder of the repository, such as the root of a project or of a build.

#### DOCUMENT *= 'document'*

The folder of a LaTeX main document reaching the file, from which LaTeX compiles, or a
folder of its `\graphicspath` for a graphic.

### *class* anagraphe_read._references.model.Style(kind, folder='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One path style: its kind, and the folder of a style `base`.

### Examples

```pycon
>>> str(Style(StyleKind.RELATIVE)), str(Style(StyleKind.BASE, "projects/sample"))
('relative', 'base projects/sample')
```

#### kind *: StyleKind*

#### folder *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

### *class* anagraphe_read._references.model.Fragments

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The fragments that a reference may carry after `#`.

#### BLOCK *= 'block'*

Only a block anchor `#^name`, since the slug of a heading changes with its wording.

#### ANY *= 'any'*

Any fragment; only a block anchor is checked against its target.

### *class* anagraphe_read._references.model.Form

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The form of a field value holding a reference.

#### PATH *= 'path'*

`notes/a.md#^claim`.

* **Type:**
  A bare path, with an optional fragment

#### LINK *= 'link'*

`[Claim](notes/a.md#^claim)` or `[[notes/a#^claim]]`.

* **Type:**
  One link, Markdown or wikilink

### *class* anagraphe_read._references.model.Region

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The region of a file where a reference is written.

#### METADATA *= 'metadata'*

The span where the declared source of the file writes its metadata, such as a frontmatter.

#### CONTENT *= 'content'*

The rest of the file.

### *class* anagraphe_read._references.model.Reference(holder, line, column, raw, region=Region.CONTENT, format='markdown', encoded=True, exact=True, omit=(), styles=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One target written in one file, in one syntax.

#### holder *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative path of the file holding the reference, in POSIX form.

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the target, counted from 1.

#### column *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The column of the first character of the target, counted from 1.

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The target as written, percent-encoding included, without the alias of a wikilink.

#### region *: Region* *= 'content'*

#### format *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'markdown'*

The name of the syntax of the reference, such as `markdown` or `latex`.

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

Whether the target is percent-encoded, as a Markdown link is and a wikilink or a bare path is
not.

#### exact *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

Whether the characters at the line and the column spell the raw target exactly, so that a
rewrite may replace them. A value of a block scalar or holding an escape is not exact.

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The suffixes that the syntax may omit, such as `.md` for a wikilink or `.tex` for LaTeX.

#### styles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Style, ...]* *= ()*

The path styles that the schema of the holding record fixes for the field of the target, by
`x-path`; empty for the path styles of the conventions.

The syntaxes in which the pointers of a repository are written, declared as one registry.

A syntax finds the candidate pointers of one notation in the text of a file. Five syntaxes are
built in:

- `markdown`, the links and embeds `[text](path)`;
- `wikilink`, the links and embeds `[[path#^anchor|alias]]`, which may omit the suffix `.md`;
- `code`, a path written alone in a code span, such as `notes/a.md` between backticks;
- `latex`, the targets of `\input`, `\include`, `\subfile`, `\includegraphics`,
  `\includepdf`, `\lstinputlisting` and `\addbibresource`, which may omit their suffix;
- `record-path`, the string values of the fields that the schema of a record marks by `x-path`,
  in the frontmatter of a note or in a YAML, JSON or TOML document, each resolved under the path
  style that the mark names. The syntax reads the records whose binding key names a contract of the
  schema registry, and no file when the configuration declares no registry.

A repository declares further syntaxes by name under `references.syntaxes`: a `pattern` syntax
finds its targets by a regular expression with a group `target`, and a `keys` syntax reads the
values of keys of a YAML, JSON or TOML document. A built-in syntax may be redefined: its condition
`when`, the suffixes it may `omit`, whether a target naming no file is reported (`unresolved`),
and whether it is `enabled`.

The three syntaxes of Markdown read the regions of Merismos, the span library: the link
destinations and the code spans of a file, each with its exact offset. A link inside a code block,
a code span or mathematics is therefore an example, found by no syntax.

A candidate naming a file is a pointer. A candidate naming no file is reported as broken only when
its syntax reports unresolved targets, since a code span or a string of code may hold a path that is
an example, a command or no path at all.

### anagraphe_read._references.syntaxes.LINK_SYNTAXES *= {'markdown': 'markdown', 'wiki': 'wikilink'}*

The name of each link syntax of Merismos among the syntaxes of Anagraphe.

### anagraphe_read._references.syntaxes.SEGMENT *= '[\\\\w~@+%-](?:[\\\\w.~@+%-]\*[\\\\w~@+%-])?'*

segments of path characters, each closing on no period.

* **Type:**
  A path written alone

### anagraphe_read._references.syntaxes.BARE_PATH *= re.compile('(?<![\\\\w./~:%@+\\\\\\\\-])(?P<path>(?:\\\\.{1,2}/)\*[\\\\w~@+%-](?:[\\\\w.~@+%-]\*[\\\\w~@+%-])?(?:/[\\\\w~@+%-](?:[\\\\w.~@+%-]\*[\\\\w~@+%-])?)\*/?)(?P<fragment>#[\\\\w^%-]+)?')*

A bare path in any text, opening on no character of a path or of a URL, with an optional
fragment. Each segment closes on no period, so that a path closing a sentence leaves its period
out. The move rewrites these paths, and the mentions of a file report them.

### anagraphe_read._references.syntaxes.LATEX_COMMANDS *= '\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'*

The commands of LaTeX naming a file, capturing a target written without a macro.

### anagraphe_read._references.syntaxes.LATEX_SUFFIXES *= ('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib')*

The suffixes that a LaTeX command may omit.

### anagraphe_read._references.syntaxes.SYNTAX_KEYS *= frozenset({'comment', 'enabled', 'form', 'keys', 'omit', 'pattern', 'unresolved', 'when'})*

The keys of a syntax; a built-in syntax admits only the keys that redefine it.

### anagraphe_read._references.syntaxes.STRING_TAG *= 'tag:yaml.org,2002:str'*

The resolved tag of a YAML string scalar.

### anagraphe_read._references.syntaxes.RECORD_TYPES *= frozenset({'json', 'md', 'toml', 'yaml', 'yml'})*

a note, read through its frontmatter, and
a YAML, JSON or TOML document.

* **Type:**
  The types of the records whose fields `x-path` marks

### anagraphe_read._references.syntaxes.NOTE_SUFFIX *= '.md'*

The suffix of a note, whose fields are written in its frontmatter.

### *exception* anagraphe_read._references.syntaxes.ExtractionError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a file whose syntax prevents the extraction of its references.

### *class* anagraphe_read._references.syntaxes.Candidate(start, raw, exact=True, link=None, styles=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One candidate pointer: its offset, its raw target, and the syntax of a link held by a field.

#### start *: [int](https://docs.python.org/3/builtins/functions.html#int)*

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### exact *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### link *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The link syntax of a value of a field, `markdown` or `wikilink`, None for the syntax itself.

#### styles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Style, ...]* *= ()*

The path styles that the schema of the record fixes for the field, empty for the conventions.

### anagraphe_read._references.syntaxes.shaped(token)

Whether a token can be a path: it holds a slash, or names a file with a suffix.

A suffix names a format, so it holds a letter: a number such as `1.5`, which a drawing may
repeat millions of times, names no file.

### Examples

```pycon
>>> [shaped(token) for token in ("folder", "a.md", "folder/", "m/a.md", "data.h5")]
[False, True, True, True, True]
>>> [shaped(token) for token in ("1.5", "2.0.1", "1.5-2.5", "m/1.5")]
[False, False, False, True]
```

### anagraphe_read._references.syntaxes.blank(match)

Return spaces as long as a match, so that the columns of its line are kept.

### *class* anagraphe_read._references.syntaxes.Syntax(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

One notation of pointers: where it applies, and how it finds its candidates.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### condition *: Condition*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

The suffixes that a target may omit.

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether a target naming no file is reported, by default.

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether a target is percent-encoded.

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

#### find(text)

Yield the candidate pointers of a text, in the order of the text.

### *class* anagraphe_read._references.syntaxes.MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The links and embeds `[text](path)`, read from the link destinations of Merismos.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'markdown'*

#### condition *: Condition* *= Condition(patterns=(), types=frozenset({'md'}), filters=())*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### find(text)

### *class* anagraphe_read._references.syntaxes.WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The links and embeds `[[path#^anchor|alias]]`, read from the link destinations of Merismos.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'wikilink'*

#### condition *: Condition* *= Condition(patterns=(), types=frozenset({'md'}), filters=())*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('.md',)*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### find(text)

### *class* anagraphe_read._references.syntaxes.CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A path written alone in a code span, such as `notes/a.md` between backticks.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'code'*

#### condition *: Condition* *= Condition(patterns=(), types=frozenset({'md'}), filters=())*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### find(text)

### *class* anagraphe_read._references.syntaxes.PatternSyntax(name, condition, pattern, omit=(), reports_unresolved=True, encoded=False, comment=None, enabled=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Targets found by a regular expression with a group `target`, outside comments.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### condition *: Condition*

#### pattern *: [Pattern](https://docs.python.org/3/library/re.html#re.Pattern)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### comment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

A marker opening a comment to the end of its line, whose targets are not read.

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### find(text)

### *class* anagraphe_read._references.syntaxes.FieldSyntax(name, condition, keys, form=Form.PATH, omit=(), reports_unresolved=True, encoded=False, enabled=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The values of declared keys of a YAML, JSON or TOML document, at any depth.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### condition *: Condition*

#### keys *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

#### form *: Form* *= 'path'*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### find(text)

#### find_in(rel, text)

Yield the candidates of the declared keys of a document, read by the suffix of its file.

### anagraphe_read._references.syntaxes.locate(text, value, start, end, form=Form.PATH)

Yield the candidate of one value of a field, written between two offsets of a text, located at
the characters spelling its target; an empty value, and a value of the form `link` holding no
link, yield none.

### Examples

```pycon
>>> text = "source: 'notes/a.md'\n"
>>> list(locate(text, "notes/a.md", 8, 20))
[Candidate(start=9, raw='notes/a.md', exact=True, link=None, styles=())]
```

### *class* anagraphe_read._references.syntaxes.RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The string values of the fields that the schema of a record marks by `x-path`.

A record names its contract under the binding key at the top level of its fields, in the
frontmatter of a note or at the top level of a document. A value is a bare path, with an
optional fragment, and resolves under the styles of its mark instead of the path styles of the
conventions. A record that cannot be parsed, or names no contract of the registry, yields no
candidate, since the check of the targets reports it.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'record-path'*

#### condition *: Condition* *= Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=())*

#### omit *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### encoded *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

#### enabled *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

#### schemas *: SchemaPaths | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path fields of the contracts of the schema registry; None without a registry.

#### find(text)

#### find_in(rel, text)

Yield the candidates of the marked fields of a record, in the order of its text.

### anagraphe_read._references.syntaxes.BUILT_IN *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]* *= {'code': CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), 'latex': PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), 'markdown': MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), 'record-path': RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None), 'wikilink': WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True)}*

The built-in syntaxes, by name.

### *class* anagraphe_read._references.syntaxes.Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The enabled syntaxes of a repository, built-in and declared, in their order.

#### items *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Any](https://docs.python.org/3/library/typing.html#typing.Any), ...]* *= (MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None))*

#### metadata *: [Callable](https://docs.python.org/3/library/typing.html#typing.Callable)[[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### covering(rel)

Return the enabled syntaxes whose condition holds for a file, a syntax of the records
only with a schema registry.

#### schema_problems()

Return the invalid marks `x-path` of the schemas that an enabled syntax of the records
reads, every contract of its registry read.

#### names()

Return the names of every syntax, enabled or not.

#### strict()

Return the names of the syntaxes reporting a target that names no file, by default.

### anagraphe_read._references.syntaxes.parse_syntaxes(value, field_name, metadata=None, schemas=None)

Parse the syntaxes: redefinitions of the built-in ones, and new ones by name.

`schemas` reads the path fields of the contracts of the schema registry, for the syntax
`record-path`, which reads no file without them.

### *class* anagraphe_read._references.syntaxes.Found(reference, syntax, reports_unresolved)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One reference, the syntax that found it, and whether that syntax reports it by default.

#### reference *: Reference*

#### syntax *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### reports_unresolved *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

### anagraphe_read._references.syntaxes.references_of(rel, text, syntaxes, regions)

Yield the references of a file found by its syntaxes, each in its region.

A value of a field written as a link takes the syntax of the link, for its convention and its
encoding, and the strictness of its field.

Conventions of the references: the syntaxes, the path styles and the strictness admitted in a file.

A convention admits a set of syntaxes (`format`), such as `markdown`, `wikilink`, `code` or a
declared syntax, and a set of path styles (`path`): `relative`, `root`, `absolute`,
`shortest`, `document` for LaTeX, or a declared `base` folder. It also names the syntaxes
whose targets naming no file are reported (`strict`). The repository declares a list of rules
under `references.conventions`. Each rule holds a condition on the path, the type, the metadata or
the region of a pointer, and sets one or more of these keys.

The rules cascade: the built-in rules come first, then each declared rule in its order, and each
matching rule overrides the keys that it sets. The built-in rules admit every syntax, the style
`relative` in the content of a file and the style `root` in its metadata, both styles for a
backticked path, the styles `document` and `relative` for LaTeX, and leave the strictness to
each syntax. A condition may also name the syntaxes of the pointers to which its rule applies. A
rule governs the syntax `record-path` only when its condition names it, since the schema of a
record, not the conventions of the files, fixes the meaning of its fields.

### Examples

```pycon
>>> rules = parse_conventions([
...     {"format": "markdown"},
...     {"when": {"paths": ["projects/sample/"]}, "path": {"base": "projects/sample"}},
...     {"when": {"types": ["yml"]}, "format": ["markdown", "wikilink"]},
... ], "conventions", ("markdown", "wikilink", "code"))
>>> conventions = Conventions(rules)
>>> [str(style) for style in conventions.of("projects/sample/a.md", Region.CONTENT).styles]
['base projects/sample']
>>> conventions.of("notes/a.md", Region.CONTENT).formats
('markdown',)
>>> [str(style) for style in conventions.of("notes/a.md", Region.METADATA).styles]
['root']
```

### anagraphe_read._references.conventions.RULE_KEYS *= frozenset({'format', 'path', 'strict', 'when'})*

The keys of a rule, and of its condition.

### *class* anagraphe_read._references.conventions.Convention(formats=None, styles=(Style(kind=StyleKind.RELATIVE, folder=''),), strict=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The syntaxes, the path styles and the strictness admitted for one reference.

#### formats *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The admitted syntaxes, None for every syntax.

#### styles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Style, ...]* *= (Style(kind=StyleKind.RELATIVE, folder=''),)*

#### strict *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The syntaxes whose targets naming no file are reported, None for the default of each syntax.

#### admits(syntax)

Whether the convention admits a syntax.

#### describe()

Return the admitted path styles, in words.

### *class* anagraphe_read._references.conventions.ConventionRule(condition=Condition(patterns=(), types=frozenset({}), filters=()), regions=frozenset({}), syntaxes=frozenset({}), formats=None, styles=None, strict=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A condition, and the keys that it sets, None for a key that it leaves.

#### condition *: Condition* *= Condition(patterns=(), types=frozenset({}), filters=())*

#### regions *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[Region]* *= frozenset({})*

#### syntaxes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The syntaxes of the pointers to which the rule applies, empty for every syntax but
`record-path`, which a rule governs only by naming it.

#### formats *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### styles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Style, ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### strict *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### holds(rel, region, syntax, metadata)

Whether a reference of a file, in a region and a syntax, meets the condition of the rule.

### Examples

```pycon
>>> ConventionRule().holds("a.md", Region.CONTENT, "markdown", None)
True
>>> ConventionRule().holds("a.yml", Region.CONTENT, "record-path", None)
False
```

### anagraphe_read._references.conventions.BUILT_IN *= (ConventionRule(condition=Condition(patterns=(), types=frozenset({}), filters=()), regions=frozenset({}), syntaxes=frozenset({}), formats=None, styles=(Style(kind=StyleKind.RELATIVE, folder=''),), strict=None), ConventionRule(condition=Condition(patterns=(), types=frozenset({}), filters=()), regions=frozenset({Region.METADATA}), syntaxes=frozenset({}), formats=None, styles=(Style(kind=StyleKind.ROOT, folder=''),), strict=None), ConventionRule(condition=Condition(patterns=(), types=frozenset({}), filters=()), regions=frozenset({}), syntaxes=frozenset({'code'}), formats=None, styles=(Style(kind=StyleKind.RELATIVE, folder=''), Style(kind=StyleKind.ROOT, folder='')), strict=None), ConventionRule(condition=Condition(patterns=(), types=frozenset({}), filters=()), regions=frozenset({}), syntaxes=frozenset({'latex'}), formats=None, styles=(Style(kind=StyleKind.DOCUMENT, folder=''), Style(kind=StyleKind.RELATIVE, folder='')), strict=None))*

The built-in rules, before every declared rule. A backticked path is customarily written from
its file or from the root, so both styles are admitted for it. LaTeX resolves a path from the
folder of its main document, which is the folder of the file itself in a main document.

### *class* anagraphe_read._references.conventions.Conventions(rules=(), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The cascade of the rules of a repository.

#### rules *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[ConventionRule, ...]* *= ()*

#### metadata *: [Callable](https://docs.python.org/3/library/typing.html#typing.Callable)[[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### of(rel, region, syntax='')

Return the convention of a reference of a file, written in a region and a syntax.

#### of_reference(reference, syntax)

Return the convention of a reference found by a syntax, its path styles replaced by the
styles that the schema of its record fixes, when it fixes some.

#### bases()

Return the folders of the styles `base` that a rule declares.

### anagraphe_read._references.conventions.parse_style(value, field_name)

Parse one path style: a style name, or a mapping `{base: folder}`.

### Examples

```pycon
>>> str(parse_style("root", "path")), str(parse_style({"base": "/docs/"}, "path"))
('root', 'base docs')
```

### anagraphe_read._references.conventions.parse_conventions(value, field_name, names)

Parse the list of rules, the names of the declared syntaxes checking `format` and `strict`.

Resolution of the path of a reference, under every path style.

A path is resolved under each style: from the folder of its file (`relative`), from the root
without a leading slash (`root`) or with one (`absolute`), from each declared base folder
(`base`), as the end of the path of one file (`shortest`), and for LaTeX from the folder of each
main document compiling the file (`document`). The check then compares the styles
that name a file with the styles admitted by the convention of the reference: a path naming no file
under any style is `broken`, and a path naming a file only under a style left unadmitted breaks the
convention. A target may omit the suffixes that its syntax declares, such as `.md` for a wikilink
or `.tex` for LaTeX.

### anagraphe_read._references.resolution.NOTE_SUFFIX *= '.md'*

The suffix that a wikilink may omit.

### *class* anagraphe_read._references.resolution.Resolution(resolved=<factory>, outside=None, ambiguous=(), unevaluated=False, tried=(), sought=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The file named by the path of a reference under each style that names one.

#### resolved *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[Style, [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

The cited file under each resolving style, in the order of the styles tried.

#### outside *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

A file named from the folder of the holding file but lying outside the repository.

#### ambiguous *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), ...]* *= ()*

The files named by the end of the path when it names several of them.

#### unevaluated *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether a LaTeX graphic is searched through a folder that the reader cannot locate, so
that a graphic naming no file is not known to be missing.

#### tried *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Style, ...]* *= ()*

The styles under which the path was sought, in the order of the styles tried.

#### sought *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The repository-relative paths sought under these styles, before the completion by an
omitted suffix, each named once; a path leaving the repository and an end of a path are not
listed.

#### *property* cited *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the cited file, under the first resolving style.

#### under(styles)

Return the file named under the first of the given styles that resolves, or None.

### *class* anagraphe_read._references.resolution.FileIndex(files)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The files of a repository, by path and by the ends of their paths.

### Examples

```pycon
>>> index = FileIndex(["notes/a.md", "old/notes/a.md", "b.md"])
>>> index.ending("b"), index.ending("notes/a"), index.ending("old/notes/a")
(('b.md',), ('notes/a.md', 'old/notes/a.md'), ('old/notes/a.md',))
```

#### ending(path)

Return the files whose path ends with a path, the suffix `.md` of a note optional.

### *class* anagraphe_read._references.resolution.Resolver(root, bases=(), index=None, documents=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Resolve the paths of the references of one repository, under every path style.

The root is resolved once, since a root reached through a symbolic link would otherwise
contain none of the resolved paths. Without a file index, the style `shortest` names no file.
The main documents of LaTeX are read from the files of the repository on the first LaTeX
reference, unless they are given.

#### latex_documents()

Return the main documents of LaTeX, read from the repository on the first call.

#### resolve(reference, target, admitted=())

Return the files named by the path of a target, which carries no scheme.

The style `shortest` is tried for a wikilink, and for another format only when the
convention admits it, since a Markdown viewer resolves no end of a path. A target holding
only a fragment names its own file. A path opening on `../` resolves
only from the folder of its file. A path opening on `./` resolves from the root without
that prefix. Each admitted style `base` is tried besides the declared base folders, since
the schema of a record may name a folder of its own.

### Examples

```pycon
>>> import tempfile
>>> root = Path(tempfile.mkdtemp()).resolve()
>>> for rel in ("a/note.md", "b/target.md"):
...     (root / rel).parent.mkdir(parents=True, exist_ok=True)
...     _ = (root / rel).write_text("")
>>> resolver = Resolver(root, index=FileIndex(["a/note.md", "b/target.md"]))
>>> def styles(raw, fmt="markdown", omit=()):
...     reference = Reference("a/note.md", 1, 1, raw, format=fmt, omit=omit)
...     return [str(style) for style in resolver.resolve(reference, Target.parse(raw)).resolved]
>>> styles("../b/target.md"), styles("b/target.md"), styles("/b/target.md")
(['relative'], ['root'], ['absolute'])
>>> styles("target", "wikilink", (".md",))
['shortest']
>>> reference = Reference("a/note.md", 1, 1, "gone.md")
>>> [str(style) for style in resolver.resolve(reference, Target.parse("gone.md")).tried]
['relative', 'root']
>>> resolver.resolve(reference, Target.parse("gone.md")).sought
('a/gone.md', 'gone.md')
```

The section `references` of `anagraphe.yml`, as the read side reads it.

The read side parses the part of the section that finds and resolves the pointers of a file: the
files left unread, the URL schemes resolved outside the repository, the syntaxes, and the
conventions. The syntax `record-path` reads the fields that the schemas of the record contracts
mark by `x-path`, through the schema registry of the records that another section declares. The command line of Anagraphe parses the rest of the section, which only its check
reads: the fragments, the unlinkable files and the ignored kinds.

### anagraphe_read._references.configuration.SECTION_KEYS *= frozenset({'build_products', 'conventions', 'exclude', 'fragments', 'ignore', 'schemes', 'syntaxes', 'unlinkable'})*

The keys of the section `references`.

### anagraphe_read._references.configuration.RETIRED_KEYS *= {'markdown': 'the files of a syntax under syntaxes.markdown.when, such as {types: [md, yml]}', 'records': 'a syntax of keys under syntaxes, such as {tables: {when: {...}, keys: [source]}}'}*

The retired keys of the section, each with the declaration that replaces it.

### anagraphe_read._references.configuration.DEFAULT_SCHEMES *= frozenset({'http', 'https', 'mailto'})*

The URL schemes resolved outside the repository when the section declares none.

### *class* anagraphe_read._references.configuration.ReadReferences(exemptions=Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({})), schemes=frozenset({'http', 'https', 'mailto'}), syntaxes=Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None), conventions=Conventions(rules=(), metadata=None), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The part of the section `references` that finds and resolves the pointers of a file.

#### exemptions *: Exemptions* *= Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({}))*

#### schemes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({'http', 'https', 'mailto'})*

The URL schemes resolved outside the repository, in lowercase.

#### syntaxes *: Syntaxes* *= Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None)*

#### conventions *: Conventions* *= Conventions(rules=(), metadata=None)*

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from its declared source.

### anagraphe_read._references.configuration.parse_read_section(root, raw, shared, metadata=None, field='references', records=None)

Validate the keys of the section `references`, and resolve its read side.

`records` names the schema registry of the records and their binding key, through which the
syntax `record-path` finds the fields marked by `x-path`; without it, the syntax reads no
file.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section holds a retired or an unknown key, or an invalid syntax, convention,
      scheme or exclusion.

The pointers of one file: each target that a syntax finds there, resolved to the file it names.

A candidate that names a file is a pointer. A candidate that names no file is a pointer only when
its syntax reports unresolved targets for that file, as `anagraphe refs check` decides, since a
code span or a string of code may hold a path that is an example or a command.

The mentions of a file are wider: every candidate of a syntax, whether or not it names a file,
and every bare path, each with the paths of the repository that it may name, as a move reads
them. A check that a text no longer names a path reads the mentions.

### *class* anagraphe_read._references.pointers.Pointer(source, line, column, raw, syntax, region, target, named=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One target written in a file, and the file of the repository that it names.

#### source *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative POSIX path of the file holding the pointer.

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the target, counted from 1.

#### column *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The column of the first character of the target, counted from 1, in code points.

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The target as written.

#### syntax *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The syntax that found it, either `markdown`, `wikilink`, `code`, `latex`, or a syntax
declared under `references.syntaxes`.

#### region *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`metadata` when the target lies where the source of the file writes its metadata, such as a
frontmatter, `content` otherwise.

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The repository-relative POSIX path of the file named, without fragment; None when the target
names no file of the repository, carries a URL scheme, or lies outside it.

#### named *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The repository-relative POSIX path that the target names under the conventions of the
repository, whether or not a file lies there. For an existing file, it equals `target`.
Otherwise, it is the path read under the first admitted style that applies, such as the path
from the folder of the citing file for a relative link, normalized, or the path from the root
for a root link. None for a URL, a path that leaves the repository, or a shortest-path link,
such as a wikilink, that names no existing file.

### *class* anagraphe_read._references.pointers.Mention(source, line, column, raw, syntax, region, target, readings)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One path written in a file, in a syntax or bare, and the paths of the repository that it
may name.

A mention is any target that a syntax finds, whether or not a file lies there and whatever the
strictness of the syntax, or a bare path of any text file, as `anagraphe move` rewrites it.

#### source *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative POSIX path of the file holding the mention.

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the mention, counted from 1.

#### column *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The column of the first character of the mention, counted from 1, in code points.

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The mention as written, with its fragment.

#### syntax *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The syntax that found it, as for [`Pointer`](read-interface.md#anagraphe_read.Pointer), or `bare` for a bare path.

#### region *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`metadata` or `content`, as for [`Pointer`](read-interface.md#anagraphe_read.Pointer).

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The repository-relative POSIX path of the file or the folder named, when one exists.

#### readings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

the target alone when it
exists; otherwise every reading that a move tries, from the folder of the file, from the root,
from each base folder and from each folder searched by LaTeX, without repetition. Empty for a
mention whose every reading leaves the repository.

* **Type:**
  The repository-relative POSIX paths that the mention may name

### *class* anagraphe_read._references.pointers.PointerReader(root, section)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Find and resolve the pointers of the files of one repository, the file index built once.

#### pointers(rel)

Return the pointers of one repository-relative file, in the order of its syntaxes.

A file that cannot be read, or that a syntax of keys cannot parse, holds no pointer of
that syntax.

#### mentions(rel)

Return the mentions of one repository-relative file, in the order of their positions.

The syntaxes are those covering the file, and the Markdown links and wikilinks in every
text file, as a move reads them; a bare path then counts where no syntax took its span, so
each written path is one mention. A file that cannot be read holds no mention, and a syntax
that cannot parse the file finds none there.

Issues located in the files of a repository, and the report of one check, shared by every subpackage.

An issue names its file, its kind and, through its locus and its discriminator, the place of its
defect inside the file. These three values form the identity of the issue in a findings log, so
none of them depends on the line or on the wording of the detail. The locus takes one of three
forms: the empty locus for the whole file, a JSON Pointer for a key of the metadata, or a typed
locus such as `link:<target as written>`.

### *class* anagraphe_read._core.issues.IssueKind(kind, description, blocking=True, note=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One kind of issue that a section can report, with its description and default level.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### blocking *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

Whether an issue of the kind gates a commit by default.

#### note *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether a non-blocking issue of the kind is a note, which records a fact for the gate to
weigh, rather than a warning.

#### *property* level *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`error`, `warning` or `note`.

* **Type:**
  Return the level of the kind

### *class* anagraphe_read._core.issues.Issue(rel, line, kind, detail, blocking=True, locus='', discriminator='', note=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One issue of a file, at its line when it has one, and placed inside the file by its locus.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The line of the defect; None for an issue of the whole file or of a key of the metadata,
which the text report prints at line 1.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### blocking *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

Whether the issue gates a commit. A non-blocking issue is reported as a warning, or as a note
when `note` is set.

#### locus *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

The place of the defect inside the file; empty for the whole file.

#### discriminator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

The offending content separating two issues of one kind at one locus; empty when the locus
suffices. It derives from the issue alone, never from its line.

#### note *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether a non-blocking issue is a note rather than a warning.

#### *property* level *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`error`, `warning` or `note`.

* **Type:**
  Return the level of the issue

#### format()

Return the line printed for the issue: `path:line: [warning: |note: ]kind: detail`.

### Examples

```pycon
>>> Issue("a.md", 3, "broken", "b.md: names no file", blocking=False).format()
'a.md:3: warning: broken: b.md: names no file'
>>> Issue("a.md", None, "stale-block", "a block differs").format()
'a.md:1: stale-block: a block differs'
>>> Issue("a.md", None, "unverified-target", "x", blocking=False, note=True).format()
'a.md:1: note: unverified-target: x'
```

### anagraphe_read._core.issues.level(blocking, note=False)

Return the level of an issue: `error` when it blocks, else `note` or `warning`.

### Examples

```pycon
>>> level(True), level(False), level(False, note=True)
('error', 'warning', 'note')
```

### anagraphe_read._core.issues.pointer(\*keys)

Return the JSON Pointer of a key path, escaping `~` and then `/` in each key.

### Examples

```pycon
>>> pointer("groups")
'/groups'
>>> pointer("a/b", "c~d", 0)
'/a~1b/c~0d/0'
```

### anagraphe_read._core.issues.link(target)

Return the locus of a pointer, written as its file writes the target.

### Examples

```pycon
>>> link("../notes/a.md#^claim")
'link:../notes/a.md#^claim'
```

### anagraphe_read._core.issues.distinct(issues)

Return the issues in their order, each identity once: its file, kind, locus and
discriminator.

### Examples

```pycon
>>> [issue.line for issue in distinct([Issue("a", 1, "k", "x"), Issue("a", 2, "k", "y")])]
[1]
```

### *class* anagraphe_read._core.issues.Report(processed, issues)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of one check: the files it processed and the issues it found.

#### processed *: [int](https://docs.python.org/3/builtins/functions.html#int)*

#### issues *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Issue, ...]*

#### *property* blocking_count *: [int](https://docs.python.org/3/builtins/functions.html#int)*

Return the number of issues that fail the command.

#### *property* warning_count *: [int](https://docs.python.org/3/builtins/functions.html#int)*

the non-blocking issues that are not notes.

* **Type:**
  Return the number of [warnings](command-line.md#anagraphe.indexes.configuration.IndexConfig.warnings)

#### *property* note_count *: [int](https://docs.python.org/3/builtins/functions.html#int)*

Return the number of notes.

#### kinds()

Return the number of issues of each kind, in the order of their first report.

Access to the files of a repository: the walk of its tree, the selection of the targets of a
command, and cached reads.

The read side walks the records through this module, and the checks of the command line select
and read their files through it. The command line of Anagraphe writes its files atomically itself.

### *exception* anagraphe_read._core.files.TargetError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a target of a command that names no file to process.

### anagraphe_read._core.files.walk(root, start, exemptions)

Yield the repository-relative paths of the files below a folder, in sorted order.

An excluded folder, a hidden one included, is pruned before its files are listed, so a large
excluded tree, such as `.git`, costs nothing.

### anagraphe_read._core.files.select(root, paths, exemptions, accepts, strict=True)

Resolve the targets of a command to the distinct files that it reads.

Each target is a file or a folder, relative to the root or absolute. Without a target, the
whole repository is read. A named target that does not exist, that lies outside the root, or,
when `strict`, that holds no file read by the command, raises a `TargetError`.

### anagraphe_read._core.files.TEXT_LIMIT *= 2000000*

The size above which a file is not read as text, so that a data file is never scanned.

### anagraphe_read._core.files.is_text(path, limit=2000000)

Whether a file holds text: UTF-8 without a null byte, below a size limit.

### *class* anagraphe_read._core.files.TextCache

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read each file of a repository once, and return its text to every later reader.

An undecodable byte is replaced, so a binary file cited by a link is read without failing.

Block anchors: the caret tokens `^name` closing a line, cited by a fragment `#^name`.

### anagraphe_read._core.anchors.BLOCK_ANCHOR *= re.compile('(?:^|\\\\s)\\\\^([A-Za-z0-9][A-Za-z0-9_-]\*)\\\\s\*$', re.MULTILINE)*

A block anchor closing a line, after a space or a line break, with its name as its group. The
name is a unit identifier, so its characters are those of the pattern `unit-id` of the
resource of the addressing.

### anagraphe_read._core.anchors.has_block_anchor(text, name)

Whether a line of a text closes on the block anchor of a name, after a space or a line break.

### Examples

```pycon
>>> has_block_anchor("A claim. ^claim\n", "claim"), has_block_anchor("| a |\n^table", "table")
(True, True)
>>> has_block_anchor("A claim ^claim-long", "claim"), has_block_anchor("x^claim", "claim")
(False, False)
```

### anagraphe_read._core.anchors.block_anchors(text)

Return the name of each block anchor of a text, in its order, a repeated name repeated.

### Examples

```pycon
>>> block_anchors("A claim. ^claim\n| a |\n^table\nAgain. ^claim\nx^not\n")
['claim', 'table', 'claim']
```

The reading of a JSON text under RFC 8259.

The module `json` of Python also reads the constants `NaN`, `Infinity` and `-Infinity`,
which RFC 8259 excludes and `JSON.parse` rejects. Every JSON read of Anagraphe goes through
`load_json()`, so the Python and TypeScript read sides read the same texts as JSON.

### anagraphe_read._core.json_text.load_json(text)

Return the value of a JSON text.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the text is not JSON under RFC 8259, including a text holding `NaN` or `Infinity`.

### Examples

```pycon
>>> load_json('{"a": [1, 2.5]}')
{'a': [1, 2.5]}
>>> load_json('{"a": NaN}')
Traceback (most recent call last):
...
ValueError: the constant NaN is not JSON under RFC 8259
```

The schemas of the record contracts of a repository, read through the schema registry of Kleisis.

A record names its contract under its binding key, `_schema` by default. The schema registry maps
each contract to its schema file under `schemas`, and each absolute `$id` to its file under
`resources`. The capabilities read the keywords of these schemas, such as `x-binds` or
`x-identifier`, through one walk.

The walk visits each node of a schema with the key path of the values that the node describes. The
path grows through three keywords: `properties`, whose names form its steps, `items`, whose
step names every item of an array, and `additionalProperties`, whose step names every value of a
mapping under a key that `properties` does not declare. The walk also enters the subschemas of
`allOf`, `anyOf` and `oneOf`, which describe the same value as their schema, and every
`$ref`. A `$ref` names a fragment of the same file, an absolute `$id` of the registry when it
opens on a URI scheme, a path from the root of the repository when it opens on `/`, or a path
relative to the referring file. Under any other applicator, such as `not` or `patternProperties`,
a node describes no value of a single key path, so the walk visits it without a path.

### anagraphe_read._core.schemas.COMPOSITIONS *= ('allOf', 'anyOf', 'oneOf')*

The keywords whose subschemas describe the same value as their schema.

### anagraphe_read._core.schemas.CONDITIONAL *= frozenset({'anyOf', 'oneOf'})*

The compositions whose subschemas describe the value only when it matches them.

### anagraphe_read._core.schemas.APPLICATORS *= ('items', 'prefixItems', 'contains', 'additionalProperties', 'patternProperties', 'propertyNames', 'unevaluatedProperties', 'unevaluatedItems', 'dependentSchemas', 'if', 'then', 'else', 'not')*

The applicators other than `properties` and the compositions, in the order of the walk. The
walk extends the key path through `items` and `additionalProperties`, and through no other.

### anagraphe_read._core.schemas.SCHEME *= re.compile('^[A-Za-z][A-Za-z0-9+.-]\*:')*

A URI scheme, which makes a reference an absolute `$id`.

### anagraphe_read._core.schemas.DEFAULT_BINDING *= '_schema'*

The key of a record naming its contract, as the schema registry of Kleisis writes it by default.

### anagraphe_read._core.schemas.RECORD_KEYS *= frozenset({'binding', 'registry'})*

The keys of the declaration of records in a section of `anagraphe.yml`.

### anagraphe_read._core.schemas.UNRESOLVED_REFERENCE *= 'unresolved-schema-reference'*

A `$ref` naming no readable schema node inside the repository.

### anagraphe_read._core.schemas.UNREADABLE_SCHEMA *= 'unreadable-schema'*

A schema named by the registry that cannot be read, which leaves its records unanalyzed.

### anagraphe_read._core.schemas.parse_document(rel, text)

Parse a document as JSON for a suffix `.json`, as TOML for a suffix `.toml`, and as YAML
otherwise.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the document does not parse; a YAML error is converted.

### *class* anagraphe_read._core.schemas.RecordSchemas(registry, binding='_schema')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The schema registry of the records, and the key of a record naming its contract.

#### registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '_schema'*

### anagraphe_read._core.schemas.parse_records(root, value, field_name, further=frozenset({}))

Parse the declaration of records of a section, None when the section declares none.

`further` names the keys that the section admits beside the shared ones, and parses itself.

### *class* anagraphe_read._core.schemas.Property(name)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The step from a mapping to the value of one of its keys.

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### *class* anagraphe_read._core.schemas.Items(start=0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The step from an array to each of its items, from the position `start` on.

#### start *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 0*

### *class* anagraphe_read._core.schemas.Values(declared=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The step from a mapping to each value under a key outside `declared`.

#### declared *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

### anagraphe_read._core.schemas.Step *= anagraphe_read._core.schemas.Property | anagraphe_read._core.schemas.Items | anagraphe_read._core.schemas.Values*

One step of a key path.

### anagraphe_read._core.schemas.values_at(data, path)

Yield the keys and the value of each value of a document at a key path.

### Examples

```pycon
>>> data = {"ideas": [{"id": "a"}, {"id": "b"}], "other": 1}
>>> list(values_at(data, (Property("ideas"), Items(), Property("id"))))
[(('ideas', 0, 'id'), 'a'), (('ideas', 1, 'id'), 'b')]
>>> list(values_at({"id": 1, "x": 2, "y": 3}, (Values(frozenset({"id"})),)))
[(('x',), 2), (('y',), 3)]
```

### *class* anagraphe_read._core.schemas.SchemaNode(value, rel, at, path, under=None, conditional=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A node of a schema, with the values of a record that it describes.

#### value *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative path of the schema file.

#### at *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The JSON Pointer of the node in its file.

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Property | Items | Values, ...] | [None](https://docs.python.org/3/builtins/constants.html#None)*

The key path of the values that the node describes; None under an applicator through which
the walk extends no path, such as `not`.

#### under *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The innermost applicator crossed on the way to the node, other than `properties` and the
compositions; None when the walk crossed none.

#### conditional *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the walk crossed `anyOf` or `oneOf` since the last step of the path, so that the
node describes only the values that match its branch.

### *class* anagraphe_read._core.schemas.SchemaProblem(kind, rel, pointer, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A defect of a schema met by a walk: its kind, its file and its node.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative path of the schema file.

#### pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The JSON Pointer of the offending node in the file; empty for the whole file.

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### *class* anagraphe_read._core.schemas.SchemaReader(root, registry)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the schemas of the contracts of a registry, each file once.

The reader records the references that name no readable node, and the schemas of the registry
that cannot be read, under `problems`. Without a registry, the reader holds no contract,
and resolves only the references by a path of the repository.

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

#### problems *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[SchemaProblem]*

#### contracts()

Return the contracts of the registry, in sorted order.

#### root_of(contract)

Return the root node of the schema of a contract, None when the registry holds no such
contract, or after recording that its schema cannot be read.

#### document(rel)

Return a parsed schema file inside the repository, None when it cannot be read.

#### walk(start, opaque=frozenset({}))

Yield every node reached from a node, the node itself first.

A `$ref` whose address, the part before `#`, lies in `opaque` is not followed, so that a
capability recognizes a definition by its URI without reading its file. A recursive schema
stops where it re-enters a node.

#### resolve(reference, rel, at)

Return the node named by a `$ref`, its file and its pointer, None after recording why
the reference names no readable node of the repository.

The schemas that the package publishes as data, and the patterns of the string definitions of the
resource `addressing.v1`.

The core reads them so that a primitive of the core, such as the block anchor of
`anagraphe_read._core.anchors`, derives its syntax from the resource instead of repeating it.
The subpackage `anagraphe_read._targets` names the resource and its contracts in
`anagraphe_read._targets.resource`. The package data holds every schema that Anagraphe
publishes, the contract `anagraphe:migration-plan@1` of the command line included, since Kleisis
reads the owned schemas of the repository from one folder.

### anagraphe_read._core.published.ADDRESSING_FILE *= 'addressing.v1.schema.yml'*

The package file of the resource of the addressing.

### anagraphe_read._core.published.schema(name)

Return a schema of the package data, parsed once.

### Examples

```pycon
>>> schema(ADDRESSING_FILE)["$id"].endswith("addressing.v1.schema.yml")
True
```

### anagraphe_read._core.published.source(definition)

Return the pattern of a string definition of the resource, as the resource writes it.

### anagraphe_read._core.published.pattern(definition)

Return the pattern of a string definition of the resource: the identifiers `repository-id`,
`record-id` and `unit-id`, the entry `contract-entry` of `x-target-contract`, and the
path `property-path` of `x-identifier`.

### Examples

```pycon
>>> bool(pattern("record-id").fullmatch("study.topic.example-item"))
True
>>> bool(pattern("unit-id").fullmatch("rate.max"))
False
>>> bool(pattern("contract-entry").fullmatch("lab:example@17"))
True
```

### anagraphe_read._core.published.body(definition)

Return the pattern of a string definition without its opening and closing anchors, so that
another pattern can read the identifier inside a line.

### Examples

```pycon
>>> body("unit-id")
'[A-Za-z0-9][A-Za-z0-9_-]*'
```

### anagraphe_read._core.published.matches(definition, value)

Whether a value is a string that the pattern of a string definition admits whole.

The Git adapter of Anagraphe: the files committed in `HEAD`, for the indexes introduced after
the last commit; the files that Git ignores without tracking them, for the exclusions; and the
gitlinks of the index, the addresses of the submodules, the default remote and the ignored state of
one path, for the record resolver; and the remote `origin` of a root, for its identity.

### *class* anagraphe_read._core.git_state.IgnoredPaths(every, local)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The paths that Git ignores without tracking them, each folder with a final `/`.

#### every *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

Every ignored path, by the rules of the `.gitignore` files and of `.git/info/exclude`.

#### local *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

a rule of the clone alone,
in `.git/info/exclude`, ignores each of them.

* **Type:**
  The ignored paths that no rule of a `.gitignore` file covers

### anagraphe_read._core.git_state.ignored_untracked(root)

Return the paths below `root` that Git ignores and does not track, relative to `root`.

The rules are those of every `.gitignore` file and of `.git/info/exclude`. The global
excludes file of the machine is left out, so that two clones of one commit agree. A folder
ignored with all it holds is listed once, with a final `/`. A tracked file is never listed,
whatever rule it matches. Git reads the index named by `GIT_INDEX_FILE` when it sets it for a
hook; a relative value is resolved against the current folder, where Git set it.

* **Returns:**
  The ignored paths, or None when `root` lies in no Git work tree, or Git cannot run.
* **Return type:**
  IgnoredPaths | None

### *class* anagraphe_read._core.git_state.Gitlink(path, commit)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A submodule recorded in the index: its path relative to the root, and its commit.

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### anagraphe_read._core.git_state.GITLINK_MODE *= '160000'*

The mode of a gitlink in the index.

### anagraphe_read._core.git_state.gitlinks(root)

Return the gitlinks of the index of the repository at `root`, sorted by path.

The index holds the state that the next commit records, so a submodule moved by
`git add` and not yet committed selects its new commit. Git reads the index named by
`GIT_INDEX_FILE` when it sets it for a hook.

* **Returns:**
  The gitlinks, or None when `root` lies in no Git work tree, or Git cannot run.
* **Return type:**
  [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple) of Gitlink | None

### anagraphe_read._core.git_state.is_ignored(root, rel)

Whether Git ignores the path `rel` below `root`, whether or not the file exists.

A tracked path is never ignored. The rules are those of the `.gitignore` files and of
`.git/info/exclude`; the global excludes file of the machine is left out.

* **Returns:**
  Whether the path is ignored, or None when `root` lies in no Git work tree, or Git
  cannot run.
* **Return type:**
  [bool](https://docs.python.org/3/builtins/functions.html#bool) | None

### anagraphe_read._core.git_state.submodule_urls(root)

Return the address of each submodule that `.gitmodules` declares, keyed by its path.

An address may be relative to the remote of the root, such as `../notes.git`. A root without
`.gitmodules`, or outside a Git work tree, declares none.

### anagraphe_read._core.git_state.default_remote_url(root)

Return the address of the default remote of the root, against which Git resolves a relative
submodule address: the remote of the current branch, else `origin`.

### anagraphe_read._core.git_state.origin_url(root)

Return the address of the remote `origin` of the repository whose work tree has its top
at `root`.

* **Returns:**
  The address, or None when `root` is not the top of a Git work tree, declares no remote
  `origin`, or Git cannot run.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str) | None

### anagraphe_read._core.git_state.REPOSITORY_VARIABLES *= ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_COMMON_DIR', 'GIT_NAMESPACE', 'GIT_PREFIX')*

The variables through which Git locates a repository, set by Git for a hook, which a command run
in another repository must not inherit.

### anagraphe_read._core.git_state.isolated_environment()

Return the environment of a Git command run in another repository than the one that runs
the hook: the variables locating a repository removed, and no prompt for credentials.

### anagraphe_read._core.git_state.committed_files(root)

Return paths tracked by `HEAD`, including working-tree rename destinations.

<a id="bindings"></a>

## Bindings

The section `bindings` of `anagraphe.yml`: where the texts of a repository declare their bindings.

The section declares three things:

- `index`, the file name of the index of a directory, whose declarations bind every text below it;
- `roles`, each role read by a tool, with the `key` holding it in the frontmatter of a text, and,
  under `required`, a condition on the files that must be bound;
- `records`, the schema registry through which a record finds the fields marked by `x-binds`,
  and the key of a record naming its contract, `_schema` by default.

An `exclude` mapping adds files left unread by the check, after the shared exclusions.

### *class* anagraphe_read._bindings.configuration.BindingConfig(index, roles=<factory>, records=None, exemptions=Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({})), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved declaration of the bindings of one repository.

#### index *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The file name of the index of a directory.

#### roles *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), RoleSpec]*

#### records *: RecordSchemas | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### exemptions *: Exemptions* *= Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({}))*

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from its declared source.

### *class* anagraphe_read._bindings.configuration.RecordSchemas(registry, binding='_schema')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The schema registry of the records, and the key of a record naming its contract.

#### registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '_schema'*

### *class* anagraphe_read._bindings.configuration.RoleSpec(key, required=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where the files of a repository declare one role, and which files must be bound.

#### key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The key holding the role in the frontmatter of a text.

#### required *: Condition | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The files that must be bound for the role; None when no file must be.

### anagraphe_read._bindings.configuration.parse_section(root, raw, shared, metadata=None, field_name='bindings')

Validate and resolve the section `bindings`, its exemptions added to the shared ones.

The roles that a tool reads in the bindings of a text, and the bindings resolved for them.

A role names a value that a tool reads for a text, such as `lab.shade`, as `<tool>.<name>`, so
that two tools never claim one role. The tool declares the merge rule of its role: `override`
keeps the declaration nearest to the text, and `union` joins the values of every declaration,
from the root down to the text.

### anagraphe_read._bindings.model.ROLE_PATTERN *= re.compile('^[a-z][a-z0-9-]\*\\\\.[a-z][a-z0-9-]\*$')*

the name of its tool, a period, and the name of the role in that tool.

* **Type:**
  The form of a role

### *class* anagraphe_read._bindings.model.Merge

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

How the declarations of one role along the directory chain combine.

#### OVERRIDE *= 'override'*

The declaration nearest to the text replaces every farther one.

#### UNION *= 'union'*

The values of every declaration join, from the root down to the text, each value once.

### *class* anagraphe_read._bindings.model.Role(name, merge=Merge.OVERRIDE)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A role read by a tool, with its merge rule.

### Examples

```pycon
>>> Role("lab.shade").merge
<Merge.OVERRIDE: 'override'>
>>> Role("shade")
Traceback (most recent call last):
...
ValueError: a role is written <tool>.<name>, such as lab.shade: shade
```

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### merge *: [Merge](read-interface.md#anagraphe_read.Merge)* *= 'override'*

### *class* anagraphe_read._bindings.model.Declaration(rel, pointer, values)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The values that one file declares for a role, at a key path of that file.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative path of the declaring file.

#### pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The JSON Pointer of the declaring key in the metadata or the record of the file.

#### values *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

### *class* anagraphe_read._bindings.model.Binding(role, values, declarations)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The values bound to a text for a role, with the declarations that supply them.

#### role *: [Role](read-interface.md#anagraphe_read.Role)*

#### values *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

#### declarations *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Declaration, ...]*

the nearest one under `override`, every one from
the root down to the text under `union`; empty for an unbound text.

* **Type:**
  The declarations that supply the values

#### *property* bound *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the text is bound to at least one value.

The contract of the bindings, which a tool reading them pins to one version.

The contract covers the resolution along the directory chain, the values of a declaration, the
marks `x-binds` of a record schema, and the JSON written by
`anagraphe bindings show --format json`. The specification
`docs/specification/bindings-contract.md` states it, and the conformance cases of
`specs/conformance/bindings.yml` fix its readings.

### anagraphe_read._bindings.contract.CONTRACT *= 'anagraphe:bindings@1'*

The identifier of the contract, versioned apart from the command line.

The resolution of the bindings of a text along the directory chain.

A text declares a role in its frontmatter, under the key that the repository names for the role.
A record of a contract held by the schema registry declares it in the fields that the schema marks
by `x-binds`, since the fields of a record belong to its schema. Any other file, such as a
configuration file or a record of an unregistered contract, declares nothing itself, so that a key
of the same name with another meaning is never read as a binding. The index of each enclosing
directory then declares the role for every file below it, up to the index of the root, the last
link of the chain. The merge rule of the role combines these declarations.

A declaration names at least one value: a non-empty string, or a list of them. A key holding null
declares nothing, so the file takes the binding of the next link.

### anagraphe_read._bindings.resolution.RECORD_SUFFIXES *= ('.yml', '.yaml', '.json')*

The suffixes of a record, whose contract may mark its binding fields.

### *class* anagraphe_read._bindings.resolution.InvalidDeclaration(rel, pointer, role)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A declaration naming no value, or a value that is not a non-empty string.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### role *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### *class* anagraphe_read._bindings.resolution.UnreadableSource(rel, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A file whose frontmatter or record cannot be parsed, so its own declaration is unread.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### anagraphe_read._bindings.resolution.values_of(value)

Return the values of a declaration, each once; None when it names no valid value.

### Examples

```pycon
>>> values_of("base"), values_of(["base", "t2", "base"])
(('base',), ('base', 't2'))
>>> values_of([]), values_of(" "), values_of(["base", 3])
(None, None, None)
```

### anagraphe_read._bindings.resolution.normalized(rel)

Return a repository-relative path in its normal form.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

### Examples

```pycon
>>> normalized("./notes//a.md")
'notes/a.md'
>>> normalized("../a.md")
Traceback (most recent call last):
...
ValueError: a binding is resolved for a file inside the repository: ../a.md
```

### *class* anagraphe_read._bindings.resolution.BindingResolver(root, config, metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Resolve the bindings of the files of one repository, each file read once.

The resolver records, as it reads them, the declarations whose value is invalid and the files
whose frontmatter or record cannot be parsed, so that the check reports them.

#### metadata *: MetadataReader*

#### invalid *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[InvalidDeclaration]*

#### unreadable *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[UnreadableSource]*

#### *property* schemas *: SchemaBindings | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the binding fields of the contracts, None when the repository declares no records.

#### resolve(rel, role)

Resolve the binding of a repository-relative file for a role.

* **Raises:**
  * [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the repository declares no key for the role.
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

#### chain(rel, role)

Yield the declaration of each link of the chain of a file, nearest first, None for a
link declaring nothing: the file itself, then the index of each enclosing directory.

#### is_record(rel)

Whether a file may be a record whose contract marks its binding fields.

#### own(rel, role)

Return the declaration of a file itself, None when it declares nothing for the role.

When several fields of a record bind one role, the first valid one, in the order of the
schema, declares it.

The fields of a record that bind it, as the schema of its contract marks them by `x-binds`.

The keyword `x-binds` sits on a property of the schema and names the role that the property binds,
such as `lab.shade`. The marks are read by the walk of `anagraphe_read._core.schemas`,
through `properties`, whose names form the key path of a field, the subschemas of `allOf`,
`anyOf` and `oneOf`, and every `$ref`. A mark reached under another applicator, `items`
included, is reported, since its field has no single key path.

### anagraphe_read._bindings.schemas.KEYWORD *= 'x-binds'*

The keyword marking a property that binds its record.

### *class* anagraphe_read._bindings.schemas.SchemaBindings(root, registry)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The binding fields of each contract of a registry, read from its schemas once.

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### reader *: SchemaReader*

#### *property* problems *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[SchemaProblem]*

the unreadable schemas and references,
then the invalid marks.

* **Type:**
  Return the defects of the schemas met so far

#### contracts()

Return the contracts of the registry, in sorted order.

#### fields(contract)

Return the key paths binding each role in the records of a contract, in the order of the
schema; None when the registry holds no such contract.

### anagraphe_read._bindings.schemas.parse_document(rel, text)

Parse a document as JSON for a suffix `.json`, as TOML for a suffix `.toml`, and as YAML
otherwise.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the document does not parse; a YAML error is converted.

The kinds of issue that the check of the bindings can report, with their descriptions.

### anagraphe_read._bindings.kinds.UNBOUND *= 'unbound-text'*

A text that a condition requires to be bound, bound to no value.

### anagraphe_read._bindings.kinds.INVALID *= 'invalid-binding'*

A declaration naming no value, or a value that is not a non-empty string.

### anagraphe_read._bindings.kinds.UNREADABLE_SOURCE *= 'unreadable-binding-source'*

A file whose frontmatter or record cannot be parsed, which leaves its own declaration unread.

### anagraphe_read._bindings.kinds.INVALID_MARK *= 'invalid-schema-binding'*

A mark `x-binds` that names no role, marks a whole record, or sits where a field has no key path.

### anagraphe_read._bindings.kinds.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='unbound-text', description='A text that the repository requires to be bound for a role is bound to no value.', blocking=True, note=False), IssueKind(kind='invalid-binding', description='A binding names no value, or a value that is not a non-empty string.', blocking=True, note=False), IssueKind(kind='unreadable-binding-source', description='The frontmatter or the record holding a binding cannot be parsed.', blocking=True, note=False), IssueKind(kind='invalid-schema-binding', description='A schema mark x-binds names no role, or sits where a field has no key path.', blocking=True, note=False), IssueKind(kind='unresolved-schema-reference', description='A $ref of a schema names no readable schema node in the repository.', blocking=True, note=False), IssueKind(kind='unreadable-schema', description='A schema named by the registry cannot be read.', blocking=True, note=False))*

Every kind of issue that the check can report.

### anagraphe_read._bindings.kinds.UNANALYZED *= frozenset({'unreadable-binding-source', 'unreadable-schema'})*

a file holding bindings, or a schema that they depend on.

* **Type:**
  The kinds reporting a file left unanalyzed

<a id="targets"></a>

## Targets

The section `targets` of `anagraphe.yml`, which enables the check of the logical targets.

The section declares three optional keys:

- `records`, the schema registry through which a record reaches the schema of its contract, and
  the key of a record naming its contract, `_schema` by default, as the section `bindings`
  declares them. Its optional key `required` is a condition on the records that must name a
  contract. Without the declaration, the check reads the identifiers of the records and the
  identity of the repository, and finds no target field;
- `exclude`, the files left unread by the check, after the shared exclusions;
- `read_sides`, the declarations of the versions implemented by the other read sides of the
  repository, each a JSON or YAML file and the JSON Pointer of the mapping in it.

The section also keeps the metadata reader of the configuration, whose sources give the default
identifier of each record and make a TOML document with a `toml` source a record.

### anagraphe_read._targets.configuration.SECTION_KEYS *= frozenset({'exclude', 'read_sides', 'records'})*

The keys of the section `targets`.

### anagraphe_read._targets.configuration.REQUIRED_KEY *= 'required'*

The key of the declaration of the records holding the condition on those that must name a
contract, as the key `required` of a role does for the texts that must be bound.

### anagraphe_read._targets.configuration.READ_SIDE_KEYS *= frozenset({'path', 'pointer'})*

The keys of one declaration of a read side.

### *class* anagraphe_read._targets.configuration.ReadSide(rel, path, pointer)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The place where another read side of the repository declares its implemented versions.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative POSIX path of the JSON or YAML file holding the declaration.

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The JSON Pointer of the declaration in the file.

### *class* anagraphe_read._targets.configuration.TargetConfig(records=None, required=None, exemptions=Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({})), read_sides=(), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved declaration of the check of the targets of one repository.

#### records *: RecordSchemas | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### required *: Condition | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The records that must name a contract; None when no record must.

#### exemptions *: Exemptions* *= Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({}))*

#### read_sides *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[ReadSide, ...]* *= ()*

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from the source that the repository declares for it; None
for the built-in sources.

### anagraphe_read._targets.configuration.parse_section(root, raw, shared, metadata=None, field_name='targets')

Validate and resolve the section `targets`, its exemptions added to the shared ones.

### anagraphe_read._targets.configuration.parse_read_sides(root, raw, field_name)

Validate the declarations of the read sides: a list of mappings `{path, pointer}`, each
path inside the repository and each pointer a JSON Pointer.

The logical target: its written form, its normalization, and the contracts that it admits.

A target is the mapping `{repository, id, unit}`, read by the YAML reader alone. An absent
`repository` names the repository holding the citing file, so the normalization fills it, and two
targets are equal when their normalized mappings are equal. A target with `repository` and
without `id` names the repository itself.

### anagraphe_read._targets.model.COMPONENTS *= {'id': 'record-id', 'repository': 'repository-id', 'unit': 'unit-id'}*

The keys of a target, each with the identifier definition of its value.

### *class* anagraphe_read._targets.model.Reason

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a value is not a logical target, in the order of the checks.

#### NOT_A_MAPPING *= 'not-a-mapping'*

#### UNKNOWN_KEY *= 'unknown-key'*

#### NOTHING_NAMED *= 'no-record-or-repository'*

#### UNIT_WITHOUT_RECORD *= 'unit-without-record'*

#### INVALID_COMPONENT *= 'invalid-component'*

### *exception* anagraphe_read._targets.model.InvalidTarget(reason, detail)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a value that is not a logical target, with the reason of the first failed check.

### *class* anagraphe_read._targets.model.Target(repository=None, id=None, unit=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A logical target: a record, a unit inside it, or a repository.

### Examples

```pycon
>>> target = Target.parse({"id": "doe_jane"})
>>> target.normalized("lab").as_mapping()
{'repository': 'lab', 'id': 'doe_jane'}
>>> target.normalized("lab") == Target.parse(
...     {"repository": "lab", "id": "doe_jane"})
True
>>> Target.parse({"unit": "rate_max"})
Traceback (most recent call last):
...
anagraphe_read._targets.model.InvalidTarget: a target names a record under id, or a repository under repository
```

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### unit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### *classmethod* parse(value)

Read a target from its written form.

* **Raises:**
  [**InvalidTarget**](read-interface.md#anagraphe_read.InvalidTarget) – If the value is not a mapping, holds another key, names neither a record nor a
      repository, holds a unit without a record, or holds a component outside its pattern.

#### *property* names_repository *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the target names a repository itself, rather than a record of it.

#### normalized(repository)

Return the target with its repository filled by the repository holding the citing file;
unchanged when that repository declares no identifier.

#### as_mapping()

Return the written form of the target, without its absent keys.

### anagraphe_read._targets.model.parse_contracts(value)

Read the value of `x-target-contract`: a non-empty list of contract identifiers.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the value is not a non-empty list, or holds an entry that is no contract identifier.

### Examples

```pycon
>>> parse_contracts(["lab:example", "team:example@1"])
('lab:example', 'team:example@1')
>>> parse_contracts("lab:example")
Traceback (most recent call last):
...
ValueError: x-target-contract holds a non-empty list of contract identifiers
```

### anagraphe_read._targets.model.admits(entries, contracts)

Whether an entry of `x-target-contract` admits one of the contracts of a record: its
`_schema`, or a contract that its root schema declares under `x-implements`.

An entry `namespace:name` admits every version of that contract, and an entry
`namespace:name@n` admits that version only.

### Examples

```pycon
>>> admits(["lab:example"], ["lab:example@16"])
True
>>> admits(["lab:example@15"], ["lab:example@16"])
False
>>> admits(["team:sample"], ["lab:sample@1", "team:sample@2"])
True
```

The identity of a repository: the identifier that a logical target names, and its former
identifiers.

The identifier is derived, in this order:

1. the override `repository.id` of `anagraphe.yml`, when the configuration declares it;
2. the name of the remote `origin` of the root: the last segment of its address, after `/` or
   the `:` of an scp-like address, without a final `/` and `.git`, when the pattern
   `repository-id` of the resource `addressing.v1` admits it;
3. the name of the folder of the root, under the same pattern;
4. otherwise, the repository has no identity.

The former identifiers come from `repository.retired` of `anagraphe.yml`, and none of them is
the identifier. Without an override, a remote name and a folder name that are two different
identifiers raise the warning `identity-disagreement`; an override settles it, as a fork does.
A file `repository.yml` left at the root, the manifest that declared the identity before, is
reported as `retired-repository-manifest`, and the report names the override that keeps its
identifier.

### anagraphe_read._targets.identity.SECTION *= 'repository'*

The section of `anagraphe.yml` declaring the identity, and its keys.

### anagraphe_read._targets.identity.MANIFEST_FILE *= 'repository.yml'*

The retired manifest of a repository, at its root.

### *class* anagraphe_read._targets.identity.IdentitySource

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Where the identifier of a repository comes from.

#### OVERRIDE *= 'override'*

#### REMOTE *= 'remote'*

#### FOLDER *= 'folder'*

#### NONE *= 'none'*

### *class* anagraphe_read._targets.identity.DeclaredIdentity(id=None, retired=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The section `repository` of `anagraphe.yml`: the override and the former identifiers.

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The override of the identifier, None when the section declares none.

#### retired *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

### *class* anagraphe_read._targets.identity.IdentityProblem(kind, detail, rel=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A warning of the identity: its kind, why, and the file that a repair edits.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The file of the problem relative to the root; None for a problem of the derivation alone.

### *class* anagraphe_read._targets.identity.Identity(id, source, retired=(), problems=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The identity of a repository, the source of its identifier, and its warnings.

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The identifier, None when the repository has no identity.

#### source *: IdentitySource*

#### retired *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The former identifiers of the repository.

#### problems *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IdentityProblem, ...]* *= ()*

### anagraphe_read._targets.identity.parse_section(raw, field='repository')

Validate the section `repository` of `anagraphe.yml`.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section holds an unknown key, an identifier outside the pattern `repository-id`,
      a retired identifier twice, or the override among the retired identifiers.

### Examples

```pycon
>>> parse_section({"id": "lab", "retired": ["old-lab"]})
DeclaredIdentity(id='lab', retired=('old-lab',))
>>> parse_section({"id": "Lab"})
Traceback (most recent call last):
...
anagraphe_read._core.configuration.ConfigurationError: repository.id: 'Lab' lies outside the pattern of repository-id
```

### anagraphe_read._targets.identity.remote_name(url)

Return the name of a remote address: its last segment, after `/` or the `:` of an
scp-like address, without a final `/` and `.git`; None for an absent or empty name.

### Examples

```pycon
>>> remote_name("https://github.com/lab/notes.git")
'notes'
>>> remote_name("git@github.com:lab/notes.git/")
'notes'
>>> remote_name("git@host:notes")
'notes'
>>> remote_name(None) is None
True
```

### anagraphe_read._targets.identity.derive_identity(remote_url, folder, declared)

Derive the identity from the remote address, the folder name and the declared section.

A folder of None names no identifier, as for a state of another repository.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the retired identifiers list the derived identifier.

### Examples

```pycon
>>> derive_identity("git@github.com:lab/notes.git", "notes", None).id
'notes'
>>> derive_identity(None, "Notes", None).source
<IdentitySource.NONE: 'none'>
>>> [p.kind for p in derive_identity("https://h.org/a.git", "b", None).problems]
['identity-disagreement']
```

### anagraphe_read._targets.identity.state_identity(remote_url, configuration)

Derive the identity of a selected state of another repository: the override of its
configuration, else the name of its remote. A state has no folder of its own.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section `repository` of the configuration is invalid.

### Examples

```pycon
>>> state_identity("https://h.org/lab/notes.git", None).id
'notes'
>>> state_identity(None, {"repository": {"id": "lab", "retired": ["old-lab"]}}).retired
('old-lab',)
```

### anagraphe_read._targets.identity.repository_identity(root, declared)

Return the identity of the repository at `root`, from the section `repository`, the
remote `origin` and the folder of the root, with the report of a retired manifest.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the retired identifiers list the derived identifier.

### anagraphe_read._targets.identity.configuration_rel(root)

Return the path of the configuration below the root, at the place where Hodegos locates it,
else `anagraphe.yml` when no single place of the root holds the file.

The records of a repository as targets: the identifier of each record and the units inside it.

A record is a Markdown note, read through its frontmatter, a YAML or JSON document, or a TOML
document whose metadata source the configuration declares as `toml`. The schema of its contract,
named under its binding key, may declare the field of its identifier by `x-identifier`. Without
that declaration, the identifier of a record is the key `id` of the metadata source that the
configuration declares for the file, read as `anagraphe_read._core.metadata.Identifier` states:
the frontmatter of a note and, by default, the top level of a YAML document, then its block
`metadata`. A JSON document has no default metadata source, so it holds no default identifier
unless a rule of the section `metadata` declares one.

The units of a record are the items declared by `x-identifier` on the definition of the items of
an array, the objects declared by `x-identifier` on the definition of the value of a property,
and, in a note, the block anchors of its body. The units of one record share one namespace, so a
repeated identifier is kept twice, and the record also keeps the place of each unit holding it for
the check to report. A declared unit identifier outside the pattern `unit-id` is no unit, and the
record keeps it apart in the same way.

### anagraphe_read._targets.records.NOTE_SUFFIX *= '.md'*

The suffix of a note, read through its frontmatter.

### anagraphe_read._targets.records.DOCUMENT_SUFFIXES *= ('.yml', '.yaml', '.json')*

The suffixes of a document that is a record whatever its metadata source.

### anagraphe_read._targets.records.TOML_SUFFIX *= '.toml'*

The suffix of a TOML document, a record when its metadata source is `toml`.

### anagraphe_read._targets.records.is_record(rel, source=None)

Whether a file may be a record: a Markdown note, a YAML or JSON document, or a TOML document
whose metadata source is `toml`.

### Examples

```pycon
>>> is_record("notes/a.md"), is_record("data/a.yml"), is_record("a.toml")
(True, True, False)
>>> is_record("a.toml", Source(SourceKind.TOML, ("tool.notes",)))
True
```

### *class* anagraphe_read._targets.records.Record(rel, data, contract=None, schema=None, identifier=None, identifier_pointer='', declared=False, units=(), problem=None, conflicts=(), invalid_units=(), duplicate_units=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One record of a repository, read for its identifier, its units and its targets.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### data *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The frontmatter of a note, or the top-level mapping of a document; empty when it holds none.

#### contract *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The contract named under the binding key, None when the record names none.

#### schema *: ContractSchema | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The declarations of the schema of the contract, None when the registry holds none.

#### identifier *: [Any](https://docs.python.org/3/library/typing.html#typing.Any)* *= None*

The value of the identifier field, None when the field is absent.

#### identifier_pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

The JSON Pointer of the identifier field.

#### declared *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the schema declares the identifier field by `x-identifier`.

#### units *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

#### problem *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Why the record cannot be read; None when it can.

#### conflicts *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], ...]* *= ()*

The JSON Pointer and the value of each later key path of the metadata source holding
another identifier than the one of the record.

#### invalid_units *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], ...]* *= ()*

The JSON Pointer and the value of each declared unit identifier outside `unit-id`.

#### duplicate_units *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= ()*

The JSON Pointer and the value of each declared unit identifier that another unit holds, then
each identifier held only by block anchors, whose pointer is empty.

### anagraphe_read._targets.records.read_record(root, rel, binding, declarations, source=None)

Read a record of a repository, its schema found through the registry when one is declared,
and its default identifier through its metadata source, the built-in one when none is given.

### anagraphe_read._targets.records.parse_record(rel, text, binding, declarations, source=None)

Read the text of a record, as a file of the repository or a file of a selected state, its
format given by the suffix of `rel`, and its default identifier by its metadata source, the
built-in one when none is given.

The declarations that the schema of a contract makes for the logical targets.

The walk of `anagraphe_read._core.schemas` reads six keywords on the nodes of the schema, each node
taken with the key path of the values that it describes:

- `x-identifier` on a node of the root, reached through `allOf` and `$ref`, names the field
  holding the identifier of the record, as a dotted path of property names;
- `x-identifier` on a definition reached as the items of an array names the field holding the
  identifier of each item, and makes each item a unit of the record;
- `x-identifier` on a definition reached as the value of a property names the field holding the
  identifier of that object, and makes the object a single unit of the record;
- a `$ref` equal to the URI of the definition `target` makes its value a target field, and
  `x-target-contract` on a node of the same key path lists the contracts that its record must
  satisfy;
- `x-implements` on a node of the root names the contracts that the records of the contract also
  implement;
- `x-units` on a node lists the field paths, from the root of the record, of the units that its
  values name: each path names an array whose items `x-identifier` declares as units, or an
  object that `x-identifier` declares as a single unit. The wildcard `[*]` of a path steps into
  every item of an array, so that one path names the arrays nested in the items of another;
- `x-own-field: true` on a node makes each of its values the field path of a field of the same
  record.

A node reached through `anyOf` or `oneOf` describes only the values matching its branch. Its
`x-identifier` is therefore not read, and a value of its target field is read as a target only
when the value is a mapping.

### anagraphe_read._targets.declarations.IDENTIFIER *= 'x-identifier'*

The keyword naming the field of an identifier.

### anagraphe_read._targets.declarations.TARGET_CONTRACT *= 'x-target-contract'*

The keyword typing a target field by the contracts of its record.

### anagraphe_read._targets.declarations.IMPLEMENTS *= 'x-implements'*

The keyword naming the contracts that a root schema implements.

### anagraphe_read._targets.declarations.UNITS *= 'x-units'*

The keyword naming the arrays of units of the same record that the values of a field name.

### anagraphe_read._targets.declarations.OWN_FIELD *= 'x-own-field'*

The keyword declaring that the values of a field name fields of the same record.

### *class* anagraphe_read._targets.declarations.TargetField(path, conditional, contracts=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A field of a record whose values are logical targets.

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Property | Items | Values, ...]*

#### conditional *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether every node reaching the definition does so through `anyOf` or `oneOf`, so that a
value is a target only when it is a mapping.

#### contracts *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...], ...]* *= ()*

The valid declarations of `x-target-contract` at the key path of the field; the record of
a target satisfies each of them.

### *class* anagraphe_read._targets.declarations.UnitDeclaration(path, identifier)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The items of an array of a record that form its units, or an object of a record that forms a
single unit, with the field of their identifier.

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Property | Items | Values, ...]*

its last step names every item of an array, or the property
holding a single object.

* **Type:**
  The key path of the units

#### identifier *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

### *class* anagraphe_read._targets.declarations.UnitList(text, path, identifier, single=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The units of a record named by an entry of `x-units`: the items of an array, or a single
object, in each place that the wildcards of the entry reach.

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The entry as written, a field path from the root of the record, with or without `[*]`.

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str) | [int](https://docs.python.org/3/builtins/functions.html#int) | [Wildcard](read-interface.md#anagraphe_read.Wildcard), ...]*

#### identifier *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

The field of the identifier of each unit, from its declaration of units.

#### single *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the entry names a single object, rather than an array whose items are units.

### *class* anagraphe_read._targets.declarations.UnitReference(path, lists)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A field of a record whose values name units of the same record, among the units named by one
declaration of `x-units`.

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Property | Items | Values, ...]*

#### lists *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[UnitList, ...]*

### *class* anagraphe_read._targets.declarations.ContractSchema(contract, identifier=None, units=(), targets=(), implements=(), references=(), own_fields=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What the schema of one contract declares for the targets.

#### contract *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### identifier *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The field of the identifier of a record; None when the schema declares none, so that the
default applies.

#### units *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[UnitDeclaration, ...]* *= ()*

#### targets *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[TargetField, ...]* *= ()*

#### implements *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The contracts named by `x-implements` at the root.

#### references *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[UnitReference, ...]* *= ()*

The fields declaring `x-units`, one entry per valid declaration; a value of the field
names a unit named by each of its declarations.

#### own_fields *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Property | Items | Values, ...], ...]* *= ()*

The key path of each field declaring `x-own-field`, whose values name fields of the record.

### *class* anagraphe_read._targets.declarations.Declarations(reader)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The declarations of each contract of a registry, read from its schema once.

The invalid declarations met are recorded under `problems`, each once.

#### reader *: SchemaReader*

#### problems *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[SchemaProblem]*

#### of(contract)

Return the declarations of a contract, None when the registry holds no readable schema
for it.

The verification of a record held by a target: the unit that the target names, and the contracts
that its field admits.

The check of a local target and the record resolver apply the same rule. A record read from another
repository may follow a contract whose schemas the consumer lacks. Its units declared by
`x-identifier` and its contracts declared by `x-implements` are then unknown, so a unit or a
contract that the record does not visibly hold stays unverified, instead of failing.

### *class* anagraphe_read._targets.verification.Finding(kind, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One finding on a target: its kind, and its detail opening on the written target.

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### anagraphe_read._targets.verification.held_findings(target, contracts, held, schemas_known=True)

Return the findings of the record held by a target: its unit, then its contract.

* **Parameters:**
  * **target** ([*anagraphe_read._targets.model.Target*](read-interface.md#anagraphe_read.Target)) – The target, written as the findings name it.
  * **contracts** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The entries of each `x-target-contract` declared on the citing field.
  * **held** (*Record*) – The record of the identifier of the target.
  * **schemas_known** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the consumer holds the schemas of the contract of the record. When it does not,
    a unit or a contract that the record does not visibly hold yields `unverified-target`.

### anagraphe_read._targets.verification.listed(declarations)

Return the entries of declarations of `x-target-contract`, each declaration bracketed.

### Examples

```pycon
>>> listed((("a:b", "c:d@1"), ("e:f",)))
'[a:b, c:d@1] and [e:f]'
```

The walk of the records of one repository, shared by the check of the targets and by the record
registry.

The walk lists every file of the repository below its exclusions, keeps the Markdown notes, the
YAML or JSON documents and the TOML documents whose metadata source is `toml`, and reads each of
them once, through the metadata source of the configuration, for its identifier and its units. A file of a
nested repository, such as a submodule, belongs to that repository, so the walk reads none of them.
The retired manifest `repository.yml`, and every other reserved file such as the record registry,
is no record.

### anagraphe_read._targets.walk.GIT_ENTRY *= '.git'*

The entry marking the root of a Git repository, a directory or a file in a submodule.

### *class* anagraphe_read._targets.walk.RecordWalk(root, config, reserved=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The records of one repository, each read once, and the table of their identifiers.

* **Parameters:**
  * **root** (*Path*) – The root of the repository, resolved.
  * **config** (*TargetConfig*) – The section `targets`, which supplies the exclusions and the schema registry.
  * **reserved** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Repository-relative paths that are never records, besides the retired manifest.

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

#### config *: TargetConfig*

#### reserved *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

#### declarations *: Declarations | [None](https://docs.python.org/3/builtins/constants.html#None)*

#### metadata *: MetadataReader*

#### covers(rel)

Whether a file is a record of the repository: a note or a document, neither reserved
nor in a nested repository.

#### record(rel)

Return a record of the repository, read once.

#### identifier(rel)

Return the identifier of a file that may be a record, as the check reads it: the field
declared by `x-identifier`, else the key `id` of its metadata source; None for a file
that is no record, or that cannot be read.

#### records()

Return every record of the walk, in the sorted order of the walk.

#### *property* table *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [list](https://docs.python.org/3/builtins/stdtypes.html#list)[Record]]*

Return the records holding each valid identifier, in the order of the walk.

An unreadable record, and a record whose identifier is absent or lies outside the pattern
of `record-id`, enters no entry.

#### schema_issues()

Return the defects of the schemas of the schema registry, every contract read once.

A record whose schema cannot be read shows no declared identifier, so a walk with such a
defect may leave out records.

### anagraphe_read._targets.walk.identifier_issues(record, table)

Return the issues of the identifier of a readable record against the table of the walk.

A declared field left empty is `missing-identifier`; an identifier outside `record-id`, and
each later key path of the metadata source holding another identifier, is
`invalid-identifier`; an identifier that another record holds is `duplicate-identifier`.

### anagraphe_read._targets.walk.unit_issues(record)

Return the issue of each declared unit identifier of a record outside `unit-id`, then of each
unit identifier that two units of the record hold: at the field of each declared unit, or at the
record when only block anchors hold it.

### anagraphe_read._targets.walk.key_issues(record)

Return the issue of each key of a mapping of a readable record that is not a string, at the
mapping that holds it, in the order of the document.

The core schema of YAML 1.2 reads a plain key as a string unless the key writes a null, a
boolean or a number. A field path names a key by a string, so every walk of the fields of the
record would skip the value under such a key in silence; the check reports the key instead.

### Examples

```pycon
>>> from anagraphe_read._targets.records import Record
>>> [(issue.locus, issue.detail) for issue in key_issues(Record("r.yml", {"a": [{True: 1}]}))]
[('/a/0', 'the key true is a boolean, not a string, so no field path names it')]
```

### anagraphe_read._targets.walk.unit_reference_issues(record)

Return the issue of each value of a field declaring `x-units` that names no unit named by a
declaration of the field.

A value is a string, or an array whose strings are each a value; any other value names no unit,
and the validation of the record against its schema judges it.

### anagraphe_read._targets.walk.field_reference_issues(record)

Return the issue of each value of a field declaring `x-own-field` that names no field of the
record: a string that is no field path, the empty path, or a path that reaches no node.

Field paths: the text naming one node of a document, its parsing and its canonical printing, its
conversions to and from a JSON Pointer, and the expansion of a field-path pattern.

A key follows a dot, except at the start of the path; a position in a sequence stands between
brackets, counted from zero; a key that a bare key cannot hold stands between brackets as a JSON
string. The empty text names the root. A pattern may also hold the wildcards `[*]`, every item of
a sequence, and `*`, every key of a mapping.

The definitions `field-path` and `field-path-pattern` of the resource `addressing.v1` state
the grammar once. The parser tests each bare key and each bracket against the pattern of
`field-path`, so it restates no class of characters, and it reports the reason and the offset of
the first defect from the left. The specification `docs/specification/field-paths.md` states each
reading, and the TypeScript package `@anagraphe/read` implements the same readings.

### *class* anagraphe_read._targets.field_paths.Wildcard

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

A wildcard of a field-path pattern, by its written form.

#### ITEM *= '[\*]'*

#### KEY *= '\*'*

### anagraphe_read._targets.field_paths.ANY_ITEM *= Wildcard.ITEM*

The wildcard naming every item of a sequence.

### anagraphe_read._targets.field_paths.ANY_KEY *= Wildcard.KEY*

The wildcard naming every key of a mapping.

### anagraphe_read._targets.field_paths.Segment *: [TypeAlias](https://docs.python.org/3/library/typing.html#typing.TypeAlias)* *= str | int*

A key of a mapping, or a position in a sequence.

### anagraphe_read._targets.field_paths.FieldPath

The segments of a field path, from the root.

alias of [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`int`](https://docs.python.org/3/builtins/functions.html#int), …]

### anagraphe_read._targets.field_paths.PatternSegment *: [TypeAlias](https://docs.python.org/3/library/typing.html#typing.TypeAlias)* *= str | int | anagraphe_read._targets.field_paths.Wildcard*

A segment of a field-path pattern.

### anagraphe_read._targets.field_paths.POSITIONS *= 1000000000000000*

at most 15 digits, so that it is exact in a double.

* **Type:**
  A position admitted by the grammar

### anagraphe_read._targets.field_paths.DECIMAL *= re.compile('0|[1-9][0-9]\*')*

The canonical decimal form of a position in a JSON Pointer.

### anagraphe_read._targets.field_paths.SURROGATE *= re.compile('[\\ud800-\\udfff]')*

The lone surrogates, which JSON writes as escapes.

### *class* anagraphe_read._targets.field_paths.FieldPathReason

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a text is not a field path, or not a field-path pattern.

#### EMPTY_KEY *= 'empty-key'*

#### INVALID_CHARACTER *= 'invalid-character'*

#### WILDCARD *= 'wildcard'*

#### UNCLOSED_BRACKET *= 'unclosed-bracket'*

#### INVALID_INDEX *= 'invalid-index'*

#### INVALID_QUOTED_KEY *= 'invalid-quoted-key'*

#### INVALID_BRACKET *= 'invalid-bracket'*

### *class* anagraphe_read._targets.field_paths.PointerReason

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a JSON Pointer converts to no field path within a document.

#### NOT_A_POINTER *= 'not-a-pointer'*

#### INVALID_ESCAPE *= 'invalid-escape'*

#### INVALID_INDEX *= 'invalid-index'*

#### INDEX_OUT_OF_RANGE *= 'index-out-of-range'*

#### NO_NODE *= 'no-node'*

### *exception* anagraphe_read._targets.field_paths.FieldPathError(text, reason, offset)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a text that is not a field path, with the reason and the offset of its defect.

### *exception* anagraphe_read._targets.field_paths.PointerError(text, reason, offset)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a JSON Pointer that converts to no field path, with the reason and its offset.

### anagraphe_read._targets.field_paths.is_field_path(text)

Whether a value is a field path, as the definition `field-path` admits it.

### anagraphe_read._targets.field_paths.is_field_path_pattern(text)

Whether a value is a field-path pattern, as the definition `field-path-pattern` admits it.

### anagraphe_read._targets.field_paths.parse_field_path(text)

Return the segments of a field path.

* **Raises:**
  [**FieldPathError**](read-interface.md#anagraphe_read.FieldPathError) – If the text is not a field path, at the first defect from the left.

### Examples

```pycon
>>> parse_field_path('subject.parts[1].symbol')
('subject', 'parts', 1, 'symbol')
>>> try:
...     parse_field_path('a[01]')
... except FieldPathError as error:
...     print(error.reason, error.offset)
invalid-index 1
```

### anagraphe_read._targets.field_paths.parse_field_path_pattern(text)

Return the segments of a field-path pattern, its wildcards included.

### Examples

```pycon
>>> parse_field_path_pattern('terms.*.label') == ('terms', ANY_KEY, 'label')
True
```

### anagraphe_read._targets.field_paths.print_field_path(segments)

Return the canonical text of a field path or of a pattern: each key bare whenever a bare
key can hold it, and quoted as a JSON string otherwise.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If a segment is neither a string, a position of the grammar nor a wildcard.

### Examples

```pycon
>>> print_field_path(('progress', 'task.goal', 0, ''))
'progress["task.goal"][0][""]'
>>> print_field_path(parse_field_path('["abc"].d'))
'abc.d'
```

### anagraphe_read._targets.field_paths.to_pointer(path)

Return the JSON Pointer of a field path, converted segment by segment.

### Examples

```pycon
>>> to_pointer(parse_field_path('items[2].name'))
'/items/2/name'
>>> to_pointer(('a/b', 'c~1d', ''))
'/a~1b/c~01d/'
```

### anagraphe_read._targets.field_paths.pointer_tokens(text)

Return the tokens of a JSON Pointer, each unescaped: `~1` read as `/`, then `~0` as
`~`.

* **Raises:**
  [**PointerError**](read-interface.md#anagraphe_read.PointerError) – If the text is neither empty nor opens on `/`, or holds a `~` followed by neither `0`
      nor `1`.

### Examples

```pycon
>>> pointer_tokens('/a~1b/c~01d/')
('a/b', 'c~1d', '')
```

### anagraphe_read._targets.field_paths.from_pointer(text, document)

Return the field path of a JSON Pointer within a document.

A token is a position exactly when its parent node is a sequence, and it then names
an item of that sequence in canonical decimal. A token below a mapping is a key, present or
absent. A token descending from an absent key or from a scalar fails, since its node, and thus
its kind, is unknown.

* **Raises:**
  [**PointerError**](read-interface.md#anagraphe_read.PointerError) – If the text is no JSON Pointer, holds an invalid escape, or names a position or a node that
      the document does not hold, at the offset of the escape or of the slash opening the token.

### Examples

```pycon
>>> from_pointer('/items/0', {'items': ['x']}), from_pointer('/items/0', {'items': {'0': 'x'}})
(('items', 0), ('items', '0'))
>>> from_pointer('/about/id', {'about': {}})
('about', 'id')
```

### anagraphe_read._targets.field_paths.match_nodes(pattern, document)

Return each node of a document that a pattern names, with its field path, in document order.

A key names the value of a mapping holding it, a position the item of a sequence holding it,
`*` every value of a mapping under a string key, and `[*]` every item of a sequence.

### Examples

```pycon
>>> match_nodes(parse_field_path_pattern('a[*]'), {'a': ['x', 'y']})
[(('a', 0), 'x'), (('a', 1), 'y')]
```

### anagraphe_read._targets.field_paths.expand(pattern, document)

Return the field paths of the nodes of a document that a pattern names, in document order.

### Examples

```pycon
>>> document = {'subject': {'parts': [{'symbol': 'L'}, {'symbol': 'G'}]}}
>>> [print_field_path(path) for path in expand(
...     parse_field_path_pattern('subject.parts[*].symbol'), document)]
['subject.parts[0].symbol', 'subject.parts[1].symbol']
```

The comparison of the versions of the specification declared by the other read sides of a
repository with the versions that Anagraphe implements.

A repository may bundle another read side of the addressing, such as the TypeScript package
`@anagraphe/read` inside an Obsidian plugin, which writes its `IMPLEMENTED_SPECIFICATION` into
a file of the repository. The key `read_sides` of the section `targets` names each such file
and the JSON Pointer of the declaration in it. The check reads each declaration and compares it,
key by key, with [`anagraphe_read.IMPLEMENTED_SPECIFICATION`](read-interface.md#anagraphe_read.IMPLEMENTED_SPECIFICATION):

- a declaration that differs is reported as `read-side-mismatch`, naming each differing key with
  the declared and the implemented value;
- a file that cannot be read or parsed, a pointer naming no value, and a value that is not a
  mapping of strings are reported as `unreadable-read-side`.

Each finding names the declared file, and the declared pointer as its locus.

### *exception* anagraphe_read._targets.read_sides.Unreadable

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a declaration of a read side that yields no mapping of strings.

### anagraphe_read._targets.read_sides.check_read_sides(sides, implemented=mappingproxy({'addressing': 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml', 'registry': 'anagraphe:record-registry@1'}))

Return the issues of the declarations of the read sides, compared with `implemented`.

### anagraphe_read._targets.read_sides.read_declaration(side)

Return the declaration of a read side: the mapping of strings at its pointer.

* **Raises:**
  **Unreadable** – If the file cannot be read or parsed, the pointer names no value, or the value is not a
      mapping of strings.

### anagraphe_read._targets.read_sides.compare(declared, implemented)

Return each key on which two declarations differ, with both values, in the order of keys.

### Examples

```pycon
>>> for line in compare({"addressing": "a.v1", "x": "y"}, {"addressing": "a.v2", "r": "r@1"}):
...     print(line)
addressing: declared a.v1, implemented a.v2
r: declared absent, implemented r@1
x: declared y, implemented absent
```

The schema resources of the addressing, published as package data: the resource `addressing.v1`
and the contract `anagraphe:repository@1` of `repository.yml`. That manifest is retired, since
the identity of a repository is derived; the contract stays published until the files bound to it
migrate.

The patterns of the identifiers, of the entries of `x-target-contract` and of the paths of
`x-identifier` are read from the resource itself by `anagraphe_read._core.published`, so the read
side states no pattern of its own. A consumer schema references the definition `target` by its
absolute URI, `TARGET_REFERENCE`, and Anagraphe recognizes a target field by that URI without
loading the copy that Kleisis materializes in the consumer.

### anagraphe_read._targets.resource.ADDRESSING_ID *= 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml'*

The absolute `$id` of the resource, which carries its major version.

### anagraphe_read._targets.resource.REPOSITORY_CONTRACT *= 'anagraphe:repository@1'*

The contract of the retired manifest `repository.yml`.

### anagraphe_read._targets.resource.REPOSITORY_FILE *= 'repository.v1.schema.yml'*

The package file of the schema of the retired manifest.

### anagraphe_read._targets.resource.TARGET_REFERENCE *= 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml#/$defs/target'*

The reference to the definition of a logical target.

### anagraphe_read._targets.resource.matches(definition, value)

Whether a value is a string that the pattern of a string definition admits whole.

### anagraphe_read._targets.resource.pattern(definition)

Return the pattern of a string definition of the resource: the identifiers `repository-id`,
`record-id` and `unit-id`, the entry `contract-entry` of `x-target-contract`, and the
path `property-path` of `x-identifier`.

### Examples

```pycon
>>> bool(pattern("record-id").fullmatch("study.topic.example-item"))
True
>>> bool(pattern("unit-id").fullmatch("rate.max"))
False
>>> bool(pattern("contract-entry").fullmatch("lab:example@17"))
True
```

### anagraphe_read._targets.resource.schema(name)

Return a schema of the package data, parsed once.

### Examples

```pycon
>>> schema(ADDRESSING_FILE)["$id"].endswith("addressing.v1.schema.yml")
True
```

The versions of the specification of the addressing that the Python read side implements.

Each read side, in Python and in TypeScript, declares the same mapping, so that a gate can report
a consumer whose two read sides declare different versions. The mapping names the absolute
`$id` of the resource `addressing.v1`, and the contract of the record registry. The contract
`anagraphe:repository@1` of the retired manifest is no longer read, since the identity of a
repository is derived, so the mapping names it no longer. The TypeScript package
`@anagraphe/read` exports the same mapping as `IMPLEMENTED_SPECIFICATION`.

### Examples

```pycon
>>> IMPLEMENTED_SPECIFICATION["registry"]
'anagraphe:record-registry@1'
```

### anagraphe_read._targets.specification.IMPLEMENTED_SPECIFICATION *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= mappingproxy({'addressing': 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml', 'registry': 'anagraphe:record-registry@1'})*

The implemented version of each resource and contract of the specification, by its role.

The kinds of issue that the check of the logical targets can report, with their descriptions.

The kinds of the first version are those of ADR 0006, and ADR 0007 adds the two kinds of a target
naming a retired identifier. The versioning rules of the logical-targets specification add
the two kinds of the comparison with the versions declared by another read side of the repository. Three further kinds report a file or a schema that the check cannot
read, so that no record is skipped without a finding: an unreadable record, and the two kinds of
the reader of schemas of the core, which the bindings report as well. ADR 0009 adds the kinds of
the record resolver, which reads a target into another repository at a selected state, and extends
five kinds to such a target: an unknown record, an unreadable record, an invalid registry, and the
two kinds of a retired identifier. The derivation of the identity of a repository replaces the two
kinds of its former manifest by two warnings, a disagreement of the derived names and a manifest
left at the root, and the generation of the record registry refuses a repository without
identity. The keyword `x-units` adds two kinds: an invalid declaration, and a value naming no unit
of the arrays that its field admits. ADR 0018 adds three kinds on the content of one record: a unit
identifier held twice, and, for the keyword `x-own-field`, an invalid declaration and a value
naming no field of its record. The YAML scalars specification adds a key that is not a string, which
no field path names, so that the check reports a field that it would otherwise skip.

### anagraphe_read._targets.kinds.INVALID_TARGET *= 'invalid-target'*

A target field holding a value that is not a logical target.

### anagraphe_read._targets.kinds.INVALID_IDENTIFIER_DECLARATION *= 'invalid-identifier-declaration'*

A keyword `x-identifier` that is not a dotted path of property names of its schema.

### anagraphe_read._targets.kinds.INVALID_TARGET_CONTRACT *= 'invalid-target-contract'*

A keyword `x-target-contract` that is not a non-empty list of contract identifiers.

### anagraphe_read._targets.kinds.INVALID_UNITS_DECLARATION *= 'invalid-units-declaration'*

A keyword `x-units` that is not a non-empty list of field paths, with or without the wildcard
`[*]`, each naming arrays of the record whose items are units, or objects that are units.

### anagraphe_read._targets.kinds.INVALID_OWN_FIELD_DECLARATION *= 'invalid-own-field-declaration'*

A keyword `x-own-field` holding a value other than true.

### anagraphe_read._targets.kinds.MISSING_IDENTIFIER *= 'missing-identifier'*

A record of a contract declaring `x-identifier`, holding no value there.

### anagraphe_read._targets.kinds.INVALID_IDENTIFIER *= 'invalid-identifier'*

An identifier outside the pattern of `record-id`, a unit identifier outside the pattern of
`unit-id`, or a later key path of the metadata source holding another identifier.

### anagraphe_read._targets.kinds.DUPLICATE_IDENTIFIER *= 'duplicate-identifier'*

An identifier held by two records of the repository.

### anagraphe_read._targets.kinds.DUPLICATE_UNIT *= 'duplicate-unit'*

A unit identifier held by two units of one record.

### anagraphe_read._targets.kinds.IDENTITY_DISAGREEMENT *= 'identity-disagreement'*

A remote name and a folder name deriving two different identifiers, without an override.

### anagraphe_read._targets.kinds.RETIRED_REPOSITORY_MANIFEST *= 'retired-repository-manifest'*

A `repository.yml` left at the root, whose identity the section `repository` now declares.

### anagraphe_read._targets.kinds.UNIDENTIFIED_REPOSITORY *= 'unidentified-repository'*

A repository without identity, whose record registry would name no repository.

### anagraphe_read._targets.kinds.UNKNOWN_RECORD *= 'unknown-record'*

A target naming an identifier that no record of its repository holds.

### anagraphe_read._targets.kinds.RENAMED_TARGET *= 'renamed-target'*

A target naming an identifier retired with a successor, which the check follows to its record.

### anagraphe_read._targets.kinds.RETIRED_TARGET *= 'retired-target'*

A target naming an identifier retired without a successor reaching a record.

### anagraphe_read._targets.kinds.UNKNOWN_UNIT *= 'unknown-unit'*

A target naming a unit that its record does not declare.

### anagraphe_read._targets.kinds.AMBIGUOUS_UNIT *= 'ambiguous-unit'*

A target naming a unit that two units of its record hold.

### anagraphe_read._targets.kinds.UNKNOWN_UNIT_REFERENCE *= 'unknown-unit-reference'*

A value of a field declaring `x-units` naming no unit that the field admits.

### anagraphe_read._targets.kinds.UNKNOWN_FIELD_REFERENCE *= 'unknown-field-reference'*

A value of a field declaring `x-own-field` naming no field of its record.

### anagraphe_read._targets.kinds.TARGET_CONTRACT_MISMATCH *= 'target-contract-mismatch'*

A target whose record follows no contract that the field admits.

### anagraphe_read._targets.kinds.UNBOUND_TARGET *= 'unbound-target'*

A target of a field declaring `x-target-contract`, whose record declares no contract.

### anagraphe_read._targets.kinds.UNBOUND_RECORD *= 'unbound-record'*

A record that the condition `targets.records.required` selects, naming no contract.

### anagraphe_read._targets.kinds.UNVERIFIED_TARGET *= 'unverified-target'*

its state
holds no registry, or the consumer lacks the schemas of the contract of its record.

* **Type:**
  A target into another repository whose record a legitimate gap leaves unverified

### anagraphe_read._targets.kinds.UNREADABLE_RECORD *= 'unreadable-record'*

A record whose frontmatter or document cannot be parsed, which leaves it unread.

### anagraphe_read._targets.kinds.INVALID_KEY *= 'invalid-key'*

A mapping of a record holding a key that is not a string, such as `true` or `1`, which no
field path names.

### anagraphe_read._targets.kinds.READ_SIDE_MISMATCH *= 'read-side-mismatch'*

A declared read side implementing other versions of the specification than this read side.

### anagraphe_read._targets.kinds.UNREADABLE_READ_SIDE *= 'unreadable-read-side'*

A declared read side whose file or pointer yields no mapping of strings to compare.

### anagraphe_read._targets.kinds.INVALID_RECORD_REGISTRY *= 'invalid-record-registry'*

A record registry violating `anagraphe:record-registry@1`, here in a state of another
repository; the check of the registry reports it in its own repository.

### anagraphe_read._targets.kinds.RENAMED_REPOSITORY *= 'renamed-repository'*

A target naming a retired repository identifier, which the resolver follows to its successor.

### anagraphe_read._targets.kinds.UNKNOWN_REPOSITORY *= 'unknown-repository'*

A target naming a repository of which the resolution context selects no state.

### anagraphe_read._targets.kinds.INVALID_TARGET_REPOSITORY *= 'invalid-target-repository'*

A selected state without identity, or whose identity differs from the identifier naming it, or
whose configuration is invalid.

### anagraphe_read._targets.kinds.LINKED_TARGET_PATH *= 'linked-target-path'*

A registered path of another repository naming a symbolic link, which the resolver never follows.

### anagraphe_read._targets.kinds.ESCAPING_TARGET_PATH *= 'escaping-target-path'*

A registered path of another repository leaving its state.

### anagraphe_read._targets.kinds.STALE_TARGET_REGISTRY *= 'stale-target-registry'*

A registered path of another repository naming no file, or a record of another identifier.

### anagraphe_read._targets.kinds.INVALID_TARGET_STATE *= 'invalid-target-state'*

A selected state whose bytes fail the verification of the provider.

### anagraphe_read._targets.kinds.UNREADABLE_TARGET_STATE *= 'unreadable-target-state'*

A selected state absent from the machine, or whose access is denied.

### anagraphe_read._targets.kinds.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='invalid-target', description='A target field holds a value that is not a logical target.', blocking=True, note=False), IssueKind(kind='invalid-identifier-declaration', description='x-identifier is not a dotted path of property names, or names no property of its schema.', blocking=True, note=False), IssueKind(kind='invalid-target-contract', description='x-target-contract is not a non-empty list of contract identifiers.', blocking=True, note=False), IssueKind(kind='invalid-units-declaration', description='x-units is not a non-empty list of field paths, each naming an array of the record whose items declare x-identifier, or an object that declares it.', blocking=True, note=False), IssueKind(kind='invalid-own-field-declaration', description='x-own-field holds a value other than true.', blocking=True, note=False), IssueKind(kind='missing-identifier', description='A record holds no value at the identifier field of its contract.', blocking=True, note=False), IssueKind(kind='invalid-identifier', description='An identifier lies outside the pattern of record-id, a unit identifier outside the pattern of unit-id, or two key paths of a metadata source hold two identifiers.', blocking=True, note=False), IssueKind(kind='duplicate-identifier', description='Two records of the repository hold one identifier.', blocking=True, note=False), IssueKind(kind='duplicate-unit', description='Two units of one record hold one identifier.', blocking=True, note=False), IssueKind(kind='identity-disagreement', description='Without an override, the remote name and the folder name derive two identifiers.', blocking=False, note=False), IssueKind(kind='retired-repository-manifest', description='repository.yml is left at the root; the section repository of anagraphe.yml replaces it.', blocking=False, note=False), IssueKind(kind='unidentified-repository', description='The repository has no identity, which the record registry names under repository.', blocking=True, note=False), IssueKind(kind='unknown-record', description='No record of its repository holds the identifier of a target.', blocking=True, note=False), IssueKind(kind='renamed-target', description='A target names an identifier retired by a rename; the check follows it to the successor.', blocking=False, note=False), IssueKind(kind='retired-target', description='A target names an identifier retired without a successor that reaches a record.', blocking=True, note=False), IssueKind(kind='unknown-unit', description='The record of a target holds no unit of its identifier.', blocking=True, note=False), IssueKind(kind='ambiguous-unit', description='Two units of the record of a target hold its identifier.', blocking=True, note=False), IssueKind(kind='unknown-unit-reference', description='A value of a field declaring x-units names no unit that the field admits.', blocking=True, note=False), IssueKind(kind='unknown-field-reference', description='A value of a field declaring x-own-field names no field of its record.', blocking=True, note=False), IssueKind(kind='target-contract-mismatch', description='The contract of the record of a target matches no entry of x-target-contract.', blocking=True, note=False), IssueKind(kind='unbound-target', description='The field declares x-target-contract, and the record of its target declares no contract.', blocking=True, note=False), IssueKind(kind='unbound-record', description='A record selected by the condition targets.records.required names no contract.', blocking=True, note=False), IssueKind(kind='unverified-target', description='A target into another repository stays unverified: its state holds no registry, or the schemas of the contract of its record are not held here.', blocking=False, note=True), IssueKind(kind='unreadable-record', description='The frontmatter or the document of a record cannot be parsed, so it is unread.', blocking=True, note=False), IssueKind(kind='invalid-key', description='A mapping of a record holds a key that is not a string, which no field path names.', blocking=True, note=False), IssueKind(kind='read-side-mismatch', description='A declared read side implements other versions of the specification than Anagraphe.', blocking=True, note=False), IssueKind(kind='unreadable-read-side', description='The file or the pointer of a declared read side yields no mapping of strings.', blocking=True, note=False), IssueKind(kind='unresolved-schema-reference', description='A $ref of a schema names no readable schema node in the repository.', blocking=True, note=False), IssueKind(kind='unreadable-schema', description='A schema named by the registry cannot be read.', blocking=True, note=False), IssueKind(kind='invalid-record-registry', description='The record registry of a selected state of another repository violates its contract.', blocking=True, note=False), IssueKind(kind='renamed-repository', description='A target names a retired repository identifier; the resolver follows it to the successor.', blocking=False, note=False), IssueKind(kind='unknown-repository', description='The resolution context selects no state of a named repository.', blocking=True, note=False), IssueKind(kind='invalid-target-repository', description='A selected state has no identity or another identity, or its configuration is invalid.', blocking=True, note=False), IssueKind(kind='linked-target-path', description='The registered path of a record of another repository names a symbolic link.', blocking=True, note=False), IssueKind(kind='escaping-target-path', description='The registered path of a record of another repository leaves its state.', blocking=True, note=False), IssueKind(kind='stale-target-registry', description='The registered path of a record of another repository names no file, or a record of another identifier.', blocking=True, note=False), IssueKind(kind='invalid-target-state', description='The bytes of a selected state fail the verification of the provider.', blocking=True, note=False), IssueKind(kind='unreadable-target-state', description='A selected state is absent from the machine, or its access is denied.', blocking=False, note=False))*

Every kind of issue that the check can report.

### anagraphe_read._targets.kinds.UNANALYZED *= frozenset({'unreadable-record', 'unreadable-schema'})*

a record, or a schema that its targets depend on.

* **Type:**
  The kinds reporting a file left unanalyzed

<a id="records"></a>

## Records

The section `records` of `anagraphe.yml`, which enables the commands of the record registry.

The section declares one optional key, `path`, the file of the registry relative to the root,
`.record-registry.yml` by default. The walk of the records is that of the section `targets`,
with its exclusions and its schema registry, so the section `records` requires that section.

### anagraphe_read._targets.registry.configuration.SECTION_KEYS *= frozenset({'path'})*

The keys of the section `records`.

### anagraphe_read._targets.registry.configuration.DEFAULT_PATH *= '.record-registry.yml'*

The file of the registry when the section names none, at the root. The name is hidden, since
only tools read and write the file.

### anagraphe_read._targets.registry.configuration.FORMER_DEFAULT_PATH *= 'record-registry.yml'*

The default before the hidden one. A commit that holds it cannot be renamed, so the resolver
still reads it in a selected state; the root of a repository must rename it or declare it.

### *class* anagraphe_read._targets.registry.configuration.RecordsConfig(path, rel)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved declaration of the record registry of one repository.

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

The file of the registry, resolved below the root.

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The same file, relative to the root, as the findings name it.

### anagraphe_read._targets.registry.configuration.parse_section(root, raw, field_name='records')

Validate and resolve the section `records`.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section declares another key, or a path that is empty, absolute or outside the
      repository, or if it declares no path while only the former default file exists.

The contract `anagraphe:record-registry@1`: the model of a record registry, its reading and its
validation.

A registry maps the identifier of each record of a repository to its path and its format, and keeps
the permanent list of the retired identifiers, each with its date and its optional successor. The
registry is read by the core schema of YAML 1.2, which reads a date as the string that it writes,
so the reading of a registry does not depend on the timestamps of a YAML reader. The written form
of a registry belongs to the command line of Anagraphe, which writes the registry.

### anagraphe_read._targets.registry.contract.REGISTRY_ID *= 'https://github.com/esther-poniatowski/anagraphe/schemas/record-registry.v1.schema.yml'*

The absolute `$id` of the schema of the contract, which carries its major version.

### anagraphe_read._targets.registry.contract.REGISTRY_CONTRACT *= 'anagraphe:record-registry@1'*

The contract of the record registry.

### anagraphe_read._targets.registry.contract.REGISTRY_FILE *= 'record-registry.v1.schema.yml'*

The package file of the schema of the contract.

### *class* anagraphe_read._targets.registry.contract.Format

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The format of the file of a record, read from its suffix.

#### MARKDOWN *= 'markdown'*

#### YAML *= 'yaml'*

#### JSON *= 'json'*

#### TOML *= 'toml'*

### anagraphe_read._targets.registry.contract.SUFFIX_FORMATS *= {'.json': Format.JSON, '.md': Format.MARKDOWN, '.toml': Format.TOML, '.yaml': Format.YAML, '.yml': Format.YAML}*

The format of each suffix of a record.

### anagraphe_read._targets.registry.contract.format_of(rel)

Return the format of the file of a record.

* **Raises:**
  [**KeyError**](https://docs.python.org/3/builtins/exceptions.html#KeyError) – If the suffix of the file names no format of a record.

### Examples

```pycon
>>> format_of("notes/a.md"), format_of("persons/b.yaml"), format_of("data/c.json")
(<Format.MARKDOWN: 'markdown'>, <Format.YAML: 'yaml'>, <Format.JSON: 'json'>)
```

### *class* anagraphe_read._targets.registry.contract.Entry(path, format)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The file of one record: its path relative to the root, and its format.

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### format *: Format*

### *class* anagraphe_read._targets.registry.contract.Retirement(date, replaced_by=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A retired identifier: the day of its retirement, and its successor after a rename.

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The day of the retirement, `YYYY-MM-DD`.

#### replaced_by *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The identifier replacing the retired one, None when the record was removed.

### *class* anagraphe_read._targets.registry.contract.RecordRegistry(repository, records, retired)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The content of a record registry.

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### records *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Entry]*

#### retired *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Retirement]*

### *class* anagraphe_read._targets.registry.contract.RegistryProblem(pointer, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A defect of a registry: the JSON Pointer of its value, and why.

#### pointer *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### *class* anagraphe_read._targets.registry.contract.RegistryReading(registry, problems=(), text=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The registry read from a file, None when the file is absent or invalid, and its defects.

#### registry *: RecordRegistry | [None](https://docs.python.org/3/builtins/constants.html#None)*

#### problems *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[RegistryProblem, ...]* *= ()*

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The text of the file, None when the file is absent.

#### *property* exists *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the file of the registry exists.

### anagraphe_read._targets.registry.contract.read_registry(path, rel)

Read the registry at `path`, which the findings name `rel`.

An absent file holds no registry and no defect. A file that cannot be parsed, or that
violates the contract, holds no registry and its defects.

### anagraphe_read._targets.registry.contract.parse_registry(text, rel)

Read the text of a registry, which the findings name `rel`, as a file of the repository or
a file of a selected state.

### anagraphe_read._targets.registry.contract.check_registry(data, rel)

Check the content of a registry against `anagraphe:record-registry@1`.

The schema is checked first, then the rule that no chain of `replaced_by` returns to an
identifier that it has left. Each defect is reported once per JSON Pointer.

### Examples

```pycon
>>> data = {"_schema": REGISTRY_CONTRACT, "repository": "lab", "records": {}, "retired": {
...     "a": {"date": "2026-11-20", "replaced_by": "b"},
...     "b": {"date": "2026-11-21", "replaced_by": "a"}}}
>>> [problem.pointer for problem in check_registry(data, "r.yml")[1]]
['/retired/a/replaced_by', '/retired/b/replaced_by']
```

### anagraphe_read._targets.registry.contract.follow(retired, identifier, live)

Return the successors of a retired identifier up to the first one that `live` accepts.

The chain follows `replaced_by` through the retired identifiers. It returns None when it
ends without a live identifier: at an identifier retired without a successor, at a successor
neither live nor retired, or on a cycle.

### Examples

```pycon
>>> retired = {"a": Retirement("2026-11-20", "b"), "b": Retirement("2026-11-21", "c")}
>>> follow(retired, "a", {"c"}.__contains__)
('b', 'c')
>>> follow(retired, "a", set().__contains__) is None
True
```

<a id="resolution"></a>

## Resolution

The record resolver: the operations `resolve` and `read` on the targets of one root.

`resolve` follows the route of the decision on cross-repository resolution:

1. normalize the target: a target naming the repository of the root, or one of its former
   identifiers, is a local target, which the check of the root resolves in its working tree;
2. select the state of the repository from the context. An identifier that the configuration of a
   state of the context lists under `repository.retired` resolves to the identifier of that
   state, with a warning;
3. read the configuration of Anagraphe at that state, at the place that the key `config` of a
   declared entry names, else at the accepted places, else at the default place
   `resolution.config` of the root; derive the identity of the state from its
   override `repository.id`, else from the name of its remote, and require it to equal the
   identifier naming the state; then read the registry at the path that the configuration names.
   A target naming the repository itself resolves once the identity of the state is verified;
4. look up the identifier in the registry, and follow a chain of `replaced_by` to a live record.

A repository that the context names by its address alone has no state to read. A target naming
the repository itself resolves without a finding, since the configuration of the root declares
that no state is read; a target naming a record of it yields `unknown-repository`, since no
state is selected where the record could be verified.

`read` reads the registered path through the provider, never through a symbolic link, then
verifies that the record parses, holds the identifier of the target and the unit that it names,
and follows a contract that the citing field admits. The schemas of a contract come from the schema
registry of the consumer, since a selected state holds no schema closure. The default identifier of
the record is read through the metadata source that the configuration of the state declares for
its file under `metadata`.

Each failure is a finding whose kind names it, as the table of outcomes of ADR 0009 lists them.
A finding opens on the written target, so a report places it without its locus.

### *class* anagraphe_read._resolution.resolver.Outcome

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Where the resolution of a target ends.

#### LOCAL *= 'local'*

The target names the root, so the check of the root resolves it.

#### REPOSITORY *= 'repository'*

one whose state declares its identifier, or
one that the context names by its address alone, which has no provenance.

* **Type:**
  The target names another repository itself

#### RECORD *= 'record'*

The registry of the state places the record of the target.

#### UNRESOLVED *= 'unresolved'*

A finding stops the resolution.

### *class* anagraphe_read._resolution.resolver.Provenance(repository, commit, path=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where a resolved target lies: its repository, the selected commit, and the record path.

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The registered path of the record, None for a target naming the repository itself.

### *class* anagraphe_read._resolution.resolver.Resolution(target, outcome, findings=(), entry=None, record=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of `resolve`: the target followed to its current names, and its findings.

The findings of a resolved target are warnings of a rename; the finding of an unresolved
target names why it stops.

#### target *: [Target](read-interface.md#anagraphe_read.Target)*

#### outcome *: [Outcome](read-interface.md#anagraphe_read.Outcome)*

#### findings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Finding](read-interface.md#anagraphe_read.Finding), ...]* *= ()*

#### entry *: Entry | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### record *: Entry | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The registered file of the record, for the outcome `record`.

#### *property* provenance *: [Provenance](read-interface.md#anagraphe_read.Provenance) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the repository, the commit and the path of a resolved target, None otherwise.

### *class* anagraphe_read._resolution.resolver.RecordRead(provenance, data, findings=(), record=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of `read`: the bytes of the record with their provenance, and its findings.

#### provenance *: [Provenance](read-interface.md#anagraphe_read.Provenance)*

#### data *: [bytes](https://docs.python.org/3/builtins/stdtypes.html#bytes) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The bytes of the record, None when the provider returns no file.

#### findings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Finding](read-interface.md#anagraphe_read.Finding), ...]* *= ()*

#### record *: Record | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The record parsed from its bytes, None when they are not a readable record.

#### *property* verified *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the record is read and holds the identifier, the unit and an admitted
contract.

### *class* anagraphe_read._resolution.resolver.RecordResolver(context, provider, declarations=None, binding='_schema')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Resolve and read the targets of one root into other repositories.

* **Parameters:**
  * **context** (*ResolutionContext*) – The selected state of each repository that the targets of the root may name.
  * **provider** ([*StateProvider*](read-interface.md#anagraphe_read.StateProvider)) – The reader of the selected states.
  * **declarations** (*Declarations* *or* *None*) – The declarations of the contracts of the schema registry of the consumer, None without
    one.
  * **binding** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The key of a record naming its contract.

#### context *: ResolutionContext*

#### provider *: [StateProvider](read-interface.md#anagraphe_read.StateProvider)*

#### declarations *: Declarations | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '_schema'*

#### resolve(target)

Return the state, and the registered record, of a target.

#### read(resolution, contracts=())

Return the verified bytes of the record of a resolved target.

* **Parameters:**
  * **resolution** ([*anagraphe_read.Resolution*](read-interface.md#anagraphe_read.Resolution)) – The resolution of the target, whose outcome is `record`.
  * **contracts** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The entries of each `x-target-contract` declared on the citing field.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the resolution places no record.

The resolution context of a root: the selected state of each repository that its targets may name.

The context belongs to the root checked by the command, so one commit of a repository resolves
alike in every clone of it. It holds two kinds of entry:

- a derived entry for each submodule of the root. The gitlink in the index selects the commit. The
  address of the submodule in `.gitmodules` is its remote, a relative address being resolved
  against the remote of the root. The identity of the state names the repository: the override
  `repository.id` of the configuration at that commit, read through the provider at the accepted
  places, else at the default place `resolution.config`, else the name of its remote. A gitlink whose state cannot be read, or yields no identity, names no repository,
  and the context keeps it as unnamed, with its remote, so that a fetch can supply its state;
- a declared entry for each repository of the section `resolution` with a commit: its full
  commit, its remote address, the place of its configuration when the entry names one, and, when
  the machine file names one, its local clone.

Each entry also carries the default place `resolution.config`, read in its state only when no
accepted place of the state holds a configuration and the entry names no place of its own.

A repository of the section `resolution` declared without a commit is an address: the context
names the repository and its remote, and selects no state of it, so nothing of the repository is
read, and a local clone named by the machine file is left unused.

A derived and a declared entry of one identifier, or two derived entries of one identifier, stop
the command, since the context would select two states of one repository; a derived entry and an
address of one identifier stop it too, since the address declares that no state is read.

### *class* anagraphe_read._resolution.context.Entry(repository, state, origin, config=None, fallback=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The selected state of one repository, and where the context found it.

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### state *: [State](read-interface.md#anagraphe_read.State)*

#### origin *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`submodule <path>` or `resolution.repositories`.

* **Type:**
  The origin of the entry

#### config *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path of the configuration of Anagraphe in the state, named by the key `config` of a
declared entry and read alone; None to search the accepted places of the state.

#### fallback *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The default place `resolution.config` of the root, read when no accepted place of the
state holds a configuration; None when the root names none.

### *class* anagraphe_read._resolution.context.Unnamed(path, commit, detail, remote=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A submodule whose state at its commit names no repository, and why.

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### remote *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The remote of the submodule, None when `.gitmodules` names no usable address.

### *class* anagraphe_read._resolution.context.Address(repository, remote, origin='resolution.repositories')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A repository that the context names by its address alone, without selecting a state.

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### remote *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### origin *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'resolution.repositories'*

`resolution.repositories`.

* **Type:**
  The origin of the address

### *class* anagraphe_read._resolution.context.ResolutionContext(repository=None, retired=(), entries=<factory>, unnamed=(), addresses=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The repositories that the targets of one root may name: each with its selected state, or
by its address alone.

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The identifier of the root, None when it has no identity.

#### retired *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The former identifiers of the root.

#### entries *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Entry]*

#### unnamed *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Unnamed, ...]* *= ()*

The submodules naming no repository, which leave the context incomplete.

#### addresses *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Address]*

The repositories named by their address alone, whose state the context does not select.

#### states()

Return every state of the context, each with the label that a report names it by: the
entries by their identifier, then the unnamed submodules by their path.

### anagraphe_read._resolution.context.build_context(root, identity, config, provider)

Return the context of the root, its submodules named through the provider.

The identity of the root, None for a root without identity, supplies its identifier and its
former identifiers.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If two entries select states of one repository, a submodule selects a state of a
      repository named by its address alone, or an entry or an address names the root itself.

### anagraphe_read._resolution.context.submodule_remote(url, base)

Return the remote of a submodule: its address, a relative one resolved against the remote of
the root, as Git resolves it; None when no usable address results.

Each `../` removes the last component of the remote of the root, and `./` removes none.

### Examples

```pycon
>>> submodule_remote("../notes.git", "git@github.com:lab/vault.git")
'git@github.com:lab/notes.git'
>>> submodule_remote("../notes.git", "https://github.com/lab/vault.git")
'https://github.com/lab/notes.git'
>>> submodule_remote("./notes.git", "https://github.com/lab/vault")
'https://github.com/lab/vault/notes.git'
>>> submodule_remote("https://h.org/a.git", None)
'https://h.org/a.git'
>>> submodule_remote("../../../x.git", "https://github.com/lab/vault.git") is None
True
```

### *class* anagraphe_read._resolution.context.Unreadable(detail, reading=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Why the configuration of a state cannot be read: the reading of an unavailable state, or a
defect of the file.

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### reading *: [Unavailable](read-interface.md#anagraphe_read.Unavailable) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

### anagraphe_read._resolution.context.STATE_ROOT *= PosixPath('/anagraphe-state')*

The folder at which the files of a state are presented to Hodegos. Hodegos reaches every path
through the port of `StateFiles`, so this folder names no folder of the machine.

### *class* anagraphe_read._resolution.context.StateFiles(provider, state, blobs=<factory>, problem=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The port `FileSystem` of Hodegos over the blobs of one state, read through a provider.

A path names a regular file when the provider reads a blob of mode `file` at it. The bytes
of each such file are kept in `blobs`, so that the configuration is parsed from the bytes
that the discovery saw. A reading that the port cannot answer by a file or by no entry, an
unavailable state, a path leaving the state, or a link, a folder or a submodule at a place, is
recorded in `problem` and answered as no file; the first such reading is kept.

#### provider *: [StateProvider](read-interface.md#anagraphe_read.StateProvider)*

#### state *: [State](read-interface.md#anagraphe_read.State)*

#### blobs *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [bytes](https://docs.python.org/3/builtins/stdtypes.html#bytes)]*

The bytes of each file of the state that the discovery found, keyed by its path in the state.

#### problem *: Unreadable | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Why the configuration of the state cannot be read, None while every reading is answered.

#### is_file(path)

Return whether the state holds a regular file at `path`, below `STATE_ROOT`.

#### read_text(path)

Return the content of the file of the state at `path`, decoded as UTF-8.

* **Raises:**
  * [**OSError**](https://docs.python.org/3/builtins/exceptions.html#OSError) – If the state holds no regular file at `path`.
  * [**UnicodeDecodeError**](https://docs.python.org/3/builtins/exceptions.html#UnicodeDecodeError) – If the content is not UTF-8.

### anagraphe_read._resolution.context.read_configuration(provider, state, place=None, fallback=None)

Return the place and the content of the configuration of Anagraphe at a state, None when
no place of the state holds one.

Hodegos locates the file at the root of the state as it locates it in a working tree: at
`place`, a path relative to the root of the state in its normal form, when the entry of the
state names one, as the option `--config` names a file; else at `anagraphe.yml`, in
`.config/` or in `config/`, as the specification of Hodegos states; else, when none of
these places holds a file, at `fallback`, the default place of the root, in the same form.
Hodegos reads the state through its port `FileSystem`, which `StateFiles` implements
over the provider, so no file of the state is copied to disk. Two configuration files, an
unavailable state, a link, a folder or a submodule at a place, a `place` naming no file, and
a file that is not a YAML mapping in UTF-8 make the configuration unreadable. A `fallback`
naming no file leaves the state without configuration.

The port of a repository-state provider, and the two providers of this release.

A selected state is a full commit of a repository, with the places where a provider may find it:
a remote address and the path of a local clone. A provider reads one path of a state, and returns
its bytes and its mode, or the reason why it cannot:

- the path lies outside the state, which a provider rejects before any read;
- the state holds no file or folder at the path;
- the state is absent from the machine, its access is denied, or its bytes fail the verification
  of the provider.

The in-memory provider serves the states that a test or a conformance case declares. The empty
provider serves no state, and stands in until a provider reads Git trees, caches or bundles.

### *class* anagraphe_read._resolution.provider.Mode

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The kind of entry at a path of a state, as a Git tree records it.

#### FILE *= 'file'*

#### LINK *= 'link'*

#### DIRECTORY *= 'directory'*

#### SUBMODULE *= 'submodule'*

### *class* anagraphe_read._resolution.provider.State(commit, remote=None, clone=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A selected state of a repository: its full commit, and the places of its bytes.

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### remote *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The remote address of the repository, without credentials; None when none is declared.

#### clone *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path of a local clone holding the commit; None when the machine names none.

### *class* anagraphe_read._resolution.provider.Blob(data, mode=Mode.FILE)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The entry at a path of a state: its bytes, empty for a folder, and its mode.

#### data *: [bytes](https://docs.python.org/3/builtins/stdtypes.html#bytes)*

#### mode *: [Mode](read-interface.md#anagraphe_read.Mode)* *= 'file'*

### *class* anagraphe_read._resolution.provider.Missing

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The state holds no entry at the path.

### *class* anagraphe_read._resolution.provider.Escaping

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The path leaves the state, so the provider reads nothing.

### *class* anagraphe_read._resolution.provider.Availability

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a provider cannot read a state at all.

#### ABSENT *= 'absent'*

The machine holds no copy of the state.

#### DENIED *= 'denied'*

The machine holds the state, and its access is denied.

#### INVALID *= 'invalid'*

The bytes of the state fail the verification of the provider.

### *class* anagraphe_read._resolution.provider.Unavailable(availability, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The state cannot be read: the reason, and a detail naming its cause.

#### availability *: [Availability](read-interface.md#anagraphe_read.Availability)*

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

### *type* anagraphe_read._resolution.provider.Reading *= [Blob](read-interface.md#anagraphe_read.Blob) | [Missing](read-interface.md#anagraphe_read.Missing) | [Escaping](read-interface.md#anagraphe_read.Escaping) | [Unavailable](read-interface.md#anagraphe_read.Unavailable)*

The outcome of reading one path of a state.

### *class* anagraphe_read._resolution.provider.StateProvider(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Read the paths of selected states.

#### read(state, path)

Return the entry at `path`, relative to the root of `state`.

### anagraphe_read._resolution.provider.confined(path)

Return a path relative to the root of a state in its normal form, or None when it leaves
the state: an absolute path, an empty path, or a path whose `..` climbs above the root.

### Examples

```pycon
>>> confined("notes/./a.md"), confined("notes/../a.md")
('notes/a.md', 'a.md')
>>> confined("../a.md") is None, confined("/a.md") is None, confined("") is None
(True, True, True)
```

### *class* anagraphe_read._resolution.provider.MemoryProvider(states=<factory>, denied=frozenset({}), invalid=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Serve the states declared in memory, each keyed by its commit.

* **Parameters:**
  * **states** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*Blob*](read-interface.md#anagraphe_read.Blob) *]* *]*) – The entries of each state, keyed by their normal path. A folder holding an entry is
    served as a folder. A path through a symbolic link to a folder escapes the state, since
    the link may lead outside it.
  * **denied** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – The commits whose access is denied.
  * **invalid** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – The commits whose bytes fail the verification.

#### states *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Blob](read-interface.md#anagraphe_read.Blob)]]*

#### denied *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

#### invalid *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

#### read(state, path)

Return the entry at `path` of the declared state.

### *class* anagraphe_read._resolution.provider.EmptyProvider

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Serve no state: every state is absent from the machine.

#### read(state, path)

Return the absence of the state, unless the path leaves it.

The Git provider of ADR 0010: the selected states read from Git object stores.

A state is read from the first store that holds its commit: the clone of its entry, then the cache
of the machine. The cache is one bare Git repository shared by every root of the machine. Its
objects are addressed by their hashes, so the states of several repositories share it safely, and
the state of a submodule enters it before its identity names the repository.

The provider reads the object database, never a working tree. It hashes every object that it reads,
the commit, each tree along the path and the file, and compares the hash with the identifier that
named the object. Therefore, a store returns the bytes of the selected commit or a failure, whatever
its files hold.

The provider never uses the network and never writes a store. The command line of Anagraphe fills
the cache with `anagraphe states fetch`.

### anagraphe_read._resolution.git.CACHE_VARIABLE *= 'ANAGRAPHE_CACHE'*

The environment variable naming the cache, which replaces the folder of the user.

### anagraphe_read._resolution.git.FETCH_COMMAND *= 'anagraphe states fetch'*

The command that fills the cache, named in the detail of an absent state.

### anagraphe_read._resolution.git.TREE_MODES *= {b'100644': Mode.FILE, b'100755': Mode.FILE, b'120000': Mode.LINK, b'160000': Mode.SUBMODULE, b'40000': Mode.DIRECTORY}*

The mode of each kind of entry of a Git tree.

### anagraphe_read._resolution.git.HASHES *= {40: 'sha1', 64: 'sha256'}*

The hash function of an object identifier, by the length of its hexadecimal form.

### anagraphe_read._resolution.git.default_cache(environment=None)

Return the cache of the machine: the folder named by `ANAGRAPHE_CACHE`, else
`anagraphe/states` below the cache folder of the user.

The cache folder of the user is `~/Library/Caches` on macOS, `%LOCALAPPDATA%` on Windows,
and `$XDG_CACHE_HOME` or `~/.cache` elsewhere.

### *class* anagraphe_read._resolution.git.GitProvider(cache=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the selected states from the clone of each entry, then from the cache of the machine.

* **Parameters:**
  **cache** (*Path* *or* *None*) – The bare repository of the cache; None reads the clones alone.

#### cache *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

#### read(state, path)

Return the entry at `path` of the state, from the first store holding its commit.

#### holds(state)

Whether a store of the machine holds the commit of the state and its tree.

The section `resolution` of `anagraphe.yml`, and the machine file of the local clones.

The section declares three optional keys:

- `repositories`, which maps each cited repository identifier, other than those of the
  submodules, to `remote`, an address without credentials, and optionally to `commit`, a full
  commit, which selects the state of the repository. The optional key `config` names the
  configuration of Anagraphe inside that state, by its path relative to the root of the repository;
  without it, the accepted places of the state are searched. An entry without `commit` names the
  repository by its address alone: the context selects no state of it, so the key `config`
  requires `commit`;
- `local`, the path, relative to the root, of the machine file inside the repository;
- `config`, the path of the configuration of Anagraphe in every selected state, relative to the
  root of that state, read only when no accepted place of the state holds one, and replaced by the
  key `config` of an entry for that entry.

The machine file maps a repository identifier to the path of a local clone, relative to the folder
of the file or absolute. Its paths belong to one machine, so no commit records it. The environment
variable `ANAGRAPHE_REPOSITORIES` names a machine file, usually outside the repository, and
replaces the key `local`. A machine file inside the repository must be ignored by Git; a file that
Git would record stops the command. A file named by `local` and absent from the machine maps no
clone, whereas a file named by the variable must exist.

### anagraphe_read._resolution.configuration.SECTION_KEYS *= frozenset({'config', 'local', 'repositories'})*

The keys of the section `resolution`.

### anagraphe_read._resolution.configuration.REPOSITORY_KEYS *= frozenset({'remote'})*

The keys that one declared repository requires.

### anagraphe_read._resolution.configuration.OPTIONAL_REPOSITORY_KEYS *= frozenset({'commit', 'config'})*

`commit` selects its state, and `config`,
which names a place in that state, requires `commit`.

* **Type:**
  The keys that one declared repository may add

### anagraphe_read._resolution.configuration.MACHINE_VARIABLE *= 'ANAGRAPHE_REPOSITORIES'*

The environment variable naming the machine file, which replaces the key `local`.

### anagraphe_read._resolution.configuration.FULL_COMMIT *= re.compile('[0-9a-f]{40}(?:[0-9a-f]{24})?')*

the 40 hexadecimal digits of SHA-1, or the 64 of SHA-256.

* **Type:**
  A full commit

### anagraphe_read._resolution.configuration.REMOTE_SCHEMES *= frozenset({'git', 'http', 'https', 'ssh'})*

The schemes of a remote address in URL form.

### anagraphe_read._resolution.configuration.SCP_FORM *= re.compile('[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:[^/].\*')*

A remote address in the scp form of Git, `user@host:path`.

### *class* anagraphe_read._resolution.configuration.DeclaredRepository(commit, remote, config=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One cited repository as the section declares it: its address, and the state it selects.

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The full commit of the selected state; None when the entry names the repository by its
address alone, without a state.

#### remote *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

#### config *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path of the configuration of Anagraphe in the state, relative to its root, in its
normal form; None to search the accepted places of the state.

### *class* anagraphe_read._resolution.configuration.ResolutionConfig(repositories=<factory>, clones=<factory>, machine_file=None, config=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved section `resolution` of one repository, with the machine file read.

#### repositories *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), DeclaredRepository]*

#### clones *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

The local clone of each repository identifier, read from the machine file.

#### machine_file *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The machine file read, None when none applies.

#### config *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path of the configuration of Anagraphe in every selected state, read when no accepted
place of the state holds one, in its normal form; None when the section names none.

### anagraphe_read._resolution.configuration.parse_section(root, raw, environment=None, field_name='resolution')

Validate the section `resolution`, absent when `raw` is None, and read the machine file.

The variable `ANAGRAPHE_REPOSITORIES` is read from `environment`, the process environment
by default, and applies whether or not the section is declared.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section declares another key, an identifier outside the pattern of
      `repository-id`, an abbreviated commit, a remote address holding credentials or naming a
      local path, a configuration path leaving the repository or the state, a configuration path
      in an entry without commit, or a machine file that Git would record, that cannot be read,
      or that maps a key outside the pattern of `repository-id`.

### anagraphe_read._resolution.configuration.remote_problem(remote)

Return why a value is no remote address without credentials, None when it is one.

An address in URL form uses the scheme https, http, ssh or git. An address of the web holds no
user, since a token is written there; an ssh address may name its user, without a password.
The scp form `user@host:path` of Git is admitted.

### Examples

```pycon
>>> remote_problem("https://github.com/lab/notes.git") is None
True
>>> remote_problem("git@github.com:lab/notes.git") is None
True
>>> remote_problem("https://token@github.com/lab/notes.git")
'holds credentials, which a committed file never records'
>>> remote_problem("/Users/lab/notes")
'names no remote address: write https://host/path, ssh://host/path or user@host:path'
```
