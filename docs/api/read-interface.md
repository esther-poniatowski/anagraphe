<a id="read-interface"></a>

# Read Interface

The module `anagraphe_read` is the public interface of the read distribution `anagraphe-read`; its `__all__` lists every public name.

<a id="module-anagraphe_read"></a>

Read the addressing of Anagraphe: logical targets, repository identities, records and bindings.

The distribution `anagraphe-read` is the Python read side of Anagraphe. A consumer opens a
repository with [`open_repository()`](#anagraphe_read.open_repository), which locates and loads its `anagraphe.yml`, derives its
identity and builds its resolution context, then resolves the logical targets of its records,
walks its records and reads the bindings of its texts through the returned [`RepositoryReader`](#anagraphe_read.RepositoryReader).
The functions of field paths, such as [`parse_field_path()`](#anagraphe_read.parse_field_path) and [`to_pointer()`](#anagraphe_read.to_pointer), convert the
text naming one node of a document to and from a JSON Pointer, as every tool writes it. The
functions of YAML, [`load_yaml()`](#anagraphe_read.load_yaml), [`reads_alike()`](#anagraphe_read.reads_alike) and [`scalar()`](#anagraphe_read.scalar), read a YAML text by
the core schema of YAML 1.2 and write a string that every reader reads alike.

This module is the interface of the distribution, and every name of `__all__` is part of it. The
subpackages and modules whose names open on an underscore are private: their names and their
contents change without a change of the version of the distribution.

### Examples

A tool reads the record that a target names in another repository:

```default
from anagraphe_read import Outcome, Target, open_repository

reader = open_repository(root)
resolution = reader.resolve(Target.parse({"repository": "lab", "id": "ada"}))
if resolution.outcome is Outcome.RECORD:
    read = reader.read(resolution, (("test:person",),))
```

<a id="anagraphe_read.Configuration"></a>

### *class* anagraphe_read.Configuration(targets=None, bindings=None, records=None, resolution=ResolutionConfig(repositories={}, clones={}, machine_file=None, config=None), repository=None, metadata=None, exclusions=None, references=None, indexes=None, document=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The sections of `anagraphe.yml` that the read side reads, None for each section left out.

A repository without a configuration file reads as the empty configuration, `Configuration()`.

<a id="anagraphe_read.Configuration.targets"></a>

#### targets *: TargetConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the records whose targets are read, and their schema registry.

* **Type:**
  The section `targets`

<a id="anagraphe_read.Configuration.bindings"></a>

#### bindings *: BindingConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the key of each role, and the files that must be bound.

* **Type:**
  The section `bindings`

<a id="anagraphe_read.Configuration.records"></a>

#### records *: RecordsConfig | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

the place of the record registry.

* **Type:**
  The section `records`

<a id="anagraphe_read.Configuration.resolution"></a>

#### resolution *: ResolutionConfig* *= ResolutionConfig(repositories={}, clones={}, machine_file=None, config=None)*

The repositories that the targets name besides the submodules, and their local clones.

<a id="anagraphe_read.Configuration.repository"></a>

#### repository *: DeclaredIdentity | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The override of the identifier of the repository and its former identifiers; None when the
section `repository` is left out.

<a id="anagraphe_read.Configuration.metadata"></a>

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from the source that the repository declares for it.

<a id="anagraphe_read.Configuration.exclusions"></a>

#### exclusions *: Exemptions | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The files that every section excludes, declared under `exclude`.

<a id="anagraphe_read.Configuration.references"></a>

#### references *: ReadReferences | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The section `references`, as far as it finds and resolves pointers.

<a id="anagraphe_read.Configuration.indexes"></a>

#### indexes *: IndexReading | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The section `indexes`, as far as it binds the keys of the fields and places the types.

<a id="anagraphe_read.Configuration.document"></a>

#### document *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The mapping read from the file, which also holds the sections of the command line.

<a id="anagraphe_read.Configuration.record_schemas"></a>

#### *property* record_schemas *: RecordSchemas | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the schema registry of the records and their binding key, as the section
`targets` declares them, else as the section `bindings` does; None when neither does.

<a id="anagraphe_read.ConfigurationError"></a>

### *exception* anagraphe_read.ConfigurationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report an invalid Anagraphe configuration with an actionable message.

<a id="anagraphe_read.RepositoryReader"></a>

### *class* anagraphe_read.RepositoryReader(composition)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the identity, targets, records and bindings of one repository.

[`open_repository()`](#anagraphe_read.open_repository) creates a reader for the repository. Each operation reads local files or
the selected states of other repositories through the provider; none writes a file.

<a id="anagraphe_read.RepositoryReader.root"></a>

#### *property* root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

Return the root of the repository, resolved.

<a id="anagraphe_read.RepositoryReader.identity"></a>

#### *property* identity *: [Identity](#anagraphe_read.Identity)*

its identifier, its former identifiers, the
source of the identifier and its problems.

* **Raises:**
  [**ConfigurationError**](#anagraphe_read.ConfigurationError) – If the former identifiers list the derived identifier.
* **Type:**
  Return the identity of the repository

<a id="anagraphe_read.RepositoryReader.configuration"></a>

#### *property* configuration *: [Configuration](#anagraphe_read.Configuration)*

Return the sections of `anagraphe.yml` that the read side reads.

<a id="anagraphe_read.RepositoryReader.roles"></a>

#### *property* roles *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

Return the roles that the section `bindings` declares, none without the section.

<a id="anagraphe_read.RepositoryReader.resolve"></a>

#### resolve(target)

Return the state, and the registered record, of a target.

A target of the repository itself, or of one of its former identifiers, resolves to the
outcome `local`, which the reader resolves in its own working tree.

* **Raises:**
  [**ConfigurationError**](#anagraphe_read.ConfigurationError) – If the resolution context selects two states of one repository, or names the root.

<a id="anagraphe_read.RepositoryReader.read"></a>

#### read(resolution, contracts=())

Return the verified bytes of the record of a resolved target.

* **Parameters:**
  * **resolution** ([*anagraphe_read.Resolution*](#anagraphe_read.Resolution)) – The resolution of the target, whose outcome is `record`.
  * **contracts** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *of* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The entries of each `x-target-contract` declared on the citing field; none admits
    every contract.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the resolution places no record.

<a id="anagraphe_read.RepositoryReader.bindings"></a>

#### bindings(path, role)

Return the values bound to a text for a role, resolved along the directory chain.

* **Parameters:**
  * **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path of the text, relative to the root, written with `/`.
  * **role** ([*Role*](#anagraphe_read.Role)) – The role, with its merge rule.
* **Raises:**
  * [**ConfigurationError**](#anagraphe_read.ConfigurationError) – If the configuration declares no section `bindings`, or no key for the role.
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

<a id="anagraphe_read.RepositoryReader.references"></a>

#### references(path)

Return the pointers written in one file, each resolved to the file that it names.

The syntaxes and the conventions are those of the section `references`, the built-in
ones without it. A candidate naming no file is a pointer only when its syntax reports
unresolved targets, as `anagraphe refs check` decides.

* **Parameters:**
  **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path of the file, relative to the root, written with `/`.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

<a id="anagraphe_read.RepositoryReader.mentions"></a>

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

<a id="anagraphe_read.RepositoryReader.metadata"></a>

#### metadata(path)

Return the metadata of one file, read from the source that the configuration declares.

The source is the frontmatter of a note, the top-level mapping or the declared key paths
of a document, the built-in sources without a declaration. A file that holds no metadata,
or cannot be read, yields an empty mapping.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

<a id="anagraphe_read.RepositoryReader.index_type"></a>

#### index_type(path)

Return the name of the type of the index at a repository-relative path.

The type is the one that the first matching glob of `indexes.index_type_locations`
fixes, else the `index_type` that the index declares when it names a loaded type, else
`indexes.default_index_type`, else the built-in type `plain`. A repository without the
section `indexes` loads no type, so each index takes `plain`. The key `index_type`
belongs to the index itself, so no field key rebinds it.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

<a id="anagraphe_read.RepositoryReader.field_key"></a>

#### field_key(name)

Return the key of the members that holds a field of the index protocol.

The key is the one that `indexes.field_keys` binds, else the name of the field, and
`aliases` for the field `title`. A field that the configuration removes has no key.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the name is no field of the index protocol.

<a id="anagraphe_read.RepositoryReader.metadata_schema"></a>

#### *property* metadata_schema *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the file of the JSON Schema of the metadata of the files, which
`indexes.metadata_schema` names, None without the key.

<a id="anagraphe_read.RepositoryReader.exempt"></a>

#### exempt(path)

Return whether the shared exclusions leave a repository-relative file out.

The shared exclusions are the hidden paths, the top-level `exclude` of the
configuration, and the paths that Git ignores when the configuration says so.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path is absolute, or leaves the repository.

<a id="anagraphe_read.RepositoryReader.binding"></a>

#### *property* binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the key of a record naming its contract, `_schema` by default.

<a id="anagraphe_read.RepositoryReader.schema_registry"></a>

#### *property* schema_registry *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the schema registry through which a record reaches the schema of its contract,
None when the section `targets` declares none.

<a id="anagraphe_read.RepositoryReader.records"></a>

#### records()

Return every record of the repository, in the sorted order of the walk.

The walk excludes the files that the configuration exempts, the record registry, and the
files of nested repositories.

* **Raises:**
  [**ConfigurationError**](#anagraphe_read.ConfigurationError) – If the configuration declares no section `targets`.

<a id="anagraphe_read.RecordFile"></a>

### *class* anagraphe_read.RecordFile(path, contract, data, identifier=None, problem=None, root=PosixPath('.'))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A record of the repository read as a file: its path, the contract that it names, its data.

<a id="anagraphe_read.RecordFile.path"></a>

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The path of the file, relative to the root, written with `/`.

<a id="anagraphe_read.RecordFile.contract"></a>

#### contract *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The value of the binding key of the record, None when the record names no contract.

<a id="anagraphe_read.RecordFile.data"></a>

#### data *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The frontmatter of a note, or the top-level mapping of a document; empty when it holds none.

<a id="anagraphe_read.RecordFile.identifier"></a>

#### identifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The identifier of the record when its schema declares the field by `x-identifier` and the
record holds a string there, None otherwise.

<a id="anagraphe_read.RecordFile.problem"></a>

#### problem *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Why the record cannot be read, None when it can.

<a id="anagraphe_read.RecordFile.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)* *= PosixPath('.')*

<a id="anagraphe_read.RecordFile.position"></a>

#### position(path)

Return the line and the column, from 1, where the node at a positional path opens.

A step that leaves the data, such as the name of a missing field, stops at the closest
existing ancestor. The data as a whole, and a file that cannot be composed, have no
position.

<a id="anagraphe_read.Mention"></a>

### *class* anagraphe_read.Mention(source, line, column, raw, syntax, region, target, readings)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One path written in a file, in a syntax or bare, and the paths of the repository that it
may name.

A mention is any target that a syntax finds, whether or not a file lies there and whatever the
strictness of the syntax, or a bare path of any text file, as `anagraphe move` rewrites it.

<a id="anagraphe_read.Mention.source"></a>

#### source *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative POSIX path of the file holding the mention.

<a id="anagraphe_read.Mention.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the mention, counted from 1.

<a id="anagraphe_read.Mention.column"></a>

#### column *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The column of the first character of the mention, counted from 1, in code points.

<a id="anagraphe_read.Mention.raw"></a>

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The mention as written, with its fragment.

<a id="anagraphe_read.Mention.syntax"></a>

#### syntax *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The syntax that found it, as for [`Pointer`](#anagraphe_read.Pointer), or `bare` for a bare path.

<a id="anagraphe_read.Mention.region"></a>

#### region *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`metadata` or `content`, as for [`Pointer`](#anagraphe_read.Pointer).

<a id="anagraphe_read.Mention.target"></a>

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The repository-relative POSIX path of the file or the folder named, when one exists.

<a id="anagraphe_read.Mention.readings"></a>

#### readings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

the target alone when it
exists; otherwise every reading that a move tries, from the folder of the file, from the root,
from each base folder and from each folder searched by LaTeX, without repetition. Empty for a
mention whose every reading leaves the repository.

* **Type:**
  The repository-relative POSIX paths that the mention may name

<a id="anagraphe_read.Pointer"></a>

### *class* anagraphe_read.Pointer(source, line, column, raw, syntax, region, target, named=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One target written in a file, and the file of the repository that it names.

<a id="anagraphe_read.Pointer.source"></a>

#### source *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative POSIX path of the file holding the pointer.

<a id="anagraphe_read.Pointer.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the target, counted from 1.

<a id="anagraphe_read.Pointer.column"></a>

#### column *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The column of the first character of the target, counted from 1, in code points.

<a id="anagraphe_read.Pointer.raw"></a>

#### raw *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The target as written.

<a id="anagraphe_read.Pointer.syntax"></a>

#### syntax *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The syntax that found it, either `markdown`, `wikilink`, `code`, `latex`, or a syntax
declared under `references.syntaxes`.

<a id="anagraphe_read.Pointer.region"></a>

#### region *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`metadata` when the target lies where the source of the file writes its metadata, such as a
frontmatter, `content` otherwise.

<a id="anagraphe_read.Pointer.target"></a>

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The repository-relative POSIX path of the file named, without fragment; None when the target
names no file of the repository, carries a URL scheme, or lies outside it.

<a id="anagraphe_read.Pointer.named"></a>

#### named *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The repository-relative POSIX path that the target names under the conventions of the
repository, whether or not a file lies there. For an existing file, it equals `target`.
Otherwise, it is the path read under the first admitted style that applies, such as the path
from the folder of the citing file for a relative link, normalized, or the path from the root
for a root link. None for a URL, a path that leaves the repository, or a shortest-path link,
such as a wikilink, that names no existing file.

<a id="anagraphe_read.open_repository"></a>

### anagraphe_read.open_repository(root, \*, config=None, provider=None)

Return a reader for the repository at `root`.

The configuration is the file `config`, read from the current folder, else the file
`anagraphe.yml` that Hodegos locates at one place of the root: the root itself, its subfolder
`.config/`, or its subfolder `config/`. A root holding no file
at these places opens with the empty configuration, so that its submodules still resolve. The
provider reads the selected states of other repositories, [`git_provider()`](#anagraphe_read.git_provider) by default.

* **Raises:**
  [**ConfigurationError**](#anagraphe_read.ConfigurationError) – If the configuration is invalid, if `config` names no file, or if two places of the root
      hold a file.

<a id="anagraphe_read.Finding"></a>

### *class* anagraphe_read.Finding(kind, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One finding on a target: its kind, and its detail opening on the written target.

<a id="anagraphe_read.Finding.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.Finding.detail"></a>

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.Identity"></a>

### *class* anagraphe_read.Identity(id, source, retired=(), problems=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The identity of a repository, the source of its identifier, and its warnings.

<a id="anagraphe_read.Identity.id"></a>

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The identifier, None when the repository has no identity.

<a id="anagraphe_read.Identity.source"></a>

#### source *: IdentitySource*

<a id="anagraphe_read.Identity.retired"></a>

#### retired *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The former identifiers of the repository.

<a id="anagraphe_read.Identity.problems"></a>

#### problems *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IdentityProblem, ...]* *= ()*

<a id="anagraphe_read.InvalidTarget"></a>

### *exception* anagraphe_read.InvalidTarget(reason, detail)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a value that is not a logical target, with the reason of the first failed check.

<a id="anagraphe_read.Outcome"></a>

### *class* anagraphe_read.Outcome

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Where the resolution of a target ends.

<a id="anagraphe_read.Outcome.LOCAL"></a>

#### LOCAL *= 'local'*

The target names the root, so the check of the root resolves it.

<a id="anagraphe_read.Outcome.REPOSITORY"></a>

#### REPOSITORY *= 'repository'*

one whose state declares its identifier, or
one that the context names by its address alone, which has no provenance.

* **Type:**
  The target names another repository itself

<a id="anagraphe_read.Outcome.RECORD"></a>

#### RECORD *= 'record'*

The registry of the state places the record of the target.

<a id="anagraphe_read.Outcome.UNRESOLVED"></a>

#### UNRESOLVED *= 'unresolved'*

A finding stops the resolution.

<a id="anagraphe_read.Provenance"></a>

### *class* anagraphe_read.Provenance(repository, commit, path=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where a resolved target lies: its repository, the selected commit, and the record path.

<a id="anagraphe_read.Provenance.repository"></a>

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.Provenance.commit"></a>

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.Provenance.path"></a>

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The registered path of the record, None for a target naming the repository itself.

<a id="anagraphe_read.RecordRead"></a>

### *class* anagraphe_read.RecordRead(provenance, data, findings=(), record=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of `read`: the bytes of the record with their provenance, and its findings.

<a id="anagraphe_read.RecordRead.provenance"></a>

#### provenance *: [Provenance](#anagraphe_read.Provenance)*

<a id="anagraphe_read.RecordRead.data"></a>

#### data *: [bytes](https://docs.python.org/3/builtins/stdtypes.html#bytes) | [None](https://docs.python.org/3/builtins/constants.html#None)*

The bytes of the record, None when the provider returns no file.

<a id="anagraphe_read.RecordRead.findings"></a>

#### findings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Finding](#anagraphe_read.Finding), ...]* *= ()*

<a id="anagraphe_read.RecordRead.record"></a>

#### record *: Record | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The record parsed from its bytes, None when they are not a readable record.

<a id="anagraphe_read.RecordRead.verified"></a>

#### *property* verified *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the record is read and holds the identifier, the unit and an admitted
contract.

<a id="anagraphe_read.Resolution"></a>

### *class* anagraphe_read.Resolution(target, outcome, findings=(), entry=None, record=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of `resolve`: the target followed to its current names, and its findings.

The findings of a resolved target are warnings of a rename; the finding of an unresolved
target names why it stops.

<a id="anagraphe_read.Resolution.target"></a>

#### target *: [Target](#anagraphe_read.Target)*

<a id="anagraphe_read.Resolution.outcome"></a>

#### outcome *: [Outcome](#anagraphe_read.Outcome)*

<a id="anagraphe_read.Resolution.findings"></a>

#### findings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Finding](#anagraphe_read.Finding), ...]* *= ()*

<a id="anagraphe_read.Resolution.entry"></a>

#### entry *: Entry | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe_read.Resolution.record"></a>

#### record *: Entry | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The registered file of the record, for the outcome `record`.

<a id="anagraphe_read.Resolution.provenance"></a>

#### *property* provenance *: [Provenance](#anagraphe_read.Provenance) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the repository, the commit and the path of a resolved target, None otherwise.

<a id="anagraphe_read.Target"></a>

### *class* anagraphe_read.Target(repository=None, id=None, unit=None)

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

<a id="anagraphe_read.Target.repository"></a>

#### repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe_read.Target.id"></a>

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe_read.Target.unit"></a>

#### unit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe_read.Target.parse"></a>

#### *classmethod* parse(value)

Read a target from its written form.

* **Raises:**
  [**InvalidTarget**](#anagraphe_read.InvalidTarget) – If the value is not a mapping, holds another key, names neither a record nor a
      repository, holds a unit without a record, or holds a component outside its pattern.

<a id="anagraphe_read.Target.names_repository"></a>

#### *property* names_repository *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the target names a repository itself, rather than a record of it.

<a id="anagraphe_read.Target.normalized"></a>

#### normalized(repository)

Return the target with its repository filled by the repository holding the citing file;
unchanged when that repository declares no identifier.

<a id="anagraphe_read.Target.as_mapping"></a>

#### as_mapping()

Return the written form of the target, without its absent keys.

<a id="anagraphe_read.Binding"></a>

### *class* anagraphe_read.Binding(role, values, declarations)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The values bound to a text for a role, with the declarations that supply them.

<a id="anagraphe_read.Binding.role"></a>

#### role *: [Role](#anagraphe_read.Role)*

<a id="anagraphe_read.Binding.values"></a>

#### values *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

<a id="anagraphe_read.Binding.declarations"></a>

#### declarations *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Declaration, ...]*

the nearest one under `override`, every one from
the root down to the text under `union`; empty for an unbound text.

* **Type:**
  The declarations that supply the values

<a id="anagraphe_read.Binding.bound"></a>

#### *property* bound *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the text is bound to at least one value.

<a id="anagraphe_read.Merge"></a>

### *class* anagraphe_read.Merge

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

How the declarations of one role along the directory chain combine.

<a id="anagraphe_read.Merge.OVERRIDE"></a>

#### OVERRIDE *= 'override'*

The declaration nearest to the text replaces every farther one.

<a id="anagraphe_read.Merge.UNION"></a>

#### UNION *= 'union'*

The values of every declaration join, from the root down to the text, each value once.

<a id="anagraphe_read.Role"></a>

### *class* anagraphe_read.Role(name, merge=Merge.OVERRIDE)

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

<a id="anagraphe_read.Role.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.Role.merge"></a>

#### merge *: [Merge](#anagraphe_read.Merge)* *= 'override'*

<a id="anagraphe_read.Availability"></a>

### *class* anagraphe_read.Availability

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a provider cannot read a state at all.

<a id="anagraphe_read.Availability.ABSENT"></a>

#### ABSENT *= 'absent'*

The machine holds no copy of the state.

<a id="anagraphe_read.Availability.DENIED"></a>

#### DENIED *= 'denied'*

The machine holds the state, and its access is denied.

<a id="anagraphe_read.Availability.INVALID"></a>

#### INVALID *= 'invalid'*

The bytes of the state fail the verification of the provider.

<a id="anagraphe_read.Blob"></a>

### *class* anagraphe_read.Blob(data, mode=Mode.FILE)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The entry at a path of a state: its bytes, empty for a folder, and its mode.

<a id="anagraphe_read.Blob.data"></a>

#### data *: [bytes](https://docs.python.org/3/builtins/stdtypes.html#bytes)*

<a id="anagraphe_read.Blob.mode"></a>

#### mode *: [Mode](#anagraphe_read.Mode)* *= 'file'*

<a id="anagraphe_read.Escaping"></a>

### *class* anagraphe_read.Escaping

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The path leaves the state, so the provider reads nothing.

<a id="anagraphe_read.MemoryProvider"></a>

### *class* anagraphe_read.MemoryProvider(states=<factory>, denied=frozenset({}), invalid=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Serve the states declared in memory, each keyed by its commit.

* **Parameters:**
  * **states** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*Blob*](#anagraphe_read.Blob) *]* *]*) – The entries of each state, keyed by their normal path. A folder holding an entry is
    served as a folder. A path through a symbolic link to a folder escapes the state, since
    the link may lead outside it.
  * **denied** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – The commits whose access is denied.
  * **invalid** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – The commits whose bytes fail the verification.

<a id="anagraphe_read.MemoryProvider.states"></a>

#### states *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Blob](#anagraphe_read.Blob)]]*

<a id="anagraphe_read.MemoryProvider.denied"></a>

#### denied *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

<a id="anagraphe_read.MemoryProvider.invalid"></a>

#### invalid *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

<a id="anagraphe_read.MemoryProvider.read"></a>

#### read(state, path)

Return the entry at `path` of the declared state.

<a id="anagraphe_read.Missing"></a>

### *class* anagraphe_read.Missing

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The state holds no entry at the path.

<a id="anagraphe_read.Mode"></a>

### *class* anagraphe_read.Mode

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The kind of entry at a path of a state, as a Git tree records it.

<a id="anagraphe_read.Mode.FILE"></a>

#### FILE *= 'file'*

<a id="anagraphe_read.Mode.LINK"></a>

#### LINK *= 'link'*

<a id="anagraphe_read.Mode.DIRECTORY"></a>

#### DIRECTORY *= 'directory'*

<a id="anagraphe_read.Mode.SUBMODULE"></a>

#### SUBMODULE *= 'submodule'*

<a id="anagraphe_read.Reading"></a>

### *type* anagraphe_read.Reading *= [Blob](#anagraphe_read.Blob) | [Missing](#anagraphe_read.Missing) | [Escaping](#anagraphe_read.Escaping) | [Unavailable](#anagraphe_read.Unavailable)*

<a id="anagraphe_read.State"></a>

### *class* anagraphe_read.State(commit, remote=None, clone=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A selected state of a repository: its full commit, and the places of its bytes.

<a id="anagraphe_read.State.commit"></a>

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.State.remote"></a>

#### remote *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The remote address of the repository, without credentials; None when none is declared.

<a id="anagraphe_read.State.clone"></a>

#### clone *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The path of a local clone holding the commit; None when the machine names none.

<a id="anagraphe_read.StateProvider"></a>

### *class* anagraphe_read.StateProvider(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Read the paths of selected states.

<a id="anagraphe_read.StateProvider.read"></a>

#### read(state, path)

Return the entry at `path`, relative to the root of `state`.

<a id="anagraphe_read.Unavailable"></a>

### *class* anagraphe_read.Unavailable(availability, detail)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The state cannot be read: the reason, and a detail naming its cause.

<a id="anagraphe_read.Unavailable.availability"></a>

#### availability *: [Availability](#anagraphe_read.Availability)*

<a id="anagraphe_read.Unavailable.detail"></a>

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe_read.git_provider"></a>

### anagraphe_read.git_provider(cache=None)

Return the Git provider of ADR 0010, which reads the clone of each state, then the cache.

The cache is the folder named by the variable `ANAGRAPHE_CACHE`, else `anagraphe/states`
below the cache folder of the user, unless `cache` names another bare repository. The
provider reads offline; `anagraphe states fetch` fills the cache.

<a id="anagraphe_read.FieldPathError"></a>

### *exception* anagraphe_read.FieldPathError(text, reason, offset)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a text that is not a field path, with the reason and the offset of its defect.

<a id="anagraphe_read.FieldPathReason"></a>

### *class* anagraphe_read.FieldPathReason

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a text is not a field path, or not a field-path pattern.

<a id="anagraphe_read.FieldPathReason.EMPTY_KEY"></a>

#### EMPTY_KEY *= 'empty-key'*

<a id="anagraphe_read.FieldPathReason.INVALID_CHARACTER"></a>

#### INVALID_CHARACTER *= 'invalid-character'*

<a id="anagraphe_read.FieldPathReason.WILDCARD"></a>

#### WILDCARD *= 'wildcard'*

<a id="anagraphe_read.FieldPathReason.UNCLOSED_BRACKET"></a>

#### UNCLOSED_BRACKET *= 'unclosed-bracket'*

<a id="anagraphe_read.FieldPathReason.INVALID_INDEX"></a>

#### INVALID_INDEX *= 'invalid-index'*

<a id="anagraphe_read.FieldPathReason.INVALID_QUOTED_KEY"></a>

#### INVALID_QUOTED_KEY *= 'invalid-quoted-key'*

<a id="anagraphe_read.FieldPathReason.INVALID_BRACKET"></a>

#### INVALID_BRACKET *= 'invalid-bracket'*

<a id="anagraphe_read.PointerError"></a>

### *exception* anagraphe_read.PointerError(text, reason, offset)

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report a JSON Pointer that converts to no field path, with the reason and its offset.

<a id="anagraphe_read.PointerReason"></a>

### *class* anagraphe_read.PointerReason

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

Why a JSON Pointer converts to no field path within a document.

<a id="anagraphe_read.PointerReason.NOT_A_POINTER"></a>

#### NOT_A_POINTER *= 'not-a-pointer'*

<a id="anagraphe_read.PointerReason.INVALID_ESCAPE"></a>

#### INVALID_ESCAPE *= 'invalid-escape'*

<a id="anagraphe_read.PointerReason.INVALID_INDEX"></a>

#### INVALID_INDEX *= 'invalid-index'*

<a id="anagraphe_read.PointerReason.INDEX_OUT_OF_RANGE"></a>

#### INDEX_OUT_OF_RANGE *= 'index-out-of-range'*

<a id="anagraphe_read.PointerReason.NO_NODE"></a>

#### NO_NODE *= 'no-node'*

<a id="anagraphe_read.Wildcard"></a>

### *class* anagraphe_read.Wildcard

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

A wildcard of a field-path pattern, by its written form.

<a id="anagraphe_read.Wildcard.ITEM"></a>

#### ITEM *= '[\*]'*

<a id="anagraphe_read.Wildcard.KEY"></a>

#### KEY *= '\*'*

<a id="anagraphe_read.expand"></a>

### anagraphe_read.expand(pattern, document)

Return the field paths of the nodes of a document that a pattern names, in document order.

### Examples

```pycon
>>> document = {'subject': {'parts': [{'symbol': 'L'}, {'symbol': 'G'}]}}
>>> [print_field_path(path) for path in expand(
...     parse_field_path_pattern('subject.parts[*].symbol'), document)]
['subject.parts[0].symbol', 'subject.parts[1].symbol']
```

<a id="anagraphe_read.from_pointer"></a>

### anagraphe_read.from_pointer(text, document)

Return the field path of a JSON Pointer within a document.

A token is a position exactly when its parent node is a sequence, and it then names
an item of that sequence in canonical decimal. A token below a mapping is a key, present or
absent. A token descending from an absent key or from a scalar fails, since its node, and thus
its kind, is unknown.

* **Raises:**
  [**PointerError**](#anagraphe_read.PointerError) – If the text is no JSON Pointer, holds an invalid escape, or names a position or a node that
      the document does not hold, at the offset of the escape or of the slash opening the token.

### Examples

```pycon
>>> from_pointer('/items/0', {'items': ['x']}), from_pointer('/items/0', {'items': {'0': 'x'}})
(('items', 0), ('items', '0'))
>>> from_pointer('/about/id', {'about': {}})
('about', 'id')
```

<a id="anagraphe_read.is_field_path"></a>

### anagraphe_read.is_field_path(text)

Whether a value is a field path, as the definition `field-path` admits it.

<a id="anagraphe_read.is_field_path_pattern"></a>

### anagraphe_read.is_field_path_pattern(text)

Whether a value is a field-path pattern, as the definition `field-path-pattern` admits it.

<a id="anagraphe_read.match_nodes"></a>

### anagraphe_read.match_nodes(pattern, document)

Return each node of a document that a pattern names, with its field path, in document order.

A key names the value of a mapping holding it, a position the item of a sequence holding it,
`*` every value of a mapping under a string key, and `[*]` every item of a sequence.

### Examples

```pycon
>>> match_nodes(parse_field_path_pattern('a[*]'), {'a': ['x', 'y']})
[(('a', 0), 'x'), (('a', 1), 'y')]
```

<a id="anagraphe_read.parse_field_path"></a>

### anagraphe_read.parse_field_path(text)

Return the segments of a field path.

* **Raises:**
  [**FieldPathError**](#anagraphe_read.FieldPathError) – If the text is not a field path, at the first defect from the left.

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

<a id="anagraphe_read.parse_field_path_pattern"></a>

### anagraphe_read.parse_field_path_pattern(text)

Return the segments of a field-path pattern, its wildcards included.

### Examples

```pycon
>>> parse_field_path_pattern('terms.*.label') == ('terms', ANY_KEY, 'label')
True
```

<a id="anagraphe_read.pointer_tokens"></a>

### anagraphe_read.pointer_tokens(text)

Return the tokens of a JSON Pointer, each unescaped: `~1` read as `/`, then `~0` as
`~`.

* **Raises:**
  [**PointerError**](#anagraphe_read.PointerError) – If the text is neither empty nor opens on `/`, or holds a `~` followed by neither `0`
      nor `1`.

### Examples

```pycon
>>> pointer_tokens('/a~1b/c~01d/')
('a/b', 'c~1d', '')
```

<a id="anagraphe_read.print_field_path"></a>

### anagraphe_read.print_field_path(segments)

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

<a id="anagraphe_read.to_pointer"></a>

### anagraphe_read.to_pointer(path)

Return the JSON Pointer of a field path, converted segment by segment.

### Examples

```pycon
>>> to_pointer(parse_field_path('items[2].name'))
'/items/2/name'
>>> to_pointer(('a/b', 'c~1d', ''))
'/a~1b/c~01d/'
```

<a id="anagraphe_read.load_yaml"></a>

### anagraphe_read.load_yaml(text)

Return the data of one YAML document, each plain scalar read by the core schema of YAML 1.2.

* **Parameters:**
  **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The text of the document.
* **Returns:**
  The data: None, a boolean, an integer, a float, a string, a list or a dictionary.
* **Return type:**
  Any
* **Raises:**
  **yaml.YAMLError** – If the text is not one YAML document, an explicit tag lies outside the core schema or names
      a value outside its type, or the name of an anchor or an alias holds a character that
      PyYAML and YAML 1.2 read apart.

### Examples

```pycon
>>> load_yaml("a: on\nb: 2026-12-01\nc: 0o17\nd: 017\ne: true\n")
{'a': 'on', 'b': '2026-12-01', 'c': 15, 'd': 17, 'e': True}
```

<a id="anagraphe_read.reads_alike"></a>

### anagraphe_read.reads_alike(text)

Return whether a plain scalar reads as the same type and value under the core schema of YAML
1.2 and under each source of the YAML 1.1 types, as the YAML scalars specification states.

The two sources are the type repository and PyYAML, so `y` reads apart by the repository,
and `1.5_0` and `-.5` read apart by PyYAML. A day `YYYY-MM-DD`, and a moment
`YYYY-MM-DDThh:mm:ss` with a numeric offset `+hh:mm` or `-hh:mm` or none, read alike when
they name a valid date, by the exemption of the specification. Any other timestamp of YAML 1.1
reads apart.

* **Parameters:**
  **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The text of one plain scalar, as a file writes it without quotes.
* **Returns:**
  True when a writer may write the string plain, as far as its type is concerned.
* **Return type:**
  [bool](https://docs.python.org/3/builtins/functions.html#bool)

### Examples

```pycon
>>> [reads_alike(text) for text in ("on", "n", "10:00", "017", "0o17", "1_000", "1e5")]
[False, False, False, False, False, False, False]
>>> [reads_alike(text) for text in ("-.5", "1.5_0", "<<", "=", "2026-12-31 10:00:00")]
[False, False, False, False, False]
>>> [reads_alike(text) for text in ("0x1F", ".inf", ".nan", "true", "12", "1.5", "lab")]
[True, True, True, True, True, True, True]
>>> [reads_alike(text) for text in (".", "..", "1.2.3")]
[True, True, True]
>>> reads_alike("2026-12-01"), reads_alike("2026-12-31T10:00:00+01:00")
(True, True)
>>> reads_alike("2026-12-31T10:00:00Z"), reads_alike("2026-02-30")
(False, False)
```

<a id="anagraphe_read.scalar"></a>

### anagraphe_read.scalar(text, \*, flow=True)

Return the written form of a string, as a key or a value of a YAML file.

The string stays plain when the core schema reads it as a string, when [`reads_alike()`](#anagraphe_read.reads_alike)
holds for it, and when its characters meet the conditions of the specification on a plain
string, those of a flow collection included unless `flow` is false. Otherwise, it is written
in single quotes, or in double quotes with the escapes of JSON when it holds a line break, a
byte order mark or a character outside the printable set of YAML.

* **Parameters:**
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – The string to write.
  * **flow** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the string may be written inside a flow collection, between brackets or braces.
    The default holds in every position; a writer of block collections only passes false, so
    that a comma or a bracket does not quote the string.
* **Returns:**
  The text of the scalar, which every reader of YAML 1.1 or of the core schema reads as the
  string.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

### Examples

```pycon
>>> scalar("lab"), scalar("on"), scalar("017"), scalar("a, b"), scalar("'a'")
('lab', "'on'", "'017'", "'a, b'", "'''a'''")
>>> print(scalar("two\nlines"))
"two\nlines"
>>> scalar("2026-12-01"), scalar("")
('2026-12-01', "''")
>>> scalar("a, b", flow=False), scalar("[x]", flow=False), scalar("on", flow=False)
('a, b', "'[x]'", "'on'")
>>> scalar("?x", flow=False), scalar("?x"), scalar("a:b"), scalar("a: b")
('?x', "'?x'", 'a:b', "'a: b'")
```

<a id="anagraphe_read.addressing_schema"></a>

### anagraphe_read.addressing_schema()

Return a copy of the resource `addressing.v1`, whose `$id` is `ADDRESSING_ID`.

A consumer registers the resource under its `$id` in the schema registry of its validator, so
that a schema referencing the definition `target` resolves without a network access.

### Examples

```pycon
>>> addressing_schema()["$id"].endswith("addressing.v1.schema.yml")
True
```

<a id="anagraphe_read.AMBIGUOUS_UNIT"></a>

### anagraphe_read.AMBIGUOUS_UNIT *= 'ambiguous-unit'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.ESCAPING_TARGET_PATH"></a>

### anagraphe_read.ESCAPING_TARGET_PATH *= 'escaping-target-path'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.IDENTITY_DISAGREEMENT"></a>

### anagraphe_read.IDENTITY_DISAGREEMENT *= 'identity-disagreement'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.INVALID_RECORD_REGISTRY"></a>

### anagraphe_read.INVALID_RECORD_REGISTRY *= 'invalid-record-registry'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.INVALID_TARGET_REPOSITORY"></a>

### anagraphe_read.INVALID_TARGET_REPOSITORY *= 'invalid-target-repository'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.INVALID_TARGET_STATE"></a>

### anagraphe_read.INVALID_TARGET_STATE *= 'invalid-target-state'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.LINKED_TARGET_PATH"></a>

### anagraphe_read.LINKED_TARGET_PATH *= 'linked-target-path'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.RENAMED_REPOSITORY"></a>

### anagraphe_read.RENAMED_REPOSITORY *= 'renamed-repository'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.RENAMED_TARGET"></a>

### anagraphe_read.RENAMED_TARGET *= 'renamed-target'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.RETIRED_REPOSITORY_MANIFEST"></a>

### anagraphe_read.RETIRED_REPOSITORY_MANIFEST *= 'retired-repository-manifest'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.RETIRED_TARGET"></a>

### anagraphe_read.RETIRED_TARGET *= 'retired-target'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.STALE_TARGET_REGISTRY"></a>

### anagraphe_read.STALE_TARGET_REGISTRY *= 'stale-target-registry'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.TARGET_CONTRACT_MISMATCH"></a>

### anagraphe_read.TARGET_CONTRACT_MISMATCH *= 'target-contract-mismatch'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNBOUND_TARGET"></a>

### anagraphe_read.UNBOUND_TARGET *= 'unbound-target'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNKNOWN_RECORD"></a>

### anagraphe_read.UNKNOWN_RECORD *= 'unknown-record'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNKNOWN_REPOSITORY"></a>

### anagraphe_read.UNKNOWN_REPOSITORY *= 'unknown-repository'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNKNOWN_UNIT"></a>

### anagraphe_read.UNKNOWN_UNIT *= 'unknown-unit'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNREADABLE_RECORD"></a>

### anagraphe_read.UNREADABLE_RECORD *= 'unreadable-record'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNREADABLE_TARGET_STATE"></a>

### anagraphe_read.UNREADABLE_TARGET_STATE *= 'unreadable-target-state'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.UNVERIFIED_TARGET"></a>

### anagraphe_read.UNVERIFIED_TARGET *= 'unverified-target'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.ADDRESSING_ID"></a>

### anagraphe_read.ADDRESSING_ID *= 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.

<a id="anagraphe_read.IMPLEMENTED_SPECIFICATION"></a>

### anagraphe_read.IMPLEMENTED_SPECIFICATION *= mappingproxy({'addressing': 'https://github.com/esther-poniatowski/anagraphe/schemas/addressing.v1.schema.yml', 'registry': 'anagraphe:record-registry@1'})*

<a id="anagraphe_read.__version__"></a>

### anagraphe_read.\_\_version_\_ *= '0.20.0'*

str(object=’’) -> str
str(bytes_or_buffer[, encoding[, errors]]) -> str

Create a new string object from the given object. If encoding or
errors is specified, then the object must expose a data buffer
that will be decoded using the given encoding and error handler.
Otherwise, returns the result of object._\_str_\_() (if defined)
or repr(object).
encoding defaults to sys.getdefaultencoding().
errors defaults to ‘strict’.
