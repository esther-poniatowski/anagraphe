<a id="command-line"></a>

# Command Line

The package `anagraphe` holds the command line. Its modules are internal to the distribution `anagraphe`.

<a id="module-anagraphe"></a>

<a id="package-overview"></a>

## Package Overview

Generate repository indexes from record metadata, and keep the pointers between files valid.

<a id="module-anagraphe.configuration"></a>

<a id="composition"></a>

## Composition

The configuration of a repository for the command line: the sections of the read side, composed
by the read distribution, and the sections of the commands that write.

The read distribution locates `anagraphe.yml` through Hodegos, checks its format and its top-level keys, and
parses the sections `targets`, `records`, `bindings`, `resolution` and `repository`, as
`anagraphe_read._configuration` states. Its composition, `anagraphe_read._repository.compose()`,
builds the identity of the repository, the walk of its records, its resolution context and its
resolvers. The command line adds two sections, parsed from the same file:

- `indexes`, parsed by [`anagraphe.indexes.configuration`](#module-anagraphe.indexes.configuration);
- `references`, parsed by [`anagraphe.references.configuration`](#module-anagraphe.references.configuration).

Hodegos resolves the root of a command: the folder given by `--root`, else by the variable
`ANAGRAPHE_ROOT`, else the nearest folder, from the current one upwards, that holds the file at
one of its places, else the current folder. A command requires one section among `indexes`, `references`,
`bindings`, `targets` and `records`. A section left out disables its subpackage, so a
repository adopts each one apart. When the sections `indexes` and `targets` are both declared, a
nested group of an index designates a parent by the identifier that the targets resolve, so
`x-identifier` applies there too.

<a id="anagraphe.configuration.SECTIONS"></a>

### anagraphe.configuration.SECTIONS *= ('indexes', 'references', 'bindings', 'targets', 'records')*

The sections of `anagraphe.yml` that enable a command, one per capability.

<a id="anagraphe.configuration.RepositoryConfig"></a>

### *class* anagraphe.configuration.RepositoryConfig(reading, indexes=None, references=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved configuration of one repository, None for each section left out.

The sections of the read side, and the objects built from them, come from the composition of
the read distribution.

<a id="anagraphe.configuration.RepositoryConfig.reading"></a>

#### reading *: Composition*

its sections, the identity and the resolvers.

* **Type:**
  The composition of the read side

<a id="anagraphe.configuration.RepositoryConfig.indexes"></a>

#### indexes *: [IndexConfig](#anagraphe.indexes.configuration.IndexConfig) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.configuration.RepositoryConfig.references"></a>

#### references *: [ReferenceConfig](#anagraphe.references.configuration.ReferenceConfig) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.configuration.RepositoryConfig.bindings"></a>

#### *property* bindings *: BindingConfig | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the section `bindings`.

<a id="anagraphe.configuration.RepositoryConfig.targets"></a>

#### *property* targets *: TargetConfig | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the section `targets`.

<a id="anagraphe.configuration.RepositoryConfig.records"></a>

#### *property* records *: RecordsConfig | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the section `records`.

<a id="anagraphe.configuration.RepositoryConfig.resolution"></a>

#### *property* resolution *: ResolutionConfig*

Return the repositories that the targets name besides the submodules.

<a id="anagraphe.configuration.RepositoryConfig.repository"></a>

#### *property* repository *: DeclaredIdentity | [None](https://docs.python.org/3/builtins/constants.html#None)*

the override of the identifier and its former
identifiers.

* **Type:**
  Return the section `repository`

<a id="anagraphe.configuration.RepositoryConfig.metadata"></a>

#### *property* metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the reader of the metadata of each file.

<a id="anagraphe.configuration.RepositoryConfig.exclusions"></a>

#### *property* exclusions *: Exemptions*

Return the shared exclusions, the key `exclude` that every section adds its own to.

<a id="anagraphe.configuration.load_config"></a>

### anagraphe.configuration.load_config(root, path, provider=None)

Validate and resolve the configuration of a repository.

The provider reads the selected states of other repositories, the Git provider of the read
distribution by default.

<a id="module-anagraphe.cli"></a>

Command-line interface: one group of commands per subpackage, and one check of all of them.

- `anagraphe indexes check|write` reports or writes the generated regions of the indexes;
- `anagraphe refs check` reports the references that do not resolve or break a convention,
  and the block anchor tokens written in the prose;
- `anagraphe bindings check|show` checks the bindings of the texts, or prints those of one file;
- `anagraphe targets check` reports the logical targets that do not resolve within the
  repository, the defects of the identifiers, and the warnings of the identity of the repository;
- `anagraphe records write|check|retire` writes the record registry, reports its differences
  from the records, or retires an identifier that no record holds any longer;
- `anagraphe records migrate --plan PLAN` rewrites the contract named by the binding key of the
  records under a migration plan, lists the changes under `--dry-run`, or reports them under
  `--check`;
- `anagraphe check` runs the check of every section that `anagraphe.yml` declares;
- `anagraphe move OLD NEW` moves a file or a folder, rewriting every pointer to it and updating
  the indexes, once confirmed on a terminal or by `--yes`;
- `anagraphe repository rename OLD NEW` records the rename of a repository identifier in the
  renamed repository, and rewrites its citers in every repository checked out under the root, once
  confirmed on a terminal or by `--yes`; `--format json` prints the plan for a program.

Hodegos resolves the root and the configuration file. The root is the folder given by `--root`,
else by `ANAGRAPHE_ROOT`, else the nearest folder, from the current one upwards, holding a
configuration, else the current folder. The configuration is the file given by `--config`, else
`anagraphe.yml` at the one place of the root that holds it: the root itself, its subfolder
`.config/`, or its subfolder `config/`, as the specification of Hodegos states, at
[https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md). A file kept in
another folder is named by `--config`. Every path typed on the command line, a target,
`--config` or `--output`, is read from the current folder.

Every command prints one line per issue, `path:line: [warning: |note: ]kind: detail`, then one
summary line per check. It exits with 0 when no issue blocks, 1 when one does, and 2 when the
configuration or a target is invalid. A target error is printed after `target:`, and every other
error after `configuration:`.

The check commands also write their findings as a SARIF
log of the findings profile of Elenchos under `--format sarif`, on standard output or at the path
of `--output`. The text report is then printed on standard error when the log takes standard
output, and the exit status is unchanged.

<a id="anagraphe.cli.OutputFormat"></a>

### *class* anagraphe.cli.OutputFormat

Bases: [`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

The form of the findings of a check.

<a id="anagraphe.cli.OutputFormat.TEXT"></a>

#### TEXT *= 'text'*

<a id="anagraphe.cli.OutputFormat.SARIF"></a>

#### SARIF *= 'sarif'*

<a id="anagraphe.cli.ShowFormat"></a>

### *class* anagraphe.cli.ShowFormat

Bases: [`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

The form of the bindings printed by `bindings show`, and of the plan of
`repository rename`.

<a id="anagraphe.cli.ShowFormat.TEXT"></a>

#### TEXT *= 'text'*

<a id="anagraphe.cli.ShowFormat.JSON"></a>

#### JSON *= 'json'*

<a id="anagraphe.cli.CATALOGUES"></a>

### anagraphe.cli.CATALOGUES *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]]* *= {'bindings': (IssueKind(kind='unbound-text', description='A text that the repository requires to be bound for a role is bound to no value.', blocking=True, note=False), IssueKind(kind='invalid-binding', description='A binding names no value, or a value that is not a non-empty string.', blocking=True, note=False), IssueKind(kind='unreadable-binding-source', description='The frontmatter or the record holding a binding cannot be parsed.', blocking=True, note=False), IssueKind(kind='invalid-schema-binding', description='A schema mark x-binds names no role, or sits where a field has no key path.', blocking=True, note=False), IssueKind(kind='unresolved-schema-reference', description='A $ref of a schema names no readable schema node in the repository.', blocking=True, note=False), IssueKind(kind='unreadable-schema', description='A schema named by the registry cannot be read.', blocking=True, note=False)), 'exclusions': (IssueKind(kind='locally-excluded', description='A rule of .git/info/exclude, which no commit records, excludes a file from every check.', blocking=False, note=True),), 'indexes': (IssueKind(kind='stale-block', description='A generated region differs from its rendering.', blocking=True, note=False), IssueKind(kind='unreadable-metadata', description='The metadata of a file cannot be parsed.', blocking=True, note=False), IssueKind(kind='ungenerated-index', description='An index that must be generated holds no region of groups.', blocking=True, note=False), IssueKind(kind='index-type', description='An index declares an unknown or invalid index type.', blocking=True, note=False), IssueKind(kind='index-schema', description='The metadata of an index breaks the schema of its type.', blocking=True, note=False), IssueKind(kind='undeclared-index-key', description='An index holds a key that neither its type nor the metadata schema declares.', blocking=True, note=False), IssueKind(kind='unordered-keys', description='The keys of a frontmatter stand out of the order of the metadata schema.', blocking=True, note=False), IssueKind(kind='malformed-block', description='A marker of a generated region is malformed.', blocking=True, note=False), IssueKind(kind='malformed-groups', description='The declaration of the groups of an index is malformed.', blocking=True, note=False), IssueKind(kind='index-prose', description='An index holds prose outside its slots.', blocking=False, note=False), IssueKind(kind='retired-key', description='A file declares a retired key.', blocking=True, note=False), IssueKind(kind='migration-key', description='A file declares a retired key tolerated by a declared migration class.', blocking=False, note=False), IssueKind(kind='unmigrated-member', description='A member declares no entry field, so no group lists it yet.', blocking=False, note=False), IssueKind(kind='unplaced-member', description='No group of its index holds a member.', blocking=True, note=False), IssueKind(kind='unknown-file', description='The key files of an index names no file of its folder.', blocking=True, note=False), IssueKind(kind='mixed-modes', description='A group stands under the heading of a group of another mode.', blocking=True, note=False), IssueKind(kind='nest-cycle', description='A member closes a cycle of the nesting key of its group.', blocking=True, note=False), IssueKind(kind='ignored-order', description='An order declared for a group is ignored.', blocking=True, note=False), IssueKind(kind='undeclared-value', description='A value lies outside the declared values of its key.', blocking=True, note=False), IssueKind(kind='unranked-value', description='A member holds a value that the order of its group does not rank.', blocking=False, note=False), IssueKind(kind='missing-sequence', description='A sequence group has neither a sequence nor a build manifest.', blocking=True, note=False), IssueKind(kind='invalid-link', description='A link declared in the metadata names no file, or is malformed.', blocking=True, note=False), IssueKind(kind='unsequenced-member', description='The sequence of its group does not list a member.', blocking=False, note=False), IssueKind(kind='invalid-context-relation', description='A context relation is malformed or undeclared.', blocking=True, note=False), IssueKind(kind='invalid-external', description='The key external names a member of the collection.', blocking=True, note=False), IssueKind(kind='unarchived-superseded', description='A file declares superseded_by without an archived status.', blocking=True, note=False), IssueKind(kind='missing-alias', description='A listed file declares no title.', blocking=True, note=False), IssueKind(kind='title-mismatch', description='The heading of a note differs from its title.', blocking=True, note=False), IssueKind(kind='index-location', description='The field index of a file names another index than its own.', blocking=True, note=False), IssueKind(kind='missing-description', description='A group displays a description that a member does not declare.', blocking=False, note=False), IssueKind(kind='unknown-task', description='The field blocked_by names no declared task.', blocking=True, note=False), IssueKind(kind='finished-blocker', description='The field blocked_by names a closed task.', blocking=False, note=False), IssueKind(kind='undeclared-field-key', description='The metadata schema declares no key bound to a field of the index protocol.', blocking=False, note=False), IssueKind(kind='duplicate-member', description='Groups name one member twice.', blocking=True, note=False), IssueKind(kind='unknown-filter-key', description='A filter of a group names a key that no member declares.', blocking=True, note=False)), 'migration': (IssueKind(kind='pending-migration', description='A record names a contract that the migration plan replaces.', blocking=True, note=False), IssueKind(kind='unmigratable-record', description='The binding key of a record cannot be rewritten in place.', blocking=True, note=False), IssueKind(kind='unreadable-record', description='A record cannot be read, so whether it names a migrated contract is unknown.', blocking=True, note=False)), 'records': (IssueKind(kind='invalid-record-registry', description='The record registry cannot be parsed, or violates anagraphe:record-registry@1.', blocking=True, note=False), IssueKind(kind='stale-registry', description='The registry is absent, or differs from the generation in its entries, its repository or its written form.', blocking=True, note=False), IssueKind(kind='vanished-identifier', description='An identifier of records names no record of the walk, and is not retired.', blocking=True, note=False), IssueKind(kind='reused-identifier', description='A record holds a retired identifier.', blocking=True, note=False), IssueKind(kind='unknown-successor', description='replaced_by names neither a record nor a retired identifier.', blocking=True, note=False)), 'references': (IssueKind(kind='foreign-scheme', description='A target carries a URL scheme outside the declared schemes.', blocking=True, note=False), IssueKind(kind='link-format', description='A pointer is written in a syntax that its convention leaves out.', blocking=True, note=False), IssueKind(kind='heading-fragment', description='A fragment names a heading, where only block anchors are admitted.', blocking=True, note=False), IssueKind(kind='broken', description='The path of a strict syntax names no file.', blocking=True, note=False), IssueKind(kind='unevaluated-search-path', description='A LaTeX graphic names no file, while its main document hides a folder of the search.', blocking=True, note=False), IssueKind(kind='ambiguous-link', description='The end of a path names several files.', blocking=True, note=False), IssueKind(kind='outside-repository', description='The path of a target names a file outside the repository.', blocking=True, note=False), IssueKind(kind='convention', description='A path names its file only under a path style left out by its convention.', blocking=True, note=False), IssueKind(kind='broken-anchor', description='A fragment names no block anchor of the cited file.', blocking=True, note=False), IssueKind(kind='unlinkable-target', description='A pointer cites a file that the declared rules forbid to cite.', blocking=True, note=False), IssueKind(kind='raw-anchor', description='A block anchor token is written in the prose, where a link is due.', blocking=True, note=False), IssueKind(kind='unreadable-file', description='A document read by a syntax of keys cannot be parsed.', blocking=True, note=False), IssueKind(kind='invalid-path-declaration', description='A schema mark x-path names no path style, or sits where a field has no key path.', blocking=True, note=False)), 'targets': (IssueKind(kind='invalid-target', description='A target field holds a value that is not a logical target.', blocking=True, note=False), IssueKind(kind='invalid-identifier-declaration', description='x-identifier is not a dotted path of property names, or names no property of its schema.', blocking=True, note=False), IssueKind(kind='invalid-target-contract', description='x-target-contract is not a non-empty list of contract identifiers.', blocking=True, note=False), IssueKind(kind='invalid-units-declaration', description='x-units is not a non-empty list of field paths, each naming an array of the record whose items declare x-identifier, or an object that declares it.', blocking=True, note=False), IssueKind(kind='invalid-own-field-declaration', description='x-own-field holds a value other than true.', blocking=True, note=False), IssueKind(kind='missing-identifier', description='A record holds no value at the identifier field of its contract.', blocking=True, note=False), IssueKind(kind='invalid-identifier', description='An identifier lies outside the pattern of record-id, a unit identifier outside the pattern of unit-id, or two key paths of a metadata source hold two identifiers.', blocking=True, note=False), IssueKind(kind='duplicate-identifier', description='Two records of the repository hold one identifier.', blocking=True, note=False), IssueKind(kind='duplicate-unit', description='Two units of one record hold one identifier.', blocking=True, note=False), IssueKind(kind='identity-disagreement', description='Without an override, the remote name and the folder name derive two identifiers.', blocking=False, note=False), IssueKind(kind='retired-repository-manifest', description='repository.yml is left at the root; the section repository of anagraphe.yml replaces it.', blocking=False, note=False), IssueKind(kind='unidentified-repository', description='The repository has no identity, which the record registry names under repository.', blocking=True, note=False), IssueKind(kind='unknown-record', description='No record of its repository holds the identifier of a target.', blocking=True, note=False), IssueKind(kind='renamed-target', description='A target names an identifier retired by a rename; the check follows it to the successor.', blocking=False, note=False), IssueKind(kind='retired-target', description='A target names an identifier retired without a successor that reaches a record.', blocking=True, note=False), IssueKind(kind='unknown-unit', description='The record of a target holds no unit of its identifier.', blocking=True, note=False), IssueKind(kind='ambiguous-unit', description='Two units of the record of a target hold its identifier.', blocking=True, note=False), IssueKind(kind='unknown-unit-reference', description='A value of a field declaring x-units names no unit that the field admits.', blocking=True, note=False), IssueKind(kind='unknown-field-reference', description='A value of a field declaring x-own-field names no field of its record.', blocking=True, note=False), IssueKind(kind='target-contract-mismatch', description='The contract of the record of a target matches no entry of x-target-contract.', blocking=True, note=False), IssueKind(kind='unbound-target', description='The field declares x-target-contract, and the record of its target declares no contract.', blocking=True, note=False), IssueKind(kind='unbound-record', description='A record selected by the condition targets.records.required names no contract.', blocking=True, note=False), IssueKind(kind='unverified-target', description='A target into another repository stays unverified: its state holds no registry, or the schemas of the contract of its record are not held here.', blocking=False, note=True), IssueKind(kind='unreadable-record', description='The frontmatter or the document of a record cannot be parsed, so it is unread.', blocking=True, note=False), IssueKind(kind='invalid-key', description='A mapping of a record holds a key that is not a string, which no field path names.', blocking=True, note=False), IssueKind(kind='read-side-mismatch', description='A declared read side implements other versions of the specification than Anagraphe.', blocking=True, note=False), IssueKind(kind='unreadable-read-side', description='The file or the pointer of a declared read side yields no mapping of strings.', blocking=True, note=False), IssueKind(kind='unresolved-schema-reference', description='A $ref of a schema names no readable schema node in the repository.', blocking=True, note=False), IssueKind(kind='unreadable-schema', description='A schema named by the registry cannot be read.', blocking=True, note=False), IssueKind(kind='invalid-record-registry', description='The record registry of a selected state of another repository violates its contract.', blocking=True, note=False), IssueKind(kind='renamed-repository', description='A target names a retired repository identifier; the resolver follows it to the successor.', blocking=False, note=False), IssueKind(kind='unknown-repository', description='The resolution context selects no state of a named repository.', blocking=True, note=False), IssueKind(kind='invalid-target-repository', description='A selected state has no identity or another identity, or its configuration is invalid.', blocking=True, note=False), IssueKind(kind='linked-target-path', description='The registered path of a record of another repository names a symbolic link.', blocking=True, note=False), IssueKind(kind='escaping-target-path', description='The registered path of a record of another repository leaves its state.', blocking=True, note=False), IssueKind(kind='stale-target-registry', description='The registered path of a record of another repository names no file, or a record of another identifier.', blocking=True, note=False), IssueKind(kind='invalid-target-state', description='The bytes of a selected state fail the verification of the provider.', blocking=True, note=False), IssueKind(kind='unreadable-target-state', description='A selected state is absent from the machine, or its access is denied.', blocking=False, note=False))}*

Every section of the configuration, with every kind of issue that it can report.

<a id="anagraphe.cli.TARGET_REASONS"></a>

### anagraphe.cli.TARGET_REASONS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'bindings': {'unreadable-binding-source': 'unreadable-source'}, 'indexes': {'unreadable-metadata': 'unreadable-metadata'}, 'migration': {'unreadable-record': 'unreadable-record'}, 'references': {'unreadable-file': 'unreadable-file'}, 'targets': {'unreadable-record': 'unreadable-record'}}*

The reason of each kind of a section that reports a file of the tree left unanalyzed. The
findings log reports such a file under the rule `target/<reason>`, and the run stays complete.

<a id="anagraphe.cli.INVALID_INPUTS"></a>

### anagraphe.cli.INVALID_INPUTS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'bindings': frozenset({'unreadable-schema'}), 'records': frozenset({'invalid-record-registry'}), 'targets': frozenset({'unreadable-schema'})}*

The kinds of each section reporting an invalid input that the configuration declares, a schema
or the record registry. Such an input leaves unchecked every target that depends on it, so it
makes the run incomplete.

<a id="anagraphe.cli.Findings"></a>

### *class* anagraphe.cli.Findings(format=OutputFormat.TEXT, output=None, reports=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The destination of the text report, and the findings log of a command under sarif.

The log is written once, when the command ends or stops. A section joins the log once its check
has run to its end, so a run stopped before any section ran never began its analysis.

<a id="anagraphe.cli.Findings.format"></a>

#### format *: [OutputFormat](#anagraphe.cli.OutputFormat)* *= 'text'*

<a id="anagraphe.cli.Findings.output"></a>

#### output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.cli.Findings.reports"></a>

#### reports *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Report]*

<a id="anagraphe.cli.Findings.echo"></a>

#### echo(text)

Print a line of the text report, on standard error when the log takes standard output.

<a id="anagraphe.cli.Findings.record"></a>

#### record(section, report)

Record the report of a section whose check ran to its end.

<a id="anagraphe.cli.Findings.write"></a>

#### write(stopped=None)

Write the log under sarif, failed with the reason `stopped` when it is given.

An invalid schema or record registry leaves unchecked the targets that depend on it, so it
also makes the run incomplete. A file that a section could not parse keeps the run complete,
and its result takes the rule `target/<reason>`.

<a id="anagraphe.cli.check"></a>

### anagraphe.cli.check(paths=None, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Run the check of every section that the configuration declares, and write no file.

A target needs to be processed by one section only, so a folder of notes holding no index is
still checked for its references.

<a id="anagraphe.cli.indexes_check"></a>

### anagraphe.cli.indexes_check(paths=None, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Report the generated regions that differ from their rendering, and write no file.

<a id="anagraphe.cli.indexes_write"></a>

### anagraphe.cli.indexes_write(paths=None, root=None, config=None)

Rewrite every generated region, once all the selected indexes validate.

<a id="anagraphe.cli.refs_check"></a>

### anagraphe.cli.refs_check(paths=None, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Report the references that name no file or anchor, or break a convention, and the raw
anchors of the prose.

<a id="anagraphe.cli.bindings_check"></a>

### anagraphe.cli.bindings_check(paths=None, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Report the required texts bound to no value, and the invalid declarations and marks.

<a id="anagraphe.cli.targets_check"></a>

### anagraphe.cli.targets_check(paths=None, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Report the targets that do not resolve within the repository, the defects of the
identifiers and of their declarations, and the warnings of the identity of the repository.

<a id="anagraphe.cli.records_write"></a>

### anagraphe.cli.records_write(root=None, config=None)

Generate the record registry from the records of the repository, carrying over its retired
identifiers; write nothing when the records or the registry hold a defect, or the repository has
no identity.

<a id="anagraphe.cli.records_check"></a>

### anagraphe.cli.records_check(root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Report the differences between the record registry and the records, and write no file.

<a id="anagraphe.cli.records_retire"></a>

### anagraphe.cli.records_retire(identifier, replaced_by=None, root=None, config=None)

Move an identifier that no record holds any longer from records into retired, with the day
and its successor; a retired identifier is never reused.

<a id="anagraphe.cli.records_migrate"></a>

### anagraphe.cli.records_migrate(plan, dry_run=False, check_only=False, root=None, config=None, output_format=OutputFormat.TEXT, output=None)

Rewrite the contract named by the binding key of every record whose contract the plan
replaces, keeping every other byte of each file; write no file when a record cannot be read or
rewritten.

<a id="anagraphe.cli.bindings_show"></a>

### anagraphe.cli.bindings_show(path, roles=None, merge=Merge.OVERRIDE, output_format=ShowFormat.TEXT, root=None, config=None)

Print the values bound to a file for each role, with the declarations supplying them.

<a id="anagraphe.cli.states_fetch"></a>

### anagraphe.cli.states_fetch(root=None, config=None)

Fetch into the cache of the machine each selected state that no Git store of it holds.

The states are those of the resolution context of the root: its submodules and the repositories
of the section resolution. The command is the only one that uses the network. It exits with
status 1 when a state stays absent from the machine.

<a id="anagraphe.cli.move"></a>

### anagraphe.cli.move(old, new, dry_run=False, yes=False, root=None, config=None)

Move a file or a folder, rewrite every pointer to it, and update the affected indexes.

The move renames and edits files written by the researcher, so it asks for a confirmation on a
terminal once the plan is printed. Without a terminal, only `--yes` lets it apply the plan.

<a id="anagraphe.cli.repository_rename"></a>

### anagraphe.cli.repository_rename(old, new, renamed=None, dry_run=False, yes=False, output_format=ShowFormat.TEXT, root=None, config=None)

Record the rename of a repository identifier in the renamed repository, and rewrite every
target and every entry of the resolution context naming it, in the root and in each submodule
checked out under it.

The rename edits files written by the researcher, so it asks for a confirmation on a terminal
once the plan is printed. Without a terminal, only `--yes` lets it apply the plan; under
`--format json`, the plan is printed for a program reading it, which passes `--dry-run` or
`--yes`. The command commits nothing.

<a id="anagraphe.cli.main_callback"></a>

### anagraphe.cli.main_callback(\_version=False)

Index the files of a repository, and check the references between them.

<a id="module-anagraphe.refactor"></a>

Moves of files and folders that preserve every pointer and keep the indexes consistent (ADR 0003).

A move runs in three steps:

1. **plan**: the new path of each moved file, the rewrite of each pointer to a moved file, found by
   [`anagraphe.references.rewrite`](#module-anagraphe.references.rewrite), and the edits of the indexes, computed by
   [`anagraphe.indexes.relocation`](#module-anagraphe.indexes.relocation);
2. **apply**: the edits and the rename form one transaction, and a failed rename restores every
   edited file;
3. **settle**: the generated regions of the affected indexes are written again, the moved and edited
   files are checked, and each old path left in a file, such as an excluded one, is reported.

This module composes both capabilities, so that neither of them imports the other.

<a id="anagraphe.refactor.Mover"></a>

### *class* anagraphe.refactor.Mover(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Rename one file or one folder of a repository.

<a id="anagraphe.refactor.Mover.move"></a>

#### move(root, old, new)

Rename a repository-relative path, creating the parent folders of the new path.

<a id="anagraphe.refactor.GitMover"></a>

### *class* anagraphe.refactor.GitMover

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Rename with `git mv` a path that Git tracks, and with the file system any other path.

<a id="anagraphe.refactor.GitMover.move"></a>

#### move(root, old, new)

<a id="anagraphe.refactor.MovePlan"></a>

### *class* anagraphe.refactor.MovePlan(old, new, relocation, texts=<factory>, pointer_edits=(), index_edits=(), affected_indexes=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The rename, and every edit that a move owes, computed before any file changes.

<a id="anagraphe.refactor.MovePlan.old"></a>

#### old *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.refactor.MovePlan.new"></a>

#### new *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.refactor.MovePlan.relocation"></a>

#### relocation *: [Relocation](#anagraphe.references.rewrite.Relocation)*

<a id="anagraphe.refactor.MovePlan.texts"></a>

#### texts *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The new text of each edited file, keyed by its path before the move.

<a id="anagraphe.refactor.MovePlan.pointer_edits"></a>

#### pointer_edits *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[PointerEdit](#anagraphe.references.rewrite.PointerEdit), ...]* *= ()*

<a id="anagraphe.refactor.MovePlan.index_edits"></a>

#### index_edits *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[IndexEdit](#anagraphe.indexes.relocation.IndexEdit), ...]* *= ()*

<a id="anagraphe.refactor.MovePlan.affected_indexes"></a>

#### affected_indexes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The indexes whose generated regions the move changes, by their path after the move.

<a id="anagraphe.refactor.Residue"></a>

### *class* anagraphe.refactor.Residue(rel, line, old)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One old path left in a file after the move.

<a id="anagraphe.refactor.Residue.rel"></a>

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.refactor.Residue.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.refactor.Residue.old"></a>

#### old *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.refactor.MoveResult"></a>

### *class* anagraphe.refactor.MoveResult(plan, regions, check, residues)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of an applied move.

<a id="anagraphe.refactor.MoveResult.plan"></a>

#### plan *: [MovePlan](#anagraphe.refactor.MovePlan)*

<a id="anagraphe.refactor.MoveResult.regions"></a>

#### regions *: [RunResult](#anagraphe.indexes.service.RunResult) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="anagraphe.refactor.MoveResult.check"></a>

#### check *: Report | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="anagraphe.refactor.MoveResult.residues"></a>

#### residues *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Residue](#anagraphe.refactor.Residue), ...]*

<a id="anagraphe.refactor.MoveService"></a>

### *class* anagraphe.refactor.MoveService(root, config, config_rel, mover=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Plan and apply the moves of one repository.

<a id="anagraphe.refactor.MoveService.plan"></a>

#### plan(old_given, new_given)

Return the plan of moving one file or folder to a new path, changing no file.

<a id="anagraphe.refactor.MoveService.apply"></a>

#### apply(plan)

Apply a plan, then write the regions of the affected indexes and check the result.

<a id="module-anagraphe.states"></a>

The fetch of the selected states of ADR 0010 into the cache of the machine, for the command
`anagraphe states fetch`.

The fetch is the only operation of Anagraphe that uses the network. It fetches a commit with its
tree alone, by its full identifier, from the address that the context supplies. It runs with
`fetch.fsckObjects`, records no remote in the cache, and keeps each fetched commit under a
reference, so that a garbage collection of the cache keeps it. Credentials come from the
configuration of Git on the machine, and Git never prompts for one. The Git provider of the read
side then reads the fetched states from the cache.

<a id="anagraphe.states.STATE_REFERENCES"></a>

### anagraphe.states.STATE_REFERENCES *= 'refs/anagraphe/states'*

The prefix of the references keeping the fetched commits in the cache.

<a id="anagraphe.states.FetchStatus"></a>

### *class* anagraphe.states.FetchStatus

Bases: [`StrEnum`](https://docs.python.org/3/library/enum.html#enum.StrEnum)

The outcome of the fetch of one state.

<a id="anagraphe.states.FetchStatus.HELD"></a>

#### HELD *= 'held'*

A store of the machine already holds the state.

<a id="anagraphe.states.FetchStatus.FETCHED"></a>

#### FETCHED *= 'fetched'*

<a id="anagraphe.states.FetchStatus.NO_REMOTE"></a>

#### NO_REMOTE *= 'no-remote'*

The context names no remote for the state.

<a id="anagraphe.states.FetchStatus.UNAVAILABLE"></a>

#### UNAVAILABLE *= 'unavailable'*

The remote holds the commit no longer, or never held it.

<a id="anagraphe.states.FetchStatus.DENIED"></a>

#### DENIED *= 'denied'*

The remote refuses the access.

<a id="anagraphe.states.FetchStatus.FAILED"></a>

#### FAILED *= 'failed'*

<a id="anagraphe.states.Fetched"></a>

### *class* anagraphe.states.Fetched(label, commit, status, detail='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of the fetch of one state: what it is, its commit, its status and why.

<a id="anagraphe.states.Fetched.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.states.Fetched.commit"></a>

#### commit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.states.Fetched.status"></a>

#### status *: [FetchStatus](#anagraphe.states.FetchStatus)*

<a id="anagraphe.states.Fetched.detail"></a>

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="anagraphe.states.Fetched.failed"></a>

#### *property* failed *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the state is absent from the machine after the fetch.

<a id="anagraphe.states.fetch_states"></a>

### anagraphe.states.fetch_states(states, cache)

Fetch into the cache each state that no store of the machine holds.

* **Parameters:**
  * **states** (*iterable* *of*  *(*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*State*](read-interface.md#anagraphe_read.State) *)*) – Each state with the label that the report names it by.
  * **cache** (*Path*) – The bare repository of the cache, created when absent.

<a id="module-anagraphe.core.structured"></a>

<a id="core"></a>

## Core

Edits of a YAML text at the exact characters of one node, without serializing the text again.

A move replaces a value, or removes the item of a list, in a frontmatter or a record; a rename of a
repository also adds an item to a list, or a key to a mapping. Writing the parsed data back would
drop the comments, the quoting and the order of the keys, so the edits replace or insert characters
located by the marks of the parser instead. An insertion takes the style of its collection: a flow
collection gains an item after a comma, and a block collection gains a line at the indentation of
its first entry.

<a id="anagraphe.core.structured.FRONTMATTER_OPENING"></a>

### anagraphe.core.structured.FRONTMATTER_OPENING *= '---\\n'*

The opening line of a frontmatter, and the token closing it.

<a id="anagraphe.core.structured.Edit"></a>

### *class* anagraphe.core.structured.Edit(start, end, new)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The replacement of the characters `text[start:end]` by a new text.

<a id="anagraphe.core.structured.Edit.start"></a>

#### start *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.core.structured.Edit.end"></a>

#### end *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.core.structured.Edit.new"></a>

#### new *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.core.structured.apply_edits"></a>

### anagraphe.core.structured.apply_edits(text, edits)

Return a text with its edits applied, from the last position to the first.

Edits applied in ascending order would shift the positions of every later edit, so they are
applied from the end. Two overlapping edits raise a `ValueError`.

### Examples

```pycon
>>> apply_edits("a b c", [Edit(0, 1, "x"), Edit(4, 5, "zz")])
'x b zz'
```

<a id="anagraphe.core.structured.compose"></a>

### anagraphe.core.structured.compose(text)

Return the node tree of one YAML document, None when the text holds no document.

<a id="anagraphe.core.structured.frontmatter_span"></a>

### anagraphe.core.structured.frontmatter_span(text)

Return the start and the end of the YAML block of a frontmatter, None when the text opens
on no frontmatter closed by `---`.

### Examples

```pycon
>>> text = "---\nid: a\n---\n# A\n"
>>> start, end = frontmatter_span(text)
>>> text[start:end]
'id: a'
>>> frontmatter_span("# No frontmatter\n") is None
True
```

<a id="anagraphe.core.structured.node_at"></a>

### anagraphe.core.structured.node_at(root, keys)

Return the node reached by a path of keys, each a key of a mapping or the index of an item
of a sequence; None when a step is absent.

### Examples

```pycon
>>> node = node_at(compose("metadata:\n  index: '[I](a.md)'\n"), ["metadata", "index"])
>>> node.value, node.start_mark.line
('[I](a.md)', 1)
>>> node_at(compose("items: [{id: a}, {id: b}]\n"), ["items", 1, "id"]).value
'b'
```

<a id="anagraphe.core.structured.quoted"></a>

### anagraphe.core.structured.quoted(value, style)

Return a string scalar in the quoting style of the scalar that it replaces.

A plain scalar is written with double quotes when the value cannot stay plain under the YAML
scalars specification: when it would read as another type under YAML 1.1 or under the core
schema of YAML 1.2, such as `on`, or as a mapping, as a link opening on `[` would.

### Examples

```pycon
>>> quoted("[I](a.md)", None), quoted("it's", "'"), quoted('a "b"', '"')
('"[I](a.md)"', "'it''s'", '"a \\"b\\""')
```

<a id="anagraphe.core.structured.replace_scalar"></a>

### anagraphe.core.structured.replace_scalar(node, value, offset=0)

Return the edit replacing a scalar by a string value, in its quoting style.

The offset locates the parsed text in a larger text, such as a frontmatter in its note.

<a id="anagraphe.core.structured.remove_item"></a>

### anagraphe.core.structured.remove_item(text, sequence, item, offset=0)

Return the edit removing one item of a sequence, with its separator.

A block item is removed with its whole line. A flow item is removed with the comma that
separates it from its neighbour.

### Examples

```pycon
>>> text = "a: [x, y, z]\nb:\n  - x\n  - y\n"
>>> root = compose(text)
>>> flow, block = node_at(root, ["a"]), node_at(root, ["b"])
>>> apply_edits(text, [remove_item(text, flow, flow.value[1]), remove_item(text, block, block.value[0])])
'a: [x, z]\nb:\n  - y\n'
```

<a id="anagraphe.core.structured.append_item"></a>

### anagraphe.core.structured.append_item(text, sequence, value, offset=0)

Return the edit appending a string item to a sequence, in the style of the sequence.

A flow sequence gains the item before its closing bracket. A block sequence gains a line
after the line of its last item, at the indentation of its first dash.

### Examples

```pycon
>>> text = "a: [x]\nb: []\nc:\n  - x  # kept\n"
>>> root = compose(text)
>>> edits = [append_item(text, node_at(root, [key]), "z") for key in ("a", "b", "c")]
>>> print(apply_edits(text, edits), end="")
a: [x, z]
b: [z]
c:
  - x  # kept
  - z
```

<a id="anagraphe.core.structured.add_entry"></a>

### anagraphe.core.structured.add_entry(text, mapping, key, value, offset=0)

Return the edit adding the entry `key: value` to a mapping, in the style of the mapping.

The value is written as given, such as a flow collection. A flow mapping gains the entry before
its closing brace. A block mapping gains a line after the line of its last value, at the
indentation of its first key.

### Examples

```pycon
>>> text = "a: {x: 1}\nb:\n  x: 1\n"
>>> root = compose(text)
>>> edits = [add_entry(text, node_at(root, [name]), "z", "[2]") for name in ("a", "b")]
>>> print(apply_edits(text, edits), end="")
a: {x: 1, z: [2]}
b:
  x: 1
  z: [2]
```

<a id="module-anagraphe.core.writes"></a>

The atomic writes of the command line: every changed file is replaced, or none is.

The indexes, the moves, the record registry and the migration of the records write through this
module, so a failed write is recovered alike in each.

<a id="anagraphe.core.writes.write_atomically"></a>

### anagraphe.core.writes.write_atomically(root, changes)

Replace every changed file, and restore the originals if one replacement fails.

A file that does not exist yet is created, and removed again if a later replacement fails.
Its folder must exist.

<a id="module-anagraphe.core.sarif"></a>

Write the issues of a check as a log of the findings profile of Elenchos, a subset of SARIF 2.1.0.

The log holds one run of the driver `anagraphe`, whose driver lists every kind of every section
as the rule `<section>/<kind>`, whether or not the run reports it. Each result names its rule,
its level and its message, the file as a physical location relative to `SRCROOT`, and one logical
location `path:<file>#<locus>`. The physical location holds the line of an issue that has one,
and no region for an issue of the whole file or of a key of the metadata. The gate builds the identity of
each result and writes its suppressions; a producer writes neither.

A file of the tree that a section cannot parse yields a result of the rule `target/<reason>`,
which the profile reserves for a target left unanalyzed, and the other files keep their results.
Two sections that report one file for one reason yield one result.

The run holds one invocation, which states whether the analysis ran to its end. A run that stopped,
such as on an invalid schema or record registry, declares a failed invocation with one notification
of level `error` stating why. A run whose analysis never began, such as a run with an invalid
configuration, omits `results`. The writer of `elenchos_profile` builds the log in the canonical
form of the profile.

<a id="anagraphe.core.sarif.TARGET_NAMESPACE"></a>

### anagraphe.core.sarif.TARGET_NAMESPACE *= 'target'*

The leading component that the profile reserves for the rules of a target left unanalyzed.

<a id="anagraphe.core.sarif.Section"></a>

### *class* anagraphe.core.sarif.Section(name, kinds, issues=(), targets=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The issues reported by one section of the configuration, and every kind it can report.

<a id="anagraphe.core.sarif.Section.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.core.sarif.Section.kinds"></a>

#### kinds *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]*

<a id="anagraphe.core.sarif.Section.issues"></a>

#### issues *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Issue, ...]* *= ()*

<a id="anagraphe.core.sarif.Section.targets"></a>

#### targets *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The reason of each kind that reports a file of the tree left unanalyzed, whose rule is then
`target/<reason>`.

<a id="anagraphe.core.sarif.Section.rule_id"></a>

#### rule_id(kind)

Return the identifier of the rule of a kind.

The identifier is `target/<reason>` for a kind that reports a file left unanalyzed, and
`<section>/<kind>` for any other kind.

### Examples

```pycon
>>> Section("references", ()).rule_id("broken")
'references/broken'
>>> Section("bindings", (), targets={"unreadable-binding-source": "unreadable-source"}).rule_id(
...     "unreadable-binding-source"
... )
'target/unreadable-source'
```

<a id="anagraphe.core.sarif.sarif_log"></a>

### anagraphe.core.sarif.sarif_log(sections, version, stopped=None, began=True)

Return the log of one run of anagraphe of `version`, with one result per issue.

`sections` lists every section that the command can check, so that the driver declares all
their rules, including the sections that the run did not reach. A rule `target/<reason>`
shared by two sections is declared once, with the description of the first section, and a file
left unanalyzed for one reason by two sections yields the result of the first section. `stopped` states why the run
is incomplete, and is `None` for a complete run. `began` is false when the analysis never
began, and the run then omits `results`. The log takes the canonical form of the profile,
which `elenchos_profile.log_text` writes as text.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – When an issue holds a kind that the catalogue of its section does not list, since its rule
      would then be absent from the driver, or when a run that never began states no reason.

<a id="module-anagraphe.indexes.service"></a>

<a id="indexes"></a>

## Indexes

The service of the indexes: render the selected indexes, then report or write their regions, and
check the order of the keys of each frontmatter when the configuration fixes it.

<a id="anagraphe.indexes.service.RunResult"></a>

### *class* anagraphe.indexes.service.RunResult(processed, issues, changed=(), ordered=0)

Bases: `Report`

Outcome of processing all selected indexes, with the indexes whose regions changed.

<a id="anagraphe.indexes.service.RunResult.changed"></a>

#### changed *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="anagraphe.indexes.service.RunResult.ordered"></a>

#### ordered *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 0*

The number of files whose order of keys was checked.

<a id="anagraphe.indexes.service.run"></a>

### anagraphe.indexes.service.run(root, config, mode, paths=(), strict=True)

Render selected indexes and either report or commit their managed blocks.

The check also compares the keys of each frontmatter below the targets with the order that the
configuration fixes. The write leaves that order aside, since it changes no frontmatter.

When `strict`, a named target resolving to no index raises a `TargetError`, unless the
check reads the order of the keys of a file below the targets.

<a id="module-anagraphe.indexes.configuration"></a>

The section `indexes` of `anagraphe.yml`.

The read distribution parses the index-type schemas, the placement of the types, the field keys and
the path of the metadata schema, as `anagraphe_read._indexes.configuration` states; this module
receives them parsed. The section names, optionally, the metadata schema whose enumerations give the
closed value sets of the metadata keys, as [`anagraphe.indexes.value_sets`](#module-anagraphe.indexes.value_sets) reads them. Under
`closed_metadata`, the same schema declares the keys that an index may hold beside the keys of
its type, as `anagraphe.indexes.closure` reads them. Under `ordered_metadata`, the same
schema fixes the order of the keys of each frontmatter, as `anagraphe.indexes.key_order`
checks it. The section declares the file name of an index under `entry_point`, the areas whose
indexes are generated, the statuses of an archived note, the roles that an index lists in its
control block alone, the control files common to the indexes of every type, the types of the files that an index lists, the task states, the build
manifests and the migration classes. Its paths are exempted in addition to the paths that the whole
configuration exempts.

A setting that reads a field fails when the field keys remove that field, and each archived status
lies in the enumeration of the key bound to the field `status`. When a metadata schema is
configured, each effective key that the schema does not declare yields the warning
`undeclared-field-key`.

<a id="anagraphe.indexes.configuration.SECTION_KEYS"></a>

### anagraphe.indexes.configuration.SECTION_KEYS *= frozenset({'archived_statuses', 'closed_metadata', 'control_files', 'default_index_type', 'entry_point', 'exclude', 'field_keys', 'generated_areas', 'index_type_locations', 'index_types', 'inspect_git', 'members', 'metadata_schema', 'migrations', 'ordered_metadata', 'sequences', 'task_states', 'unlisted_roles'})*

The keys of the section `indexes`.

<a id="anagraphe.indexes.configuration.READING_SETTINGS"></a>

### anagraphe.indexes.configuration.READING_SETTINGS *= (('archived_statuses', IndexField.STATUS), ('unlisted_roles', IndexField.ROLE), ('task_states', IndexField.BLOCKED_BY))*

The settings that read a field, each with the field that it reads.

<a id="anagraphe.indexes.configuration.MemberRule"></a>

### *class* anagraphe.indexes.configuration.MemberRule(condition, keys=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A condition on the files that an index lists, and the keys that each must declare.

<a id="anagraphe.indexes.configuration.MemberRule.condition"></a>

#### condition *: Condition*

<a id="anagraphe.indexes.configuration.MemberRule.keys"></a>

#### keys *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The keys that a member declares at its top level, such as the block `metadata`.

<a id="anagraphe.indexes.configuration.MEMBER_KEYS"></a>

### anagraphe.indexes.configuration.MEMBER_KEYS *= frozenset({'keys', 'paths', 'types', 'where'})*

the keys of a condition on a file, and the declared keys.

* **Type:**
  The keys of a member rule

<a id="anagraphe.indexes.configuration.DEFAULT_MEMBERS"></a>

### anagraphe.indexes.configuration.DEFAULT_MEMBERS *= (MemberRule(condition=Condition(patterns=(), types=frozenset({'md', 'yaml', 'yml'}), filters=()), keys=frozenset({})),)*

its Markdown notes and its YAML records.

* **Type:**
  The files that an index lists by default

<a id="anagraphe.indexes.configuration.IndexConfig"></a>

### *class* anagraphe.indexes.configuration.IndexConfig(entry_point, reading, exemptions, task_states, sequences, value_sets=<factory>, generated_areas=frozenset({}), archived_statuses=(), unlisted_roles=frozenset({}), control_files=(), migrations=(), inspect_git=True, members=(MemberRule(condition=Condition(patterns=(), types=frozenset({'md', 'yaml', 'yml'}), filters=()), keys=frozenset({})), ), metadata=None, identifiers=None, warnings=(), closure=None, key_order=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved inputs of the index generator, supplied by one consuming repository.

<a id="anagraphe.indexes.configuration.IndexConfig.entry_point"></a>

#### entry_point *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The file name of an index, such as `_index.md`.

<a id="anagraphe.indexes.configuration.IndexConfig.reading"></a>

#### reading *: IndexReading*

The field keys, the index-type schemas and their placement, parsed by the read distribution.

<a id="anagraphe.indexes.configuration.IndexConfig.exemptions"></a>

#### exemptions *: Exemptions*

The paths excluded from member discovery and index processing.

<a id="anagraphe.indexes.configuration.IndexConfig.task_states"></a>

#### task_states *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [bool](https://docs.python.org/3/builtins/functions.html#bool)]*

<a id="anagraphe.indexes.configuration.IndexConfig.sequences"></a>

#### sequences *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]]*

its member paths in order, relative to the folder.

* **Type:**
  The build manifest of each folder

<a id="anagraphe.indexes.configuration.IndexConfig.value_sets"></a>

#### value_sets *: [ValueSets](#anagraphe.indexes.value_sets.ValueSets)*

The closed value sets read from the metadata schema; empty without one.

<a id="anagraphe.indexes.configuration.IndexConfig.generated_areas"></a>

#### generated_areas *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The top-level areas whose every index must hold the region of its groups.

<a id="anagraphe.indexes.configuration.IndexConfig.archived_statuses"></a>

#### archived_statuses *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The statuses of an archived note, the only notes that may declare `superseded_by`.

<a id="anagraphe.indexes.configuration.IndexConfig.unlisted_roles"></a>

#### unlisted_roles *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The roles that an index lists in its control block, never as entries, such as a log.

<a id="anagraphe.indexes.configuration.IndexConfig.control_files"></a>

#### control_files *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The control files common to the indexes of every type, such as a task list, in their order.

<a id="anagraphe.indexes.configuration.IndexConfig.migrations"></a>

#### migrations *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[MigrationClass](#anagraphe.indexes.retired.MigrationClass), ...]* *= ()*

The files tolerating a retired key until a declared migration.

<a id="anagraphe.indexes.configuration.IndexConfig.inspect_git"></a>

#### inspect_git *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="anagraphe.indexes.configuration.IndexConfig.members"></a>

#### members *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[MemberRule](#anagraphe.indexes.configuration.MemberRule), ...]* *= (MemberRule(condition=Condition(patterns=(), types=frozenset({'md', 'yaml', 'yml'}), filters=()), keys=frozenset({})),)*

The rules selecting the files that an index lists; one holding rule suffices.

<a id="anagraphe.indexes.configuration.IndexConfig.metadata"></a>

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from its declared source.

<a id="anagraphe.indexes.configuration.IndexConfig.identifiers"></a>

#### identifiers *: [Callable](https://docs.python.org/3/library/typing.html#typing.Callable)[[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The identifier of a file, as the check of the targets resolves it; None for the key `id`
of the metadata source of the file.

<a id="anagraphe.indexes.configuration.IndexConfig.warnings"></a>

#### warnings *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Issue, ...]* *= ()*

The warnings `undeclared-field-key`, at the path of the metadata schema.

<a id="anagraphe.indexes.configuration.IndexConfig.closure"></a>

#### closure *: MetadataClosure | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The keys that an index may hold, read from the metadata schema; None unless the section sets
`closed_metadata`.

<a id="anagraphe.indexes.configuration.IndexConfig.key_order"></a>

#### key_order *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The order of the keys of a frontmatter, read from the root of the metadata schema; empty
unless the section sets `ordered_metadata`.

<a id="anagraphe.indexes.configuration.IndexConfig.field_keys"></a>

#### *property* field_keys *: FieldKeys*

Return the key that holds each field of the index protocol.

<a id="anagraphe.indexes.configuration.IndexConfig.is_member"></a>

#### is_member(rel)

Whether an index lists a file of its folder, by the type, path, metadata or declared
keys of the file.

<a id="anagraphe.indexes.configuration.IndexConfig.sequence_for"></a>

#### sequence_for(root, folder)

Return the build manifest of a folder, whose key is relative to the repository root.

<a id="anagraphe.indexes.configuration.parse_section"></a>

### anagraphe.indexes.configuration.parse_section(root, raw, shared, reading, metadata=None, field='indexes', registry=None)

Validate and resolve the section `indexes`, its exemptions added to the shared ones.

`reading` holds the keys of the section that the read distribution parsed. The metadata
schema resolves an absolute `$ref` through `registry`, the schema registry of the records,
when the configuration declares one.

<a id="module-anagraphe.indexes.generator"></a>

Generation and checking of the entries of one index.

The index of a collection is the specification of that collection (ADR 0002). For an index holding
at least one generated region, the generator collects the members of its folder, assigns each
member to one group of the index, orders the members of each group under the mode of the group,
renders the entries, and reports the issues of the index and of its members. An index holding no
region is left untouched, so the checks grow folder by folder as the indexes migrate, except in
the areas declared as generated: there, an index without the region of its groups is reported.
A retired key is reported under every index, with or without its region, so that a repository
learns each edit owed before its indexes migrate.

No source of order is dropped silently: a sequence, an `order` or a build manifest that the mode
of its group ignores is reported. A key retired by ADR 0002 is reported with its replacement.

Violations gate a commit, whereas warnings report a decision still owed by the author, such as a
member that a sequence does not list, or a retired key tolerated by a declared migration class.

Each field of the index protocol is read and reported under the key that `indexes.field_keys`
binds to it (ADR 0013). The type of an index supplies its default mode and the names of its
control files; the files that a folder requires and their roles belong to a layout tool
(ADR 0014).

<a id="anagraphe.indexes.generator.EMPHASIS"></a>

### anagraphe.indexes.generator.EMPHASIS *= re.compile('[\*_\`]')*

Emphasis markers removed from an H1 heading before it is compared with the first alias.

<a id="anagraphe.indexes.generator.SequenceProvider"></a>

### *class* anagraphe.indexes.generator.SequenceProvider(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Resolve the build manifest of a repository folder.

<a id="anagraphe.indexes.generator.Settings"></a>

### *class* anagraphe.indexes.generator.Settings(entry_point, unlisted_roles, is_exempt, types, generated_areas=frozenset({}), new_indexes=frozenset({}), is_member=<function Settings.<lambda>>, keys=<factory>, closure=None, control_files=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The repository declarations read by the generator.

<a id="anagraphe.indexes.generator.Settings.entry_point"></a>

#### entry_point *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.generator.Settings.unlisted_roles"></a>

#### unlisted_roles *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

Roles that an index lists in its control block, never as entries, such as a log.

<a id="anagraphe.indexes.generator.Settings.is_exempt"></a>

#### is_exempt *: [Callable](https://docs.python.org/3/library/typing.html#typing.Callable)[[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)], [bool](https://docs.python.org/3/builtins/functions.html#bool)]*

Whether a repository-relative path is excluded from every check.

<a id="anagraphe.indexes.generator.Settings.types"></a>

#### types *: [IndexTypes](#anagraphe.indexes.types.IndexTypes)*

Types of index, which supply the default mode and the expected files of an index.

<a id="anagraphe.indexes.generator.Settings.generated_areas"></a>

#### generated_areas *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

Top-level areas whose every index must hold the region of its groups.

<a id="anagraphe.indexes.generator.Settings.new_indexes"></a>

#### new_indexes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

Indexes absent from the last commit, which must hold the region of their groups in any area.

<a id="anagraphe.indexes.generator.Settings.is_member"></a>

#### is_member()

Whether an index lists a repository-relative file of its folder, by its declared types.

<a id="anagraphe.indexes.generator.Settings.keys"></a>

#### keys *: FieldKeys*

The key that holds each field of the index protocol.

<a id="anagraphe.indexes.generator.Settings.closure"></a>

#### closure *: MetadataClosure | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The keys that an index may hold beside the keys of its type; None when the metadata of an
index stays open.

<a id="anagraphe.indexes.generator.Settings.control_files"></a>

#### control_files *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The control files common to the indexes of every type, listed after those of the type.

<a id="anagraphe.indexes.generator.Settings.expected"></a>

#### expected(kind)

Return the names of the control files of an index: those of its type, then the common
ones, each name once.

<a id="anagraphe.indexes.generator.Result"></a>

### *class* anagraphe.indexes.generator.Result(text, changed, issues=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The text of an index after generation, and the issues found while generating it.

<a id="anagraphe.indexes.generator.Result.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.generator.Result.changed"></a>

#### changed *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="anagraphe.indexes.generator.Result.issues"></a>

#### issues *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[Issue]*

<a id="anagraphe.indexes.generator.IndexGenerator"></a>

### *class* anagraphe.indexes.generator.IndexGenerator(root, settings, rules, tasks, sequence_provider=None, migrations=(), metadata=None, identifiers=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Generate and check the indexes of one repository.

* **Parameters:**
  * **root** (*Path*) – Repository root.
  * **settings** ([*Settings*](#anagraphe.indexes.generator.Settings)) – Repository declarations read by the generator.
  * **rules** ([*FieldRules*](#anagraphe.indexes.fields.FieldRules)) – Rules of the entry fields.
  * **tasks** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*bool*](https://docs.python.org/3/builtins/functions.html#bool) *]*) – Whether each declared task is closed, by identifier.
  * **sequence_provider** ([*SequenceProvider*](#anagraphe.indexes.generator.SequenceProvider) *|* *None*) – The build manifest of each folder, which prevails over the sequence of a group.
  * **migrations** (*Sequence* *[*[*MigrationClass*](#anagraphe.indexes.retired.MigrationClass) *]*) – The files tolerating a retired key until a declared migration.
  * **metadata** (*MetadataReader* *|* *None*) – The metadata of each file, read from its declared source.
  * **identifiers** (*Callable* *[* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *,* *Any* *]*  *|* *None*) – The identifier of a file, by which the key of a nested group designates a parent: the
    identifier that the check of the targets resolves, when the composition supplies it, else
    the field `id` of the file.

<a id="anagraphe.indexes.generator.IndexGenerator.members"></a>

#### members(index_rel)

Return the files that an index lists: the files of its declared types, and child indexes.

<a id="anagraphe.indexes.generator.IndexGenerator.exists"></a>

#### exists(rel)

Whether a repository-relative path names a file.

<a id="anagraphe.indexes.generator.IndexGenerator.generate"></a>

#### generate(index_rel)

Rewrite the regions of one index, and report the issues of the index and its members.

<a id="anagraphe.indexes.generator.unreadable"></a>

### anagraphe.indexes.generator.unreadable(note)

Return the issue of a file whose metadata cannot be parsed, located at the whole file.

<a id="anagraphe.indexes.generator.nest_members"></a>

### anagraphe.indexes.generator.nest_members(members, path, identifiers=<function <lambda>>)

Place each member beneath the member that its key names, keeping the order of siblings.

The key is a dotted path into the data of a member; its value, or the first of its values
naming a member of the group, designates the parent by file stem, by the identifier that
`identifiers` returns for the path of the parent, by a logical target holding that
identifier alone, such as `{"id": "a"}`, or by link. A target naming a repository or a unit
designates no member. A member whose parent lies outside the group stands at the first level.
A member that no chain of parents connects to the first level, being on a cycle or beneath one,
is returned apart so that the cycle can be reported. Taken in the order of the group, each of
those members not yet placed stands at the first level, and its descendants nest beneath it, so
the first member of a cycle stands at the first level and the others of the cycle beneath it.

```pycon
>>> notes = [Note("a.yml", data={"up": None}), Note("b.yml", data={"up": ["a"]}),
...          Note("c.yml", data={"up": "b"}), Note("d.yml")]
>>> nested, depths, cycle = nest_members(notes, "up")
>>> [(note.rel, depth) for note, depth in zip(nested, depths)], cycle
([('a.yml', 0), ('b.yml', 1), ('c.yml', 2), ('d.yml', 0)], [])
```

<a id="module-anagraphe.indexes.relocation"></a>

Edits of the indexes owed by a move of files (ADR 0003).

A move changes the folder of its members, so four facts of the indexes change with it:

- the key `index` of each moved member names the index of its new folder;
- an explicit list of a group, `members` or `sequence`, drops a member that the move takes out
  of its index, a member being a file of the folder of the index or the index of a direct subfolder;
- a build manifest under `indexes.sequences` follows a renamed member, and drops a member moved
  out of its folder;
- the generated regions of the old and the new parent indexes are written again.

The module computes the first three as edits of the texts before the move, and names the indexes
to write again. It receives the new path of each file as a callable, so it imports nothing of the
references.

<a id="anagraphe.indexes.relocation.LIST_KEYS"></a>

### anagraphe.indexes.relocation.LIST_KEYS *= ('members', 'sequence')*

The keys of a group holding an explicit list of links to its members.

<a id="anagraphe.indexes.relocation.parent_index"></a>

### anagraphe.indexes.relocation.parent_index(rel, entry_point)

Return the index listing a file: the index of its folder, or of the parent of an index.

### Examples

```pycon
>>> parent_index("m/a.md", "_index.md"), parent_index("m/_index.md", "_index.md")
('m/_index.md', '_index.md')
>>> parent_index("_index.md", "_index.md") is None
True
```

<a id="anagraphe.indexes.relocation.metadata_texts"></a>

### anagraphe.indexes.relocation.metadata_texts(source, text)

Return the YAML texts holding the fields of a file, each with its offset and its key path.

A frontmatter holds its fields in its block. A YAML document holds them at each declared key
path, returned from the last one, since a later path overrides an earlier one. A JSON or TOML
document is not edited in place, so it yields none.

### Examples

```pycon
>>> metadata_texts(Source(SourceKind.YAML, (".", "metadata")), "a: 1\n")
[('a: 1\n', 0, ('metadata',)), ('a: 1\n', 0, ())]
```

<a id="anagraphe.indexes.relocation.IndexEdit"></a>

### *class* anagraphe.indexes.relocation.IndexEdit(holder, line, description, edit)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One edit of a file owed by a move, with a description of its effect.

<a id="anagraphe.indexes.relocation.IndexEdit.holder"></a>

#### holder *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.relocation.IndexEdit.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.indexes.relocation.IndexEdit.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.relocation.IndexEdit.edit"></a>

#### edit *: [Edit](#anagraphe.core.structured.Edit)*

<a id="anagraphe.indexes.relocation.IndexRelocator"></a>

### *class* anagraphe.indexes.relocation.IndexRelocator(entry_point, new_path, old_path, exists_after, title, source_of=<bound method MetadataReader.source_of of <anagraphe_read._core.metadata.MetadataReader object>>, index_key=('index', ))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Compute the edits of the indexes owed by a move.

`new_path` and `old_path` map a path before the move to its path after it, and back.
`exists_after` answers whether a path names a file after the move, `title` returns the
title of a file named by its path before the move, and `source_of` the metadata source of a
file, where its key `index` and its groups are written. `index_key` is the path of the key
bound to the field `index` (ADR 0013).

<a id="anagraphe.indexes.relocation.IndexRelocator.edits"></a>

#### edits(holder, text)

Return the edits of one file: its key `index` if it moves, its lists if it is an index.

<a id="anagraphe.indexes.relocation.IndexRelocator.manifests"></a>

#### manifests(config_rel, text)

Return the edits of the build manifests of `indexes.sequences` in the configuration.

<a id="anagraphe.indexes.relocation.IndexRelocator.affected"></a>

#### affected(moved)

Return the indexes, after the move, whose generated regions the move changes.

<a id="module-anagraphe.indexes.types"></a>

Types of index, read from their JSON Schemas, and the type of one index.

The decision on index types composes each type from parts with `allOf`. A part declares the keys
that it adds to the frontmatter of an index, and a type schema adds two annotations: its default
ordering mode (`x-default-mode`) and the control files that the control block of its index lists
(`x-expected-files`), each named by `name` alone. The read side loads the schemas and resolves
the type of an index, as `anagraphe_read._indexes.types` states; this module reads the content
of each type from the same schemas, and the index check validates the metadata of each index
against the schema of its type.

The built-in type `plain` lists no control file and checks no frontmatter, under the mode
`registry`. An index takes it when the repository sets no default type, outside every location,
without a declaration naming a loaded type.

### Examples

```pycon
>>> from anagraphe_read._indexes.types import TypeLocation, TypePlacement
>>> schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
...           "type": "object", "properties": {}}
>>> schemas = {
...     "series.schema.yaml": {**schema, "$id": "series.schema.yaml",
...                            "x-default-mode": "sequence",
...                            "x-expected-files": [{"name": "plan.md"}]},
... }
>>> placement = TypePlacement(frozenset({"plain", "series"}),
...                           (TypeLocation("series/*/_index.md", "series"),))
>>> types = IndexTypes(schemas, placement)
>>> kind, problems = types.resolve("series/2001-02-meeting/_index.md", None)
>>> kind.name, kind.expected, problems
('series', ('plan.md',), [])
>>> types.resolve("notes/_index.md", None)[0].name
'plain'
```

<a id="anagraphe.indexes.types.iso_values"></a>

### anagraphe.indexes.types.iso_values(data)

Return frontmatter values with each date written in ISO form, as the schemas expect.

<a id="anagraphe.indexes.types.SchemaViolation"></a>

### *class* anagraphe.indexes.types.SchemaViolation(path, message)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One error of the schema of a type on the metadata of an index, located by its key path.

<a id="anagraphe.indexes.types.SchemaViolation.path"></a>

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str) | [int](https://docs.python.org/3/builtins/functions.html#int), ...]*

The keys and items leading from the root of the metadata to the value in error.

<a id="anagraphe.indexes.types.SchemaViolation.message"></a>

#### message *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.types.SchemaViolation.detail"></a>

#### *property* detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the message prefixed by the dotted path, or by `frontmatter` at the root.

<a id="anagraphe.indexes.types.IndexType"></a>

### *class* anagraphe.indexes.types.IndexType(name, version, default_mode, keys, expected=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One type of index: its keys, its default mode and the control files that it lists.

<a id="anagraphe.indexes.types.IndexType.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.types.IndexType.version"></a>

#### version *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.indexes.types.IndexType.default_mode"></a>

#### default_mode *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.types.IndexType.keys"></a>

#### keys *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The keys that the parts of the type add to the frontmatter of an index.

<a id="anagraphe.indexes.types.IndexType.expected"></a>

#### expected *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The names of the control files that the control block lists, in their order.

<a id="anagraphe.indexes.types.PLAIN_TYPE"></a>

### anagraphe.indexes.types.PLAIN_TYPE *= IndexType(name='plain', version=1, default_mode='registry', keys=frozenset({}), expected=())*

the mode registry, no key, no control file and no frontmatter schema.

* **Type:**
  The built-in type

<a id="anagraphe.indexes.types.IndexTypes"></a>

### *class* anagraphe.indexes.types.IndexTypes(schemas, placement=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The types of index declared by the schemas of one folder, and their placement.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If a schema declares no dialect, or a type names an unknown or retired mode.

<a id="anagraphe.indexes.types.IndexTypes.registry"></a>

#### registry *: Registry*

<a id="anagraphe.indexes.types.IndexTypes.keys"></a>

#### *property* keys *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The keys added by any type, admitted on an index whose type is not yet settled.

<a id="anagraphe.indexes.types.IndexTypes.resolve"></a>

#### resolve(rel, declared)

Return the type of an index, and the problems of its declaration.

The read side resolves the type, so the type of an index is the same for every tool.

<a id="anagraphe.indexes.types.IndexTypes.identifier"></a>

#### identifier(kind)

Return the identifier of the schema of a type; None for the built-in type `plain`.

<a id="anagraphe.indexes.types.IndexTypes.declared_keys"></a>

#### declared_keys(kind, data)

Return the keys of the metadata of an index that the schema of its type declares, as
`KeyWalk` reads them.

The built-in type `plain` declares no key.

* **Raises:**
  [**LookupError**](https://docs.python.org/3/builtins/exceptions.html#LookupError) – If a `$ref` of the schema names no loaded node.

<a id="anagraphe.indexes.types.IndexTypes.validate"></a>

#### validate(kind, data)

Return the errors of the schema of a type, applied to a frontmatter, in key order.

The built-in type `plain` holds no schema, so it returns no error.

### Examples

```pycon
>>> series = {"$schema": "https://json-schema.org/draft/2020-12/schema",
...           "$id": "series.schema.yaml", "type": "object",
...           "x-default-mode": "sequence",
...           "properties": {"url": {"type": "string",
...                                  "pattern": "^https?://\\S+$"}}}
>>> types = IndexTypes({"series.schema.yaml": series})
>>> [violation.detail for violation in types.validate(
...     types.types["series"], {"date": datetime.date(2001, 2, 3), "url": "example.org"})]
["url: 'example.org' does not match '^https?://\\\\S+$'"]
>>> types.validate(types.types["plain"], {"url": 1})
[]
```

<a id="module-anagraphe.indexes.value_sets"></a>

The closed value sets of the metadata keys, read from the enumerations of a metadata schema.

The section `indexes` names a JSON Schema of the metadata of the files, written in YAML or JSON,
under `metadata_schema`. The values of a key `K` are the `enum` of `properties.K`, or of
`properties.K.items` for a key holding a list, in their listed order, which also orders a group
sorted by that key. A key without an enumeration has no closed value set. The relations that the
key `context_relations` of an index may state are the `enum` of the field `relation` of its
items, `properties.context_relations.items.properties.relation`, since each relation sits there in
the frontmatter of an index.

The schema is read through `allOf`, `anyOf`, `oneOf` and `$ref`, as the reader of the core
reads it. A `$ref` by a path names a file of the repository, and an absolute `$ref` resolves
through the `resources` of the schema registry of the records, when one is configured. The first
enumeration met in the order of that walk gives the values of a key.

### Examples

```pycon
>>> sets = value_sets({"properties": {
...     "kind": {"enum": ["major", "minor"]},
...     "labels": {"type": "array", "items": {"enum": ["x", "y"]}},
...     "context_relations": {"items": {"properties": {"relation": {"enum": ["pairs-with"]}}}},
...     "title": {"type": "string"}}}, "metadata.schema.yml")
>>> dict(sets.values), sets.relations
({'kind': ('major', 'minor'), 'labels': ('x', 'y')}, frozenset({'pairs-with'}))
>>> sorted(sets.declared)
['context_relations', 'kind', 'labels', 'title']
>>> sets.order
('kind', 'labels', 'context_relations', 'title')
```

<a id="anagraphe.indexes.value_sets.RELATIONS_KEY"></a>

### anagraphe.indexes.value_sets.RELATIONS_KEY *= 'context_relations'*

The key of an index stating relations between its members, and the field of each relation.

<a id="anagraphe.indexes.value_sets.ValueSets"></a>

### *class* anagraphe.indexes.value_sets.ValueSets(values=<factory>, relations=None, declared=None, order=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The closed value sets read from a metadata schema.

<a id="anagraphe.indexes.value_sets.ValueSets.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]]*

The values of each key holding an enumeration, in their listed order, each compared in the
form that a filter compares, so a boolean reads in lowercase.

<a id="anagraphe.indexes.value_sets.ValueSets.relations"></a>

#### relations *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The relations that `context_relations` admits; None when the schema enumerates none, so
that any relation is admitted.

<a id="anagraphe.indexes.value_sets.ValueSets.declared"></a>

#### declared *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The top-level properties that the schema declares; None without a metadata schema.

<a id="anagraphe.indexes.value_sets.ValueSets.order"></a>

#### order *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The keys of the `properties` of the root of the schema, in their listed order.

<a id="anagraphe.indexes.value_sets.value_sets"></a>

### anagraphe.indexes.value_sets.value_sets(document, rel, reader=None)

Return the value sets of a parsed metadata schema, the file `rel` of the repository.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the schema is not a mapping, or a `$ref` of the walk names no readable node.

<a id="anagraphe.indexes.value_sets.read_value_sets"></a>

### anagraphe.indexes.value_sets.read_value_sets(root, path, registry=None)

Read the value sets of the metadata schema at `path`, inside the repository at `root`,
its absolute references resolved through the schema registry when one is given.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the schema cannot be read or parsed, or a reference of it names no readable node.

<a id="module-anagraphe.indexes.slots"></a>

Slots of an index: its groups, its dependencies, its contextual relations, and the units written
outside the slots.

The index of a collection is the specification of that collection (ADR 0002). Its key `groups`
declares each group: its membership, its ordering mode and its order, its nesting, and the keys
displayed after each entry. The generator renders the groups inside one region
`<!-- index groups -->`. The key `external` lists the files outside the folder on which the
index depends, each with its use in `for`, and the key `context_relations` states the
distinctions between two members. Outside the frontmatter and the generated regions, an index
admits only its H1 heading, callouts `[!IMPORTANT]` and `[!WARNING]`, and embedded views.
[`prose_units()`](#anagraphe.indexes.slots.prose_units) lists every other unit, so that the generator reports it until it moves to
its owner.

Every link of a slot names its file from the repository root.

### Examples

```pycon
>>> groups, problems = parse_groups([{"id": "core", "heading": "Core", "show": ["purpose"]},
...                                  {"id": "*"}])
>>> [(group.id, group.heading, group.show) for group in groups], problems
([('core', 'Core', ('purpose',)), ('*', None, ())], [])
```

<a id="anagraphe.indexes.slots.COMMON_KEYS"></a>

### anagraphe.indexes.slots.COMMON_KEYS *= frozenset({'context_relations', 'external', 'files', 'groups', 'index_type'})*

the type and the slots. No index-type
schema declares them, since the parsers of this module check their values.

* **Type:**
  The keys that Anagraphe reads in an index of any type

<a id="anagraphe.indexes.slots.GROUP_KEYS"></a>

### anagraphe.indexes.slots.GROUP_KEYS *= frozenset({'description', 'heading', 'id', 'members', 'mode', 'nest', 'order', 'sequence', 'show', 'sort', 'where'})*

The keys of one group, the id alone being required.

<a id="anagraphe.indexes.slots.MODES"></a>

### anagraphe.indexes.slots.MODES *= ('registry', 'sequence')*

The ordering modes that a group may name with `mode`.

<a id="anagraphe.indexes.slots.SORT_KEYS"></a>

### anagraphe.indexes.slots.SORT_KEYS *= ('title', 'file')*

the
title and the file name. The key bound to the field `date` also sorts by date (ADR 0013).

* **Type:**
  The sort names handled apart from the keys of the members, the first being the default

<a id="anagraphe.indexes.slots.FILE_KEYS"></a>

### anagraphe.indexes.slots.FILE_KEYS *= frozenset({'file', 'group', 'title'})*

The keys of one file listed by an index without being a note, the group alone being optional;
an entry also takes the key bound to the field `description`.

<a id="anagraphe.indexes.slots.RELATION_KEYS"></a>

### anagraphe.indexes.slots.RELATION_KEYS *= frozenset({'for', 'relation', 'source', 'target'})*

The keys of one contextual relation, `for` alone being optional.

<a id="anagraphe.indexes.slots.EXTERNAL_KEYS"></a>

### anagraphe.indexes.slots.EXTERNAL_KEYS *= frozenset({'for', 'target'})*

The keys of one dependency listed by `external`, both required.

<a id="anagraphe.indexes.slots.ADMITTED_CALLOUTS"></a>

### anagraphe.indexes.slots.ADMITTED_CALLOUTS *= frozenset({'IMPORTANT', 'WARNING'})*

a convention binding in the folder, and a caveat.

* **Type:**
  The callouts that an index may hold

<a id="anagraphe.indexes.slots.VIEW_LANGUAGES"></a>

### anagraphe.indexes.slots.VIEW_LANGUAGES *= frozenset({'base', 'dataview'})*

The code blocks embedding a view, which an index may hold beside its slots.

<a id="anagraphe.indexes.slots.CALLOUT"></a>

### anagraphe.indexes.slots.CALLOUT *= re.compile('^>\\\\s\*\\\\[!(?P<type>[A-Za-z]+)\\\\][-+]?\\\\s\*(?P<title>.\*)$')*

The opening of a callout, capturing its type and its title.

<a id="anagraphe.indexes.slots.TITLE_WORDS"></a>

### anagraphe.indexes.slots.TITLE_WORDS *= 6*

The most words that the title of a callout may hold.

<a id="anagraphe.indexes.slots.GroupSpec"></a>

### *class* anagraphe.indexes.slots.GroupSpec(id, heading=None, description=None, mode=None, sort=('title',), order=(), show=(), where=(), members=None, sequence=None, nest=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One group of an index, as its frontmatter declares it.

<a id="anagraphe.indexes.slots.GroupSpec.id"></a>

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.GroupSpec.heading"></a>

#### heading *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.indexes.slots.GroupSpec.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

One sentence describing the group, written under its heading.

<a id="anagraphe.indexes.slots.GroupSpec.mode"></a>

#### mode *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The declared ordering mode, among `MODES`, or None for the default mode of the type.

<a id="anagraphe.indexes.slots.GroupSpec.sort"></a>

#### sort *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('title',)*

The keys of the order, the first deciding, each later one breaking the ties of the former.

<a id="anagraphe.indexes.slots.GroupSpec.order"></a>

#### order *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The order of the values of the first sort key, overriding its declared values.

<a id="anagraphe.indexes.slots.GroupSpec.show"></a>

#### show *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="anagraphe.indexes.slots.GroupSpec.where"></a>

#### where *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]], ...]* *= ()*

The key values selecting the members of the group, each key admitting a set of values.

<a id="anagraphe.indexes.slots.GroupSpec.members"></a>

#### members *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The files listed explicitly as members, or None when the group lists none.

<a id="anagraphe.indexes.slots.GroupSpec.sequence"></a>

#### sequence *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The files giving the order of a sequence, or None when the group declares none.

<a id="anagraphe.indexes.slots.GroupSpec.nest"></a>

#### nest *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The key, as a dotted path, naming the parent of each member within the group.

<a id="anagraphe.indexes.slots.GroupSpec.links"></a>

#### *property* links *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

its members, else the sequence of a group
declaring no filter.

### Examples

```pycon
>>> GroupSpec("parts", sequence=("m/a.md", "m/b.md")).links
('m/a.md', 'm/b.md')
>>> GroupSpec("minors", where=(("kind", ("minor",)),), sequence=("m/a.md",)).links
()
```

* **Type:**
  The files that the group holds by name

<a id="anagraphe.indexes.slots.GroupSpec.selects"></a>

#### selects(data)

Whether the frontmatter of a member matches every key value of the group.

### Examples

```pycon
>>> GroupSpec("majors", where=(("kind", ("major",)),)).selects({"kind": "major"})
True
>>> GroupSpec("undone", where=(("done", ("false",)),)).selects({"done": False})
True
>>> GroupSpec("tagged", where=(("tags", ("x",)),)).selects({"tags": ["y", "x"]})
True
```

<a id="anagraphe.indexes.slots.FileSpec"></a>

### *class* anagraphe.indexes.slots.FileSpec(file, title, description=None, group='\*')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A file that an index lists without reading it, such as a PDF, with its declared entry.

<a id="anagraphe.indexes.slots.FileSpec.file"></a>

#### file *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.FileSpec.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.FileSpec.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The value of the key bound to the field `description`.

<a id="anagraphe.indexes.slots.FileSpec.group"></a>

#### group *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\*'*

<a id="anagraphe.indexes.slots.ExternalSpec"></a>

### *class* anagraphe.indexes.slots.ExternalSpec(target, use)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A file outside the folder of an index, on which the index depends.

The file lies in the repository, or elsewhere when its link is a URL, such as the permalink of
a file of another repository.

### Examples

```pycon
>>> ExternalSpec("https://example.org/a.md", "the bound").remote
True
>>> ExternalSpec("shared/a.md", "the bound").remote
False
```

<a id="anagraphe.indexes.slots.ExternalSpec.target"></a>

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The repository-relative path of the file, or the whole URL of a remote file.

<a id="anagraphe.indexes.slots.ExternalSpec.use"></a>

#### use *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The use of the file by the index, stated under `for`.

<a id="anagraphe.indexes.slots.ExternalSpec.remote"></a>

#### *property* remote *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the file lies outside the repository, named by a URL.

<a id="anagraphe.indexes.slots.ContextRelation"></a>

### *class* anagraphe.indexes.slots.ContextRelation(source, relation, target, use=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A relation between two members, holding only within the collection of one index.

<a id="anagraphe.indexes.slots.ContextRelation.source"></a>

#### source *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.ContextRelation.relation"></a>

#### relation *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.ContextRelation.target"></a>

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.slots.ContextRelation.use"></a>

#### use *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The criterion of the relation, such as the property separating two notes.

<a id="anagraphe.indexes.slots.as_strings"></a>

### anagraphe.indexes.slots.as_strings(value)

Return a list or a comma-separated string as a tuple of strings.

<a id="anagraphe.indexes.slots.parse_groups"></a>

### anagraphe.indexes.slots.parse_groups(value)

Parse the key `groups` of an index, and list its problems.

### Examples

```pycon
>>> parse_groups([{"id": "core"}, {"id": "core", "colour": "red"}, "loose"])[1]
['group 2: unknown keys: colour', 'group 2: the id core is declared twice', 'group 3: must be a mapping with an id']
>>> groups, problems = parse_groups([{"id": "parts", "mode": "construction",
...     "sort": ["kind", "date"], "sequence": ["[A](m/a.md)", "m/b.md"]}])
>>> groups[0].sort, groups[0].sequence, groups[0].mode
(('kind', 'date'), ('m/a.md',), None)
>>> problems
['group 1: the mode construction is retired: use registry, sorted by a key, or sequence, ordered by a list of links', 'group 1: sequence item 2 is not a link [Title](path.md): m/b.md']
```

<a id="anagraphe.indexes.slots.parse_external"></a>

### anagraphe.indexes.slots.parse_external(value)

Parse the key `external` of an index, and list its problems.

### Examples

```pycon
>>> parse_external([{"target": "[Basics](notes/basics.md)", "for": "the basics"},
...                 {"target": "notes/x.md"}])
((ExternalSpec(target='notes/basics.md', use='the basics'),), ['external 2: keys must be target and for', 'external 2: target is not a link [Title](path.md): notes/x.md'])
>>> parse_external([{"target": "[Rule](https://example.org/r.md)", "for": "the rule"}])[0]
(ExternalSpec(target='https://example.org/r.md', use='the rule'),)
```

<a id="anagraphe.indexes.slots.parse_files"></a>

### anagraphe.indexes.slots.parse_files(value, description='description')

Parse the key `files` of an index, and list its problems.

`description` is the key bound to the field `description`, None when the field is removed.

### Examples

```pycon
>>> parse_files([{"file": "guide.pdf", "title": "User guide"}, {"file": "x.pdf"}])
((FileSpec(file='guide.pdf', title='User guide', description=None, group='*'),), ['file 2: must be a mapping with a file and a title'])
>>> parse_files([{"file": "g.pdf", "title": "Guide", "purpose": "Read it"}], "purpose")[0]
(FileSpec(file='g.pdf', title='Guide', description='Read it', group='*'),)
```

<a id="anagraphe.indexes.slots.parse_context_relations"></a>

### anagraphe.indexes.slots.parse_context_relations(value)

Parse the key `context_relations` of an index, and list its problems.

### Examples

```pycon
>>> relations, problems = parse_context_relations([
...     {"source": "[A](m/a.md)", "relation": "pairs-with", "target": "[B](m/b.md)",
...      "for": "the scale of the claim"}, {"source": "m/a.md"}])
>>> relations[0].target, problems
('m/b.md', ['relation 2: keys must be source, relation, target and optionally for', 'relation 2: source is not a link [Title](path.md): m/a.md', 'relation 2: target is not a link [Title](path.md): '])
```

<a id="anagraphe.indexes.slots.prose_units"></a>

### anagraphe.indexes.slots.prose_units(text)

Return the units of an index written outside its slots, as `(line, description)`.

The frontmatter, the generated regions, the H1 heading, the admitted callouts and the embedded
views are skipped, and so is the heading of a control block, which belongs to that block. An
admitted callout needs a brief title naming its topic, and a body. Each other unit, a run of
lines without a blank line, is reported once.

### Examples

```pycon
>>> text = ("---\nrole: index\n---\n\n# Module\n\nA paragraph.\n\n> [!WARNING] Kept\n"
...         "> body\n\n> [!NOTE] Moved\n\n<!-- index groups -->\n## A\n<!-- /index -->\n"
...         "\n- [Loose](loose.md)\n\n> [!IMPORTANT] A rule stated as its title.\n")
>>> [line for line, _description in prose_units(text)]
[7, 12, 18, 20]
```

<a id="module-anagraphe.indexes.membership"></a>

Membership of the groups of one index.

The index of a collection assigns each of its members to one group (ADR 0002), in three steps:

1. a group holds by name the files listed in its `members`, else those listed in the
   `sequence` of a group declaring no filter. A file named by two groups belongs to the first,
   and the second name is reported;
2. a member held by no name belongs to the first group whose filter `where` it matches;
3. any other member belongs to the catch-all group `*`, where the index declares one.

A member placed by none of the three steps is absent from the assignment, so that the generator
reports it. The checks of the membership are reported on the index, since the index declares it.

### Examples

```pycon
>>> groups = (GroupSpec("parts", sequence=("m/b.md",)),
...           GroupSpec("minors", where=(("kind", ("minor",)),)), GroupSpec("*"))
>>> members = [Note("m/a.md", data={"kind": "minor"}), Note("m/b.md", data={"kind": "minor"}),
...            Note("m/c.md")]
>>> membership = assign("m/_index.md", groups, members, {}, lambda rel: True)
>>> membership.assigned, membership.issues
({'m/a.md': 'minors', 'm/b.md': 'parts', 'm/c.md': '*'}, [])
```

<a id="anagraphe.indexes.membership.Membership"></a>

### *class* anagraphe.indexes.membership.Membership(assigned=<factory>, issues=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The group of each placed member, and the issues of the declared membership.

<a id="anagraphe.indexes.membership.Membership.assigned"></a>

#### assigned *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The id of the group holding each placed member, by repository-relative path.

<a id="anagraphe.indexes.membership.Membership.issues"></a>

#### issues *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[Issue]*

<a id="anagraphe.indexes.membership.assign"></a>

### anagraphe.indexes.membership.assign(index_rel, groups, members, values, exists)

Assign each member of an index to one of its groups, and report the declared membership.

* **Parameters:**
  * **index_rel** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Repository-relative path of the index, where the issues are located.
  * **groups** ([*Sequence*](https://docs.python.org/3/library/typing.html#typing.Sequence) *[*[*GroupSpec*](#anagraphe.indexes.slots.GroupSpec) *]*) – The groups declared by the index, in their order.
  * **members** ([*Sequence*](https://docs.python.org/3/library/typing.html#typing.Sequence) *[*[*Note*](#anagraphe.indexes.notes.Note) *]*) – The files that the index lists.
  * **values** ([*Mapping*](https://docs.python.org/3/library/typing.html#typing.Mapping) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]* *]*) – The declared values of each categorical key.
  * **exists** ([*Callable*](https://docs.python.org/3/library/typing.html#typing.Callable) *[* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *,* [*bool*](https://docs.python.org/3/builtins/functions.html#bool) *]*) – Whether a repository-relative path names a file, which separates a link naming no file
    from a link naming a file that the index does not list.

<a id="module-anagraphe.indexes.order"></a>

Order of the members of one group, under the ordering mode of the group.

ADR 0002 admits two modes, each with one source of order:

- a **registry** sorts its members by the sort keys of the group: the title, the file name, the
  key bound to the field `date`, or any key of the members. Each later key breaks the ties of the former. A categorical
  key sorts in the order of the values that the metadata schema enumerates for it, or in the
  order that the group states in `order` for its first sort key;
- a **sequence** follows a list of files: the build manifest of the folder where one exists, else
  the sequence of the group. The members absent from that list follow it, in the order of the
  sort keys.

A key of the members compares its values by their type: the numbers, as YAML reads them, by
value, then the other values as text. A categorical key ranks its values first, and the values
that its order omits follow, compared in the same way. Every order ends with the title, then the
path of the member, compared by codepoint, so no two members tie. The order never reads a status,
so a change of status moves no entry.

<a id="anagraphe.indexes.order.DATE_PREFIX"></a>

### anagraphe.indexes.order.DATE_PREFIX *= re.compile('^(\\\\d{4}-\\\\d{2}(?:-\\\\d{2})?)')*

An ISO date opening a file name, by month or by day.

<a id="anagraphe.indexes.order.Ordering"></a>

### *class* anagraphe.indexes.order.Ordering(members=<factory>, unsequenced=<factory>, outside=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The ordered members of a group, and the parts of its source of order left unused.

<a id="anagraphe.indexes.order.Ordering.members"></a>

#### members *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Note](#anagraphe.indexes.notes.Note)]*

<a id="anagraphe.indexes.order.Ordering.unsequenced"></a>

#### unsequenced *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Note](#anagraphe.indexes.notes.Note)]*

Members of a sequence group that the sequence does not list.

<a id="anagraphe.indexes.order.Ordering.outside"></a>

#### outside *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

Files listed by a sequence that the group does not hold.

<a id="anagraphe.indexes.order.date_of"></a>

### anagraphe.indexes.order.date_of(note)

Return the date of a member: its field `date`, else the ISO date opening its file name.

### Examples

```pycon
>>> date_of(Note("items/2001-02-03_major.md")), date_of(Note("x.md", date="2001-03"))
('2001-02-03', '2001-03')
```

<a id="anagraphe.indexes.order.held"></a>

### anagraphe.indexes.order.held(value)

Whether a key holds one value that a sort can compare, a list or a mapping holding none.

<a id="anagraphe.indexes.order.typed"></a>

### anagraphe.indexes.order.typed(value)

Return the comparable form of one held value: a number before any text, by value.

A boolean is no number: it compares as its text, in lowercase.

### Examples

```pycon
>>> sorted([10, "late", 2, 1.5], key=typed)
[1.5, 2, 10, 'late']
>>> typed(True)
(1, 0.0, 'true')
```

<a id="anagraphe.indexes.order.Collation"></a>

### *class* anagraphe.indexes.order.Collation(keys=('title', ), ranks=<factory>, date_key='date')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The sort keys of a group, and the ranked values of each categorical key among them.

### Examples

```pycon
>>> notes = [Note("b.md", title="alpha"), Note("a.md", title="Beta"),
...          Note("2026-01-02_c.md", title="Gamma")]
>>> [note.rel for note in sorted(notes, key=Collation().key)]
['b.md', 'a.md', '2026-01-02_c.md']
>>> [note.rel for note in sorted(notes, key=Collation(("date",)).key)]
['2026-01-02_c.md', 'b.md', 'a.md']
>>> [note.rel for note in sorted(notes, key=Collation(("created",), date_key="created").key)]
['2026-01-02_c.md', 'b.md', 'a.md']
>>> members = [Note("x.md", title="X", data={"kind": "minor", "day": "2"}),
...          Note("y.md", title="Y", data={"kind": "major", "day": "3"}),
...          Note("z.md", title="Z", data={"kind": "minor", "day": "1"})]
>>> by_kind = Collation(("kind", "day"), {"kind": ("major", "minor")})
>>> [note.rel for note in sorted(members, key=by_kind.key)]
['y.md', 'z.md', 'x.md']
```

<a id="anagraphe.indexes.order.Collation.keys"></a>

#### keys *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('title',)*

<a id="anagraphe.indexes.order.Collation.ranks"></a>

#### ranks *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]]*

The values of each categorical key, in their order.

<a id="anagraphe.indexes.order.Collation.date_key"></a>

#### date_key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= 'date'*

The key bound to the field `date`, which sorts by date; None when the field is removed.

<a id="anagraphe.indexes.order.Collation.special"></a>

#### special(name)

Whether a sort name sorts by a field: the title, the file name or the date.

### Examples

```pycon
>>> Collation(date_key="created").special("created"), Collation().special("kind")
(True, False)
```

<a id="anagraphe.indexes.order.Collation.of"></a>

#### *classmethod* of(group, values, date_key='date')

Return the collation of a group, its `order` overriding the declared values.

### Examples

```pycon
>>> group = GroupSpec("minors", sort=("kind", "status"), order=("minor", "major"))
>>> Collation.of(group, {"kind": ("major", "minor"), "status": ("new", "old")}).ranks
{'kind': ('minor', 'major'), 'status': ('new', 'old')}
```

<a id="anagraphe.indexes.order.Collation.key"></a>

#### key(note)

Return the sort key of a member, ending with its title and its path.

<a id="anagraphe.indexes.order.Collation.undeclared"></a>

#### undeclared(note)

Return each categorical key whose value, held by a member, is absent from its order.

### Examples

```pycon
>>> Collation(("kind",), {"kind": ("minor",)}).undeclared(Note("x.md", data={"kind": "demo"}))
[('kind', 'demo')]
```

<a id="anagraphe.indexes.order.order_registry"></a>

### anagraphe.indexes.order.order_registry(members, collation)

Order the members of a registry group by its collation alone.

<a id="anagraphe.indexes.order.order_sequence"></a>

### anagraphe.indexes.order.order_sequence(members, sequence, collation)

Order the members of a sequence group by a list of repository-relative paths.

### Examples

```pycon
>>> members = [Note("m/b.md"), Note("m/a.md"), Note("m/extra.md")]
>>> ordering = order_sequence(members, ["m/b.md", "m/a.md", "m/gone.md"], Collation())
>>> [note.rel for note in ordering.members], ordering.outside
(['m/b.md', 'm/a.md', 'm/extra.md'], ['m/gone.md'])
```

<a id="module-anagraphe.indexes.fields"></a>

Fields that describe a file in its index entry, and the rules that each value obeys.

The fields of the index protocol are read under the keys that `indexes.field_keys` binds
(ADR 0013), as `anagraphe_read._indexes.fields.FieldKeys` resolves them. The section
`indexes` supplies the closed value sets of the categorical keys and the relations admitted by
the table `context_relations` of an index, read from the enumerations of its metadata schema, and
the statuses of an archived note, under `archived_statuses`. The form of a prose field, such as a
description, is not checked by Anagraphe.

Every validator returns a list of problems, each a short lowercase clause, and an empty list for
a valid value. The caller attaches the file and the kind of issue.

### Examples

```pycon
>>> rules = FieldRules({"kind": ("major", "minor")}, frozenset({"pairs-with"}), ("archived",))
>>> rules.values["kind"], sorted(rules.relations or ()), rules.archived
(('major', 'minor'), ['pairs-with'], ('archived',))
```

<a id="anagraphe.indexes.fields.FieldRules"></a>

### *class* anagraphe.indexes.fields.FieldRules(values=<factory>, relations=None, archived=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The rules of the entry fields, supplied by the section `indexes`.

<a id="anagraphe.indexes.fields.FieldRules.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]]*

The declared values of each categorical key, in their declared order.

<a id="anagraphe.indexes.fields.FieldRules.relations"></a>

#### relations *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The relations admitted by the table `context_relations` of an index; None when the
metadata schema enumerates none, so that any relation is admitted.

<a id="anagraphe.indexes.fields.FieldRules.archived"></a>

#### archived *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The statuses of an archived note, the only notes that may declare `superseded_by`.

<a id="anagraphe.indexes.fields.FieldRules.check_superseded"></a>

#### check_superseded(status)

Return the problems of a note declaring `superseded_by`, whose status must be archived.

### Examples

```pycon
>>> rules = FieldRules(archived=("archived",))
>>> rules.check_superseded("archived"), rules.check_superseded("new")
([], ['the status new is not declared under indexes.archived_statuses: archived'])
>>> FieldRules().check_superseded(None)
['the file declares no status']
```

<a id="module-anagraphe.indexes.notes"></a>

Reading of the files that an index lists: their entry fields, their title and their slots.

A file carries its fields where its declared metadata source writes them: by default, a Markdown
note in its frontmatter, and a YAML record at its top level overridden by its block `metadata`.
Every member is read into one record, [`Note`](#anagraphe.indexes.notes.Note), so the ordering, the rendering and the checks
treat them alike. A file without a metadata source, such as a PDF, is read from its path alone. A note
holds only its intrinsic properties (ADR 0002): the order, the nesting and the grouping of the
members are read from the index of their collection. A [`NoteReader`](#anagraphe.indexes.notes.NoteReader) reads each file once
and caches the record, since a child index is read both as a member and as an index.

Each field of the index protocol is read under the key that `indexes.field_keys` binds to it
(ADR 0013), so a [`Note`](#anagraphe.indexes.notes.Note) names the fields, not the keys of one repository.

<a id="anagraphe.indexes.notes.HEADING"></a>

### anagraphe.indexes.notes.HEADING *= re.compile('^# (.+?)\\\\s\*$', re.MULTILINE)*

An H1 heading.

<a id="anagraphe.indexes.notes.Note"></a>

### *class* anagraphe.indexes.notes.Note(rel, role=None, status=None, title=None, heading=None, index=None, description=None, details=(), blocked_by=(), superseded_by=None, index_type=None, date=None, groups=(), context_relations=(), files=(), external=(), slot_problems=(), data=<factory>, reads_metadata=True, metadata_problem=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The fields of one file that an index entry displays or that a check reads.

<a id="anagraphe.indexes.notes.Note.rel"></a>

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Vault-relative path, in POSIX form.

<a id="anagraphe.indexes.notes.Note.role"></a>

#### role *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.indexes.notes.Note.status"></a>

#### status *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.indexes.notes.Note.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The field `title`, by default the first alias.

<a id="anagraphe.indexes.notes.Note.heading"></a>

#### heading *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

H1 heading of a Markdown note, None for a YAML specification.

<a id="anagraphe.indexes.notes.Note.index"></a>

#### index *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Vault-relative path named by the field `index`.

<a id="anagraphe.indexes.notes.Note.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The field `description`, displayed after the title.

<a id="anagraphe.indexes.notes.Note.details"></a>

#### details *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The field `details`, each clause displayed on a line below the entry.

<a id="anagraphe.indexes.notes.Note.blocked_by"></a>

#### blocked_by *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="anagraphe.indexes.notes.Note.superseded_by"></a>

#### superseded_by *: [Any](https://docs.python.org/3/library/typing.html#typing.Any)* *= None*

The value of the field `superseded_by`, None when the file declares none.

<a id="anagraphe.indexes.notes.Note.index_type"></a>

#### index_type *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The type declared by an index in `index_type`.

<a id="anagraphe.indexes.notes.Note.date"></a>

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The field `date` in ISO form, read by a group sorted by the key of that field.

<a id="anagraphe.indexes.notes.Note.groups"></a>

#### groups *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[GroupSpec](#anagraphe.indexes.slots.GroupSpec), ...]* *= ()*

The groups declared by an index, rendered in its region `<!-- index groups -->`.

<a id="anagraphe.indexes.notes.Note.context_relations"></a>

#### context_relations *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[ContextRelation](#anagraphe.indexes.slots.ContextRelation), ...]* *= ()*

The relations declared by an index between two of its members.

<a id="anagraphe.indexes.notes.Note.files"></a>

#### files *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[FileSpec](#anagraphe.indexes.slots.FileSpec), ...]* *= ()*

The files that an index lists without reading them, each with its declared entry.

<a id="anagraphe.indexes.notes.Note.external"></a>

#### external *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[ExternalSpec](#anagraphe.indexes.slots.ExternalSpec), ...]* *= ()*

The files outside its folder on which an index depends.

<a id="anagraphe.indexes.notes.Note.slot_problems"></a>

#### slot_problems *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The problems of the keys `groups`, `context_relations`, `files` and `external`.

<a id="anagraphe.indexes.notes.Note.data"></a>

#### data *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

The whole frontmatter, read by a group filtering its members or displaying a key.

<a id="anagraphe.indexes.notes.Note.reads_metadata"></a>

#### reads_metadata *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

Whether a metadata source is declared for the file, so that it can declare its entry fields.

<a id="anagraphe.indexes.notes.Note.metadata_problem"></a>

#### metadata_problem *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Why the metadata of the file cannot be parsed, None when it can; its fields are then empty.

<a id="anagraphe.indexes.notes.iso_date"></a>

### anagraphe.indexes.notes.iso_date(value)

Return a date value in ISO form, as YAML parses it or as written, and None when absent.

### Examples

```pycon
>>> import datetime
>>> iso_date(datetime.date(2001, 2, 3)), iso_date("2001-02"), iso_date(None)
('2001-02-03', '2001-02', None)
```

<a id="anagraphe.indexes.notes.as_tuple"></a>

### anagraphe.indexes.notes.as_tuple(value)

Return a list value as a tuple of strings, and an absent value as an empty tuple.

<a id="anagraphe.indexes.notes.NoteReader"></a>

### *class* anagraphe.indexes.notes.NoteReader(root, metadata=None, keys=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read repository files into [`Note`](#anagraphe.indexes.notes.Note) records, each file once, through their sources.

<a id="anagraphe.indexes.notes.NoteReader.read"></a>

#### read(rel)

Return a repository-relative record, or none when the file does not exist.

<a id="module-anagraphe.indexes.render"></a>

Rendering of the entries of one block, as Markdown list items.

Each entry opens with the title of the member, linked by its path relative to the index. The
keys named by the block follow, each rendered as the field that `indexes.field_keys` binds to it
(ADR 0013): the description after a colon, then the status, the blockers and any other displayed
key inside parentheses, in the order of the block, then one nested item per clause of the details.
A key bound to no field keeps the generic rendering. A field path displays the values held below a
key, such as `authors[*].name`. A displayed value written as one link names its
file from the repository root, as every frontmatter link does, so the region writes its path
relative to the index, as it writes the link of each entry. The rendering is a pure function of the
members and of the block, so a second run writes the same text.

<a id="anagraphe.indexes.render.title_of"></a>

### anagraphe.indexes.render.title_of(note)

Return the title of a file: its first alias, else its file name without suffix.

### Examples

```pycon
>>> title_of(Note("notes/lemma.md"))
'lemma'
```

<a id="anagraphe.indexes.render.link_to"></a>

### anagraphe.indexes.render.link_to(note, index_dir)

Return the path of a file relative to the folder of an index, encoded for a link.

A link destination admits `!` as written, so a file named `!index.md` keeps its name, as
the rewriting of the pointers spells it.

### Examples

```pycon
>>> link_to(Note("persons/Jane Doe.md"), "persons")
'Jane%20Doe.md'
>>> link_to(Note("m/sub/!index.md"), "m")
'sub/!index.md'
```

<a id="anagraphe.indexes.render.render_entry"></a>

### anagraphe.indexes.render.render_entry(note, index_dir, show, keys=None)

Return the lines of one entry, the nested clauses of its details included.

`show` names keys of the members, or field paths into them; `keys` binds the keys to the
fields, by default under the default keys.

### Examples

```pycon
>>> note = Note("notes/lemma.md", status="new", title="Lemma", description="derives the bound",
...             details=("the value is finite",), blocked_by=("first-draft",))
>>> render_entry(note, "notes", ("description", "status", "blocked_by", "details"))
['- [Lemma](lemma.md): derives the bound (new, blocked by first-draft)', '  - the value is finite']
>>> vault = FieldKeys.parse({"description": "purpose"}, "field_keys")
>>> render_entry(note, "notes", ("purpose",), vault)
['- [Lemma](lemma.md): derives the bound']
>>> render_entry(Note("s.md", title="Item", status="open",
...                   data={"authors": ["Ann Lee", "Bo Wu"], "done": False}),
...              "", ("authors", "done", "status"))
['- [Item](s.md) (Ann Lee, Bo Wu, not done, open)']
>>> render_entry(Note("m/archive/old.md", title="Old",
...                   data={"superseded_by": "[New](m/new.md#^claim)"}),
...              "m/archive", ("superseded_by",))
['- [Old](old.md) ([New](../new.md#^claim))']
```

<a id="anagraphe.indexes.render.render_body"></a>

### anagraphe.indexes.render.render_body(notes, index_dir, show, depths=None, keys=None)

Return the text written between the two markers of a block, one entry per member.

A member of depth `d` is indented by `d` levels, beneath the member before it.

<a id="module-anagraphe.indexes.blocks"></a>

Generated regions of an index: their markers, and the rewriting of their body.

A region opens with `<!-- index <parameter> -->` and closes with `<!-- /index -->`. Two regions
exist, as the decision on index slots fixes:

- `groups` renders the groups that the index declares in its frontmatter, each under its heading
  and its description. The membership, the mode, the order, the nesting and the displayed fields
  of each group belong to its declaration;
- `control` lists the control files present in the folder: the files that the type of the index
  expects, then the files of a role that the index never lists as entries. It admits
  `show=<key>,<key>`, naming the keys displayed beside each title: the keys that
  `indexes.field_keys` binds to the fields `description`, `status`, `blocked_by` and
  `details`.

Everything outside the markers belongs to the author, and the generator rewrites only the lines
between them.

### Examples

```pycon
>>> text = "Intro\n<!-- index groups -->\n- old\n<!-- /index -->\nEnd\n"
>>> [block.region for block in parse_blocks(text)]
[True]
>>> replace_bodies(text, ["- new\n"])
'Intro\n<!-- index groups -->\n- new\n<!-- /index -->\nEnd\n'
```

<a id="anagraphe.indexes.blocks.BLOCK"></a>

### anagraphe.indexes.blocks.BLOCK *= re.compile('(?P<open><!-- index(?P<params>(?: [^\\\\s>]+)\*) -->\\\\n)(?P<body>.\*?)(?P<close><!-- /index -->)', re.DOTALL)*

An opening marker, its parameters, the body, and the closing marker.

<a id="anagraphe.indexes.blocks.DISPLAY_FIELDS"></a>

### anagraphe.indexes.blocks.DISPLAY_FIELDS *= (IndexField.DESCRIPTION, IndexField.STATUS, IndexField.BLOCKED_BY, IndexField.DETAILS)*

The fields that the control block may display beside each title, in their display order.

<a id="anagraphe.indexes.blocks.PARAMETERS"></a>

### anagraphe.indexes.blocks.PARAMETERS *= frozenset({'control', 'groups', 'show'})*

The parameters admitted by an opening marker.

<a id="anagraphe.indexes.blocks.Block"></a>

### *class* anagraphe.indexes.blocks.Block(show, body, line, control=False, region=False, problems=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One generated region of an index, between its two markers.

<a id="anagraphe.indexes.blocks.Block.show"></a>

#### show *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

The keys displayed beside each title by the control block, in the order of their fields.

<a id="anagraphe.indexes.blocks.Block.body"></a>

#### body *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The current text between the two markers.

<a id="anagraphe.indexes.blocks.Block.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the opening marker, counted from 1.

<a id="anagraphe.indexes.blocks.Block.control"></a>

#### control *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the region lists the control files of the folder.

<a id="anagraphe.indexes.blocks.Block.region"></a>

#### region *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the region renders the groups declared in the frontmatter of the index.

<a id="anagraphe.indexes.blocks.Block.problems"></a>

#### problems *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

The problems of the opening marker itself.

<a id="anagraphe.indexes.blocks.parse_blocks"></a>

### anagraphe.indexes.blocks.parse_blocks(text, keys=None)

Return the regions of an index text, in their order of appearance.

`keys` binds the displayed fields to their keys, by default under the default keys.

### Examples

```pycon
>>> block = parse_blocks("<!-- index control show=status,description colour=red -->\n<!-- /index -->")[0]
>>> block.show, block.problems
(('description', 'status'), ('unknown parameter: colour',))
>>> vault = FieldKeys.parse({"description": "purpose"}, "field_keys")
>>> parse_blocks("<!-- index control show=purpose -->\n<!-- /index -->", vault)[0].show
('purpose',)
>>> parse_blocks("<!-- index group=core -->\n<!-- /index -->")[0].problems
('unknown parameter: group', 'a marker opens either the region of groups or the control block')
```

<a id="anagraphe.indexes.blocks.replace_bodies"></a>

### anagraphe.indexes.blocks.replace_bodies(text, bodies)

Return the text with the body of each region replaced, in order of appearance.

<a id="module-anagraphe.indexes.retired"></a>

Keys and modes retired by the decision on collection-owned order.

The order, the nesting and the grouping of the members belong to the index of their collection
(ADR 0002). Each construction that stored them elsewhere, or that derived an order from typed
citations, is retired. A leftover construction fails with a message naming its replacement,
so that a repository migrating to this version learns each edit from the report itself.

A retired key is written at one of three places:

- `member`: any file listed by an index, a child index included;
- `note`: a listed file that is not itself an index;
- `index`: the index being generated, or one group of it (`group`).

A repository may tolerate a retired key in some of its files as a declared migration class. The
class names the files by pattern and the migration awaited, and each instance is then reported
as a warning instead of a violation. Only a key declared `migratable` admits a class.

### Examples

```pycon
>>> [entry.key for entry in retired_keys("note", {"cites": [], "group": "core", "purpose": "x"})]
['group', 'cites']
>>> MigrationClass("cites", ("models/*",), "the research records").covers("models/a/b.md")
True
```

<a id="anagraphe.indexes.retired.RetiredKey"></a>

### *class* anagraphe.indexes.retired.RetiredKey(key, scope, replacement, migratable=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One retired key, the place where it is written, and the construction replacing it.

<a id="anagraphe.indexes.retired.RetiredKey.key"></a>

#### key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.retired.RetiredKey.scope"></a>

#### scope *: [Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['member', 'note', 'index', 'group']*

<a id="anagraphe.indexes.retired.RetiredKey.replacement"></a>

#### replacement *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.retired.RetiredKey.migratable"></a>

#### migratable *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether a repository may tolerate the key in a declared migration class.

<a id="anagraphe.indexes.retired.RetiredKey.message"></a>

#### message()

Return the message reporting a leftover instance of the key.

<a id="anagraphe.indexes.retired.RETIRED_KEYS"></a>

### anagraphe.indexes.retired.RETIRED_KEYS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[RetiredKey](#anagraphe.indexes.retired.RetiredKey), ...]* *= (RetiredKey(key='group', scope='member', replacement='the index of the collection assigns its members through the where or the members of a group', migratable=False), RetiredKey(key='cites', scope='note', replacement='the links of the body state the dependencies of a note', migratable=True), RetiredKey(key='cites', scope='index', replacement='external lists the files outside the folder, and context_relations the distinctions between members', migratable=True), RetiredKey(key='sequence', scope='index', replacement='each group of mode sequence holds its own sequence, written as links', migratable=False), RetiredKey(key='goal', scope='index', replacement='an index checks no order against a goal: a group orders its members by a sort key or by a sequence of links, and a goal belongs to a tool of the repository', migratable=False), RetiredKey(key='strategy', scope='group', replacement='a group orders its members by a sort key or by a sequence of links', migratable=False))*

Every retired key, by the place where it is written.

<a id="anagraphe.indexes.retired.RETIRED_MODES"></a>

### anagraphe.indexes.retired.RETIRED_MODES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'construction': 'use registry, sorted by a key, or sequence, ordered by a list of links'}*

Every retired ordering mode, with the modes replacing it.

<a id="anagraphe.indexes.retired.MIGRATABLE_KEYS"></a>

### anagraphe.indexes.retired.MIGRATABLE_KEYS *= frozenset({'cites'})*

The keys that a repository may tolerate in a migration class.

<a id="anagraphe.indexes.retired.retired_mode"></a>

### anagraphe.indexes.retired.retired_mode(mode)

Return the message reporting a retired mode.

### Examples

```pycon
>>> retired_mode("construction")
'the mode construction is retired: use registry, sorted by a key, or sequence, ordered by a list of links'
```

<a id="anagraphe.indexes.retired.retired_keys"></a>

### anagraphe.indexes.retired.retired_keys(scope, data)

Return the retired keys that a mapping declares at one place.

A key retired at the place `member` is also retired at the place `note`, since a note is
a member that is not an index.

<a id="anagraphe.indexes.retired.MigrationClass"></a>

### *class* anagraphe.indexes.retired.MigrationClass(key, patterns, awaits)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Files in which a repository tolerates one retired key until a declared migration.

<a id="anagraphe.indexes.retired.MigrationClass.key"></a>

#### key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.indexes.retired.MigrationClass.patterns"></a>

#### patterns *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

Patterns of repository-relative paths, in `fnmatch` syntax, where `*` crosses `/`.

<a id="anagraphe.indexes.retired.MigrationClass.awaits"></a>

#### awaits *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The migration awaited, named in every warning of the class.

<a id="anagraphe.indexes.retired.MigrationClass.covers"></a>

#### covers(rel)

Whether a repository-relative path belongs to the class.

<a id="anagraphe.indexes.retired.migration_of"></a>

### anagraphe.indexes.retired.migration_of(classes, key, rel)

Return the first migration class tolerating a key in a file, or None.

<a id="module-anagraphe.indexes.kinds"></a>

The kinds of issue that the indexes report, each with its description and default level.

The catalogue lists every kind that `anagraphe.indexes` can report, whether or not a run
reports it, so that a findings log declares the rules that the section evaluates. A new kind of
issue joins the catalogue; the tests compare the catalogue with the kinds written in the sources.

<a id="anagraphe.indexes.kinds.UNREADABLE_METADATA"></a>

### anagraphe.indexes.kinds.UNREADABLE_METADATA *= 'unreadable-metadata'*

The kind of a file whose metadata cannot be parsed, whose fields are therefore left unchecked.

<a id="module-anagraphe.references.service"></a>

<a id="references"></a>

## References

The check of the references of a repository: find, resolve, then apply every rule.

The check reads each selected file through the syntaxes that cover it, locates each candidate in
the metadata or the content of its file, resolves it once, and applies the rules of
[`RULES`](#anagraphe.references.rules.RULES) in their order. A candidate naming no file is a pointer
only when its syntax is strict there. The check then reads the prose of each selected Markdown file
under the rules of [`PROSE_RULES`](#anagraphe.references.rules.PROSE_RULES). When the syntax `record-path`
reads the schemas of the records, the check last reports each invalid mark `x-path` of these
schemas, every contract of the registry read. The check writes no file.

<a id="anagraphe.references.service.UNREADABLE"></a>

### anagraphe.references.service.UNREADABLE *= 'unreadable-file'*

The kind of issue reported for a file whose syntax prevents the extraction of its references.

<a id="anagraphe.references.service.MARKDOWN_SUFFIX"></a>

### anagraphe.references.service.MARKDOWN_SUFFIX *= '.md'*

The suffix of the Markdown files, whose prose the rules of the prose read.

<a id="anagraphe.references.service.KINDS"></a>

### anagraphe.references.service.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='foreign-scheme', description='A target carries a URL scheme outside the declared schemes.', blocking=True, note=False), IssueKind(kind='link-format', description='A pointer is written in a syntax that its convention leaves out.', blocking=True, note=False), IssueKind(kind='heading-fragment', description='A fragment names a heading, where only block anchors are admitted.', blocking=True, note=False), IssueKind(kind='broken', description='The path of a strict syntax names no file.', blocking=True, note=False), IssueKind(kind='unevaluated-search-path', description='A LaTeX graphic names no file, while its main document hides a folder of the search.', blocking=True, note=False), IssueKind(kind='ambiguous-link', description='The end of a path names several files.', blocking=True, note=False), IssueKind(kind='outside-repository', description='The path of a target names a file outside the repository.', blocking=True, note=False), IssueKind(kind='convention', description='A path names its file only under a path style left out by its convention.', blocking=True, note=False), IssueKind(kind='broken-anchor', description='A fragment names no block anchor of the cited file.', blocking=True, note=False), IssueKind(kind='unlinkable-target', description='A pointer cites a file that the declared rules forbid to cite.', blocking=True, note=False), IssueKind(kind='raw-anchor', description='A block anchor token is written in the prose, where a link is due.', blocking=True, note=False), IssueKind(kind='unreadable-file', description='A document read by a syntax of keys cannot be parsed.', blocking=True, note=False), IssueKind(kind='invalid-path-declaration', description='A schema mark x-path names no path style, or sits where a field has no key path.', blocking=True, note=False))*

one per rule of a reference, one per rule of the
prose, then the unreadable file and the invalid mark of a schema.

* **Type:**
  Every kind of issue that the check can report

<a id="anagraphe.references.service.ReferenceChecker"></a>

### *class* anagraphe.references.service.ReferenceChecker(root, config, rules=(ForeignScheme(kind='foreign-scheme', description='A target carries a URL scheme outside the declared schemes.'), LinkFormat(kind='link-format', description='A pointer is written in a syntax that its convention leaves out.'), HeadingFragment(kind='heading-fragment', description='A fragment names a heading, where only block anchors are admitted.'), Broken(kind='broken', description='The path of a strict syntax names no file.'), UnevaluatedSearchPath(kind='unevaluated-search-path', description='A LaTeX graphic names no file, while its main document hides a folder of the search.'), AmbiguousLink(kind='ambiguous-link', description='The end of a path names several files.'), OutsideRepository(kind='outside-repository', description='The path of a target names a file outside the repository.'), PathStyle(kind='convention', description='A path names its file only under a path style left out by its convention.'), BrokenAnchor(kind='broken-anchor', description='A fragment names no block anchor of the cited file.'), UnlinkableTarget(kind='unlinkable-target', description='A pointer cites a file that the declared rules forbid to cite.')), prose_rules=(RawAnchor(kind='raw-anchor', description='A block anchor token is written in the prose, where a link is due.'),))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Check the references of one repository against its declaration.

<a id="anagraphe.references.service.ReferenceChecker.covers"></a>

#### covers(rel)

Whether one syntax reads a repository-relative file.

<a id="anagraphe.references.service.ReferenceChecker.check"></a>

#### check(paths=(), strict=True)

Check the files below the given targets, the whole repository without a target.

When `strict`, a named target holding no file read by a syntax raises a
`TargetError`.

<a id="anagraphe.references.service.ReferenceChecker.check_schemas"></a>

#### check_schemas()

Return the issues of the invalid marks `x-path` of the schemas of the records, whose
fields the syntax `record-path` therefore leaves unread.

<a id="anagraphe.references.service.ReferenceChecker.check_file"></a>

#### check_file(rel)

Return the issues of the references written in one file, then those of its prose.

<a id="anagraphe.references.service.ReferenceChecker.check_prose"></a>

#### check_prose(rel, text)

Return the issues of the prose of a Markdown file, one per passage breaking a rule.

The passage locates its issue at its line, and separates two issues of one kind in one
file as their discriminator.

<a id="anagraphe.references.service.ReferenceChecker.check_reference"></a>

#### check_reference(reference, found=None)

Return the issues of one reference, one per rule that it breaks.

A reference naming no file, or carrying a URL scheme, is no pointer when its syntax is not
strict for its file, so it raises no issue.

<a id="module-anagraphe.references.configuration"></a>

The section `references` of `anagraphe.yml`: how the pointers of a repository are written.

The section declares:

- the URL schemes that a reader resolves outside the repository;
- the syntaxes of the pointers, built-in or declared, with the files to which each applies;
- the conventions of the syntaxes, the path styles and the strictness, by path, type, metadata or
  region;
- the files that the other files must not cite;
- the folders that a build writes, below which a missing file waits for the build;
- the files left unread, after the shared exclusions.

<a id="anagraphe.references.configuration.KINDS"></a>

### anagraphe.references.configuration.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('foreign-scheme', 'link-format', 'heading-fragment', 'broken', 'unevaluated-search-path', 'ambiguous-link', 'outside-repository', 'convention', 'broken-anchor', 'unlinkable-target', 'raw-anchor')*

one per rule of a reference or of the prose.

* **Type:**
  The kinds of issue that `ignore` may name

<a id="anagraphe.references.configuration.UNLINKABLE_KEYS"></a>

### anagraphe.references.configuration.UNLINKABLE_KEYS *= frozenset({'blocking', 'syntaxes', 'target', 'unless'})*

The keys of one entry of `unlinkable`.

<a id="anagraphe.references.configuration.ReferenceConfig"></a>

### *class* anagraphe.references.configuration.ReferenceConfig(exemptions=Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({})), schemes=frozenset({'http', 'https', 'mailto'}), fragments=Fragments.BLOCK, syntaxes=Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None), conventions=Conventions(rules=(), metadata=None), unlinkable=(), build_products=BuildProducts(patterns=()), ignored=frozenset({}), metadata=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The resolved declaration of the references of one repository.

<a id="anagraphe.references.configuration.ReferenceConfig.exemptions"></a>

#### exemptions *: Exemptions* *= Exemptions(patterns=(), filters=(), metadata=None, ignored=frozenset({}), local=frozenset({}))*

<a id="anagraphe.references.configuration.ReferenceConfig.schemes"></a>

#### schemes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({'http', 'https', 'mailto'})*

The URL schemes resolved outside the repository, in lowercase.

<a id="anagraphe.references.configuration.ReferenceConfig.fragments"></a>

#### fragments *: Fragments* *= 'block'*

<a id="anagraphe.references.configuration.ReferenceConfig.syntaxes"></a>

#### syntaxes *: Syntaxes* *= Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None)*

<a id="anagraphe.references.configuration.ReferenceConfig.conventions"></a>

#### conventions *: Conventions* *= Conventions(rules=(), metadata=None)*

<a id="anagraphe.references.configuration.ReferenceConfig.unlinkable"></a>

#### unlinkable *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Unlinkable](#anagraphe.references.rules.Unlinkable), ...]* *= ()*

The files that the other files must not cite.

<a id="anagraphe.references.configuration.ReferenceConfig.build_products"></a>

#### build_products *: [BuildProducts](#anagraphe.references.rules.BuildProducts)* *= BuildProducts(patterns=())*

The folders that a build writes, below which a missing file waits for the build.

<a id="anagraphe.references.configuration.ReferenceConfig.ignored"></a>

#### ignored *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

The kinds of issue that the check does not report.

<a id="anagraphe.references.configuration.ReferenceConfig.metadata"></a>

#### metadata *: MetadataReader | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The metadata of each file, read from its declared source.

<a id="anagraphe.references.configuration.parse_section"></a>

### anagraphe.references.configuration.parse_section(root, raw, shared, metadata=None, field='references', records=None)

Validate and resolve the section `references`, its exemptions added to the shared ones.

The read distribution parses the part that finds and resolves the pointers, the syntax
`record-path` reading the schemas of `records`; the check adds the fragments, the
unlinkable files, the build folders and the ignored kinds.

<a id="module-anagraphe.references.rules"></a>

The rules that a reference obeys, and the rules that the prose of a Markdown file obeys about
references, each reporting one kind of issue.

A rule of [`RULES`](#anagraphe.references.rules.RULES) reads one evaluated reference, [`Subject`](#anagraphe.references.rules.Subject), and returns its
[`Breach`](#anagraphe.references.rules.Breach), or None when the reference obeys it. A rule of [`PROSE_RULES`](#anagraphe.references.rules.PROSE_RULES) reads the prose
of one Markdown file, and yields each [`Passage`](#anagraphe.references.rules.Passage) that breaks it. Both registries fix the kinds
and their order of report. A repository silences a kind under `references.ignore`, and a new rule
extends the check by joining a registry.

<a id="anagraphe.references.rules.Breach"></a>

### *class* anagraphe.references.rules.Breach(detail, blocking=True)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The issue that a reference raises under one rule: its detail, and whether it blocks.

<a id="anagraphe.references.rules.Breach.detail"></a>

#### detail *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.references.rules.Breach.blocking"></a>

#### blocking *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="anagraphe.references.rules.Unlinkable"></a>

### *class* anagraphe.references.rules.Unlinkable(target, unless=None, blocking=True, syntaxes=frozenset({'markdown', 'wikilink'}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Files that the other files must not cite, such as archived or queued notes.

A pointer written in one of `syntaxes` and citing a file that `target` selects breaks the
declaration, unless its holding file meets `unless`. A file that `target` selects may cite
the files that `target` selects.

<a id="anagraphe.references.rules.Unlinkable.target"></a>

#### target *: Condition*

<a id="anagraphe.references.rules.Unlinkable.unless"></a>

#### unless *: Condition | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="anagraphe.references.rules.Unlinkable.blocking"></a>

#### blocking *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="anagraphe.references.rules.Unlinkable.syntaxes"></a>

#### syntaxes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({'markdown', 'wikilink'})*

<a id="anagraphe.references.rules.Unlinkable.reason"></a>

#### reason(metadata)

Return what makes a selected file unlinkable: the values of the filter selecting it.

### Examples

```pycon
>>> from anagraphe_read._core.filters import Filter
>>> rule = Unlinkable(Condition(filters=(Filter((("status", ("queued",)),)),)))
>>> rule.reason({"status": "queued"})
'has status queued'
>>> Unlinkable(Condition(("/drafts/",))).reason({})
'lies at an unlinkable path'
```

<a id="anagraphe.references.rules.BuildProducts"></a>

### *class* anagraphe.references.rules.BuildProducts(patterns=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The folders that a build writes, which a fresh clone lacks until the build runs.

A path that names no file below such a folder is not broken while the folder is absent, since
the build has not yet written the file. Once the folder exists, the build has run, and a missing
file is broken. The patterns follow the syntax of `.gitignore`.

<a id="anagraphe.references.rules.BuildProducts.patterns"></a>

#### patterns *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="anagraphe.references.rules.BuildProducts.folders"></a>

#### folders *: Condition*

<a id="anagraphe.references.rules.BuildProducts.unbuilt"></a>

#### unbuilt(rel, root)

Whether a repository-relative path lies below a declared folder absent from the root.

The outermost folder of the path that a pattern names decides.

### Examples

```pycon
>>> import tempfile
>>> root = Path(tempfile.mkdtemp())
>>> products = BuildProducts(("**/tex/generated/",))
>>> products.unbuilt("doc/tex/generated/body", root)
True
>>> (root / "doc/tex/generated").mkdir(parents=True)
>>> products.unbuilt("doc/tex/generated/body", root)
False
>>> products.unbuilt("doc/tex/body", root)
False
```

<a id="anagraphe.references.rules.Subject"></a>

### *class* anagraphe.references.rules.Subject(reference, target, resolution, convention=Convention(formats=None, styles=(Style(kind=StyleKind.RELATIVE, folder=''),), strict=None))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One reference, the parts of its target, and the files that its path names.

<a id="anagraphe.references.rules.Subject.reference"></a>

#### reference *: Reference*

<a id="anagraphe.references.rules.Subject.target"></a>

#### target *: Target*

<a id="anagraphe.references.rules.Subject.resolution"></a>

#### resolution *: Resolution | [None](https://docs.python.org/3/builtins/constants.html#None)*

None for a target carrying a URL scheme, which resolves outside the repository.

<a id="anagraphe.references.rules.Subject.convention"></a>

#### convention *: Convention* *= Convention(formats=None, styles=(Style(kind=StyleKind.RELATIVE, folder=''),), strict=None)*

The link formats and the path styles that the reference admits.

<a id="anagraphe.references.rules.Subject.cited"></a>

#### *property* cited *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the cited file, under an admitted style first.

<a id="anagraphe.references.rules.RuleContext"></a>

### *class* anagraphe.references.rules.RuleContext(schemes, fragments, read, root=PosixPath('.'), metadata=<function \_no_metadata>, unlinkable=(), excluded=<function \_no_exclusion>, build_products=BuildProducts(patterns=()))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The declarations and the file access that the rules share.

<a id="anagraphe.references.rules.RuleContext.schemes"></a>

#### schemes *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The URL schemes resolved outside the repository, in lowercase.

<a id="anagraphe.references.rules.RuleContext.fragments"></a>

#### fragments *: Fragments*

<a id="anagraphe.references.rules.RuleContext.read"></a>

#### read *: [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)], [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

Return the text of a file, each file read once.

<a id="anagraphe.references.rules.RuleContext.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)* *= PosixPath('.')*

The root of the repository, from which the paths of an issue are written.

<a id="anagraphe.references.rules.RuleContext.metadata"></a>

#### metadata()

Return the metadata of a repository-relative file, read from its declared source.

<a id="anagraphe.references.rules.RuleContext.unlinkable"></a>

#### unlinkable *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Unlinkable](#anagraphe.references.rules.Unlinkable), ...]* *= ()*

The files that the other files must not cite.

<a id="anagraphe.references.rules.RuleContext.excluded"></a>

#### excluded()

Whether the section excludes a repository-relative file by its path.

<a id="anagraphe.references.rules.RuleContext.build_products"></a>

#### build_products *: [BuildProducts](#anagraphe.references.rules.BuildProducts)* *= BuildProducts(patterns=())*

The folders that a build writes, below which a missing file waits for the build.

<a id="anagraphe.references.rules.Rule"></a>

### *class* anagraphe.references.rules.Rule(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

One rule of the references, reporting one kind of issue.

<a id="anagraphe.references.rules.Rule.kind"></a>

#### *property* kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the kind of issue reported by the rule.

<a id="anagraphe.references.rules.Rule.description"></a>

#### *property* description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the one-sentence description of the kind, listed in a findings log.

<a id="anagraphe.references.rules.Rule.check"></a>

#### check(subject, context)

Return the breach of a reference, None when the reference obeys.

<a id="anagraphe.references.rules.ForeignScheme"></a>

### *class* anagraphe.references.rules.ForeignScheme(kind='foreign-scheme', description='A target carries a URL scheme outside the declared schemes.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A target carries a URL scheme that no reader of the repository resolves.

An editor writes an absolute address, such as `vscode-webview://`, valid in one window only.

<a id="anagraphe.references.rules.ForeignScheme.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'foreign-scheme'*

<a id="anagraphe.references.rules.ForeignScheme.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A target carries a URL scheme outside the declared schemes.'*

<a id="anagraphe.references.rules.ForeignScheme.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.HeadingFragment"></a>

### *class* anagraphe.references.rules.HeadingFragment(kind='heading-fragment', description='A fragment names a heading, where only block anchors are admitted.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A fragment opens on no caret, as the slug of a heading does, where only blocks are admitted.

<a id="anagraphe.references.rules.HeadingFragment.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'heading-fragment'*

<a id="anagraphe.references.rules.HeadingFragment.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A fragment names a heading, where only block anchors are admitted.'*

<a id="anagraphe.references.rules.HeadingFragment.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.SOUGHT_ORDER"></a>

### anagraphe.references.rules.SOUGHT_ORDER *= (StyleKind.RELATIVE, StyleKind.DOCUMENT, StyleKind.ROOT, StyleKind.ABSOLUTE, StyleKind.BASE, StyleKind.SHORTEST)*

The order in which the detail of a broken path names the kinds of the styles tried.

<a id="anagraphe.references.rules.sought"></a>

### anagraphe.references.rules.sought(styles)

Return the detail of a path naming no file under the styles tried, each starting point
named once.

### Examples

```pycon
>>> from anagraphe_read._references.model import RELATIVE, ROOT
>>> sought((RELATIVE, ROOT))
'names no file, from the folder of the file nor from the repository root'
>>> sought((RELATIVE, ROOT, Style(StyleKind.BASE, "notes")))
'names no file, from the folder of the file, from the repository root, nor from the folder notes'
>>> sought((RELATIVE,))
'names no file from the folder of the file'
```

<a id="anagraphe.references.rules.Broken"></a>

### *class* anagraphe.references.rules.Broken(kind='broken', description='The path of a strict syntax names no file.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The path of a target names no file under any path style; the detail names each starting
point from which the path was sought.

A path sought below a declared build folder that is absent is not broken, since the build
writes its file.

<a id="anagraphe.references.rules.Broken.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'broken'*

<a id="anagraphe.references.rules.Broken.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'The path of a strict syntax names no file.'*

<a id="anagraphe.references.rules.Broken.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.UnevaluatedSearchPath"></a>

### *class* anagraphe.references.rules.UnevaluatedSearchPath(kind='unevaluated-search-path', description='A LaTeX graphic names no file, while its main document hides a folder of the search.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A LaTeX graphic names no file, while its main document hides a folder of the search.

<a id="anagraphe.references.rules.UnevaluatedSearchPath.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'unevaluated-search-path'*

<a id="anagraphe.references.rules.UnevaluatedSearchPath.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A LaTeX graphic names no file, while its main document hides a folder of the search.'*

<a id="anagraphe.references.rules.UnevaluatedSearchPath.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.AmbiguousLink"></a>

### *class* anagraphe.references.rules.AmbiguousLink(kind='ambiguous-link', description='The end of a path names several files.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The end of a path names several files, and no other style names one.

<a id="anagraphe.references.rules.AmbiguousLink.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'ambiguous-link'*

<a id="anagraphe.references.rules.AmbiguousLink.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'The end of a path names several files.'*

<a id="anagraphe.references.rules.AmbiguousLink.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.OutsideRepository"></a>

### *class* anagraphe.references.rules.OutsideRepository(kind='outside-repository', description='The path of a target names a file outside the repository.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The path of a target names a file outside the repository, which resolves on one machine only.

<a id="anagraphe.references.rules.OutsideRepository.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'outside-repository'*

<a id="anagraphe.references.rules.OutsideRepository.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'The path of a target names a file outside the repository.'*

<a id="anagraphe.references.rules.OutsideRepository.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.PathStyle"></a>

### *class* anagraphe.references.rules.PathStyle(kind='convention', description='A path names its file only under a path style left out by its convention.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The path of a target names a file only under a path style that its convention leaves out.

<a id="anagraphe.references.rules.PathStyle.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'convention'*

<a id="anagraphe.references.rules.PathStyle.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A path names its file only under a path style left out by its convention.'*

<a id="anagraphe.references.rules.PathStyle.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.LinkFormat"></a>

### *class* anagraphe.references.rules.LinkFormat(kind='link-format', description='A pointer is written in a syntax that its convention leaves out.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A pointer naming a file is written in a syntax that its convention leaves out.

<a id="anagraphe.references.rules.LinkFormat.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'link-format'*

<a id="anagraphe.references.rules.LinkFormat.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A pointer is written in a syntax that its convention leaves out.'*

<a id="anagraphe.references.rules.LinkFormat.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.BrokenAnchor"></a>

### *class* anagraphe.references.rules.BrokenAnchor(kind='broken-anchor', description='A fragment names no block anchor of the cited file.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A fragment `#^name` names no block anchor of the cited file.

<a id="anagraphe.references.rules.BrokenAnchor.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'broken-anchor'*

<a id="anagraphe.references.rules.BrokenAnchor.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A fragment names no block anchor of the cited file.'*

<a id="anagraphe.references.rules.BrokenAnchor.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.UnlinkableTarget"></a>

### *class* anagraphe.references.rules.UnlinkableTarget(kind='unlinkable-target', description='A pointer cites a file that the declared rules forbid to cite.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A pointer cites a file that the section declares unlinkable, from a file outside it.

<a id="anagraphe.references.rules.UnlinkableTarget.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'unlinkable-target'*

<a id="anagraphe.references.rules.UnlinkableTarget.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A pointer cites a file that the declared rules forbid to cite.'*

<a id="anagraphe.references.rules.UnlinkableTarget.check"></a>

#### check(subject, context)

<a id="anagraphe.references.rules.Passage"></a>

### *class* anagraphe.references.rules.Passage(start, text, breach)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A passage of the prose of a file that breaks a rule: its offset, its text and its breach.

<a id="anagraphe.references.rules.Passage.start"></a>

#### start *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The offset of the passage in the text of the file.

<a id="anagraphe.references.rules.Passage.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The passage as the file writes it.

<a id="anagraphe.references.rules.Passage.breach"></a>

#### breach *: [Breach](#anagraphe.references.rules.Breach)*

<a id="anagraphe.references.rules.ProseRule"></a>

### *class* anagraphe.references.rules.ProseRule(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

One rule of the prose of a Markdown file, reporting one kind of issue.

<a id="anagraphe.references.rules.ProseRule.kind"></a>

#### *property* kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the kind of issue reported by the rule.

<a id="anagraphe.references.rules.ProseRule.description"></a>

#### *property* description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the one-sentence description of the kind, listed in a findings log.

<a id="anagraphe.references.rules.ProseRule.check"></a>

#### check(text, prose)

Yield each passage of the prose that breaks the rule.

`prose` is the text with each region outside the prose replaced by spaces, as
`prose()` returns it, so that each offset of the prose
is the offset of the same character in `text`.

<a id="anagraphe.references.rules.ANCHOR_TOKEN"></a>

### anagraphe.references.rules.ANCHOR_TOKEN *= re.compile('(?<![^\\\\s(#])\\\\^[A-Za-z0-9][A-Za-z0-9_-]\*')*

a caret followed by a unit identifier, the name of a block anchor. The
caret follows the start of the text, a space, a line break, an opening parenthesis or the `#`
of a fragment, so that a superscript written outside mathematics, such as `x^2` or
`\mathbb{R}^d`, and a footnote `[^1]` are no tokens.

* **Type:**
  A block anchor token

<a id="anagraphe.references.rules.RawAnchor"></a>

### *class* anagraphe.references.rules.RawAnchor(kind='raw-anchor', description='A block anchor token is written in the prose, where a link is due.')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A block anchor token `^name` is written in the prose, where a link to its block is due.

A token declares its anchor when it closes its line after a space or a line break, as
`has_block_anchor()` reads a declaration, so such a token
raises nothing. A token inside a link, a code span, a code block, mathematics or the
frontmatter lies outside the prose, so it raises nothing either.

### Examples

```pycon
>>> from anagraphe_read._core.regions import prose
>>> text = "Use ^lemma-two here, [as linked](#^lemma-two). A claim. ^claim\n"
>>> [passage.text for passage in RawAnchor().check(text, prose(text))]
['^lemma-two']
```

<a id="anagraphe.references.rules.RawAnchor.kind"></a>

#### kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'raw-anchor'*

<a id="anagraphe.references.rules.RawAnchor.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'A block anchor token is written in the prose, where a link is due.'*

<a id="anagraphe.references.rules.RawAnchor.check"></a>

#### check(text, prose)

<a id="anagraphe.references.rules.RULES"></a>

### anagraphe.references.rules.RULES *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Rule](#anagraphe.references.rules.Rule), ...]* *= (ForeignScheme(kind='foreign-scheme', description='A target carries a URL scheme outside the declared schemes.'), LinkFormat(kind='link-format', description='A pointer is written in a syntax that its convention leaves out.'), HeadingFragment(kind='heading-fragment', description='A fragment names a heading, where only block anchors are admitted.'), Broken(kind='broken', description='The path of a strict syntax names no file.'), UnevaluatedSearchPath(kind='unevaluated-search-path', description='A LaTeX graphic names no file, while its main document hides a folder of the search.'), AmbiguousLink(kind='ambiguous-link', description='The end of a path names several files.'), OutsideRepository(kind='outside-repository', description='The path of a target names a file outside the repository.'), PathStyle(kind='convention', description='A path names its file only under a path style left out by its convention.'), BrokenAnchor(kind='broken-anchor', description='A fragment names no block anchor of the cited file.'), UnlinkableTarget(kind='unlinkable-target', description='A pointer cites a file that the declared rules forbid to cite.'))*

The rules of the references, in their order of report for one reference.

<a id="anagraphe.references.rules.PROSE_RULES"></a>

### anagraphe.references.rules.PROSE_RULES *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[ProseRule](#anagraphe.references.rules.ProseRule), ...]* *= (RawAnchor(kind='raw-anchor', description='A block anchor token is written in the prose, where a link is due.'),)*

The rules of the prose of a Markdown file, in their order of report for one file.

<a id="module-anagraphe.references.rewrite"></a>

Rewriting of the pointers to moved files, found by their syntax and by their resolution (ADR 0003).

A Markdown link is a pointer by its syntax. A bare path is a pointer to a moved file when it
resolves to that file, from the folder of its holder or from the root, in the tree before the
move. A value of a field that the schema of its record marks by `x-path` names its file under
the styles of its mark first, as the check resolves it, so that it keeps the style of its mark. A
rewritten path keeps its base, its fragment, a leading `./` and, in a link, its percent-encoding.
A pointer held by a moved file, and written relative to that file, is recomputed from the new
folder of the file.

<a id="anagraphe.references.rewrite.SAFE"></a>

### anagraphe.references.rewrite.SAFE *= '/~@+-._'*

The characters of a path written unencoded in a link.

<a id="anagraphe.references.rewrite.Relocation"></a>

### *class* anagraphe.references.rewrite.Relocation(files, folders=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The new path of each moved file and of each moved folder, relative to the root.

### Examples

```pycon
>>> relocation = Relocation({"m/a.md": "n/b.md"}, {"old": "new/old"})
>>> relocation.new_path("m/a.md"), relocation.new_path("old/x/y.md"), relocation.new_path("z.md")
('n/b.md', 'new/old/x/y.md', 'z.md')
```

<a id="anagraphe.references.rewrite.Relocation.files"></a>

#### files *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="anagraphe.references.rewrite.Relocation.folders"></a>

#### folders *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="anagraphe.references.rewrite.Relocation.new_path"></a>

#### new_path(rel)

Return the path of a file or a folder after the move.

<a id="anagraphe.references.rewrite.Relocation.moved"></a>

#### moved(rel)

Whether a file or a folder changes its path.

<a id="anagraphe.references.rewrite.PointerEdit"></a>

### *class* anagraphe.references.rewrite.PointerEdit(holder, line, old, new, edit)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The rewrite of one pointer: its holder before the move, its line, and its two spellings.

<a id="anagraphe.references.rewrite.PointerEdit.holder"></a>

#### holder *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.references.rewrite.PointerEdit.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="anagraphe.references.rewrite.PointerEdit.old"></a>

#### old *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.references.rewrite.PointerEdit.new"></a>

#### new *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.references.rewrite.PointerEdit.edit"></a>

#### edit *: [Edit](#anagraphe.core.structured.Edit)*

<a id="anagraphe.references.rewrite.PointerRewriter"></a>

### *class* anagraphe.references.rewrite.PointerRewriter(relocation, exists, syntaxes=Syntaxes(items=(MarkdownLinks(name='markdown', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=True, encoded=True, enabled=True), WikiLinks(name='wikilink', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=('.md',), reports_unresolved=True, encoded=False, enabled=True), CodePaths(name='code', condition=Condition(patterns=(), types=frozenset({'md'}), filters=()), omit=(), reports_unresolved=False, encoded=False, enabled=True), PatternSyntax(name='latex', condition=Condition(patterns=(), types=frozenset({'cls', 'sty', 'tex'}), filters=()), pattern=re.compile('\\\\\\\\(?:input|include|subfile|includegraphics|includepdf|lstinputlisting|addbibresource)(?:\\\\[[^\\\\]]\*\\\\])?\\\\{(?P<target>[^{}\\\\\\\\#\\\\n]+)\\\\}'), omit=('.tex', '.pdf', '.png', '.jpg', '.jpeg', '.eps', '.svg', '.bib'), reports_unresolved=True, encoded=False, comment='%', enabled=True), RecordPaths(name='record-path', condition=Condition(patterns=(), types=frozenset({'json', 'md', 'toml', 'yaml', 'yml'}), filters=()), omit=(), reports_unresolved=True, encoded=False, enabled=True, schemas=None)), metadata=None), before=None, after=None, bases=(), documents=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Find the pointers to moved files in the text of one holder, and spell them anew.

`exists` answers whether a repository-relative path names a file or a folder before the move.
`syntaxes` finds the pointers of each holder; the links, Markdown or wikilink, are read in every
text file, since a YAML value may hold a Markdown paragraph. `before` and `after` index the
files before and after the move, for the style `shortest` of a wikilink, and `bases` lists
the folders of the declared styles `base`.

<a id="anagraphe.references.rewrite.PointerRewriter.edits"></a>

#### edits(holder, text, reserved=())

Return the rewrites of the pointers of one holder, outside the reserved spans.

<a id="module-anagraphe.bindings.service"></a>

<a id="checks-of-the-bindings-and-the-targets"></a>

## Checks of the Bindings and the Targets

The check of the bindings of a repository: every required text is bound, and every declaration,
source and schema mark is valid.

The check reads each selected file that may declare a role, or that a condition `required`
selects: a text read through its frontmatter, and a record when the repository declares records.
A required file bound to no value for a role is reported, and so is each invalid declaration, each
file whose frontmatter or record cannot be parsed, and each defect of the schemas reached by the
marks `x-binds`. The check writes no file.

<a id="anagraphe.bindings.service.BindingChecker"></a>

### *class* anagraphe.bindings.service.BindingChecker(root, config)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Check the bindings of one repository against its declaration.

<a id="anagraphe.bindings.service.BindingChecker.covers"></a>

#### covers(rel)

Whether a file may declare a role, or must be bound for one.

<a id="anagraphe.bindings.service.BindingChecker.check"></a>

#### check(paths=(), strict=True)

Check the files below the given targets, the whole repository without a target.

<a id="anagraphe.bindings.service.BindingChecker.check_file"></a>

#### check_file(rel)

Return the issues of one file: an unbound text, for each role requiring it.

<a id="module-anagraphe.targets.service"></a>

The check of the logical targets of a repository, within that repository.

The check derives the identity of the repository, as `anagraphe_read._targets.identity` states,
then reads the identifier of every record of the repository, so that a target resolves whichever files the command selects. A file of a nested
repository, such as a submodule, belongs to that repository, so the check reads none of them. For
each selected record, the check reports its identifier, then each value of its target fields:

1. a value that is not a logical target is reported as `invalid-target`;
2. a target into another repository is resolved and read by the record resolver of
   `anagraphe_read._resolution`, at the state that the resolution context of the root selects, and
   each finding of the resolver is reported. Until a provider reads the states of other
   repositories, each such target receives the warning `unreadable-target-state`. A target naming
   a former identifier of the root is reported as `renamed-repository`, then checked as a target
   of the same repository;
3. a target of the same repository names a record of the repository, then a unit of that record,
   and its record satisfies each `x-target-contract` of the field.

A key of a mapping of a record that is not a string, such as a plain `true` or `1` under the
core schema of YAML 1.2, is reported as `invalid-key`, since no field path names it and every
walk of the fields would skip its value.

A record that the condition `targets.records.required` selects must name a contract under the
binding key; otherwise it is reported as `unbound-record`. No schema is then known for it, so
every rule that a schema declares would skip it in silence.

Before its targets, each value of a field declaring `x-units` must name a unit of the same record
that each declaration of the field admits, an item of an admitted array or an admitted single
object; otherwise it is reported as `unknown-unit-reference`. Each value of a field declaring
`x-own-field` must be the field path of a field of the same record; otherwise it is reported as
`unknown-field-reference`. A unit identifier that two units of the record hold is reported as
`duplicate-unit`, at the field of each declared unit.

When the section `records` is declared, the check also reads the retired identifiers of the
record registry. A target naming an identifier retired with a successor is reported as
`renamed-target`, a warning, and the check follows the successors to the record holding the last
one, against which it checks the unit and the contract. A target naming an identifier retired
without a successor, or whose successors reach no record, is reported as `retired-target`. A
registry that is absent or invalid supplies no retired identifier; the check of the registry
reports it.

A target naming a duplicated identifier receives no finding of its own, since
`duplicate-identifier` reports its cause. Whatever the selected files, the check also compares
the versions declared by the read sides of the key `read_sides` with those of Anagraphe, as
`anagraphe_read._targets.read_sides` states. The check writes no file.

<a id="anagraphe.targets.service.TargetChecker"></a>

### *class* anagraphe.targets.service.TargetChecker(reading)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Check the logical targets of one repository against its records.

* **Parameters:**
  **reading** (*Composition*) – The composition of the read side of the repository: its sections `targets`, `records`,
  `resolution` and `repository`, its identity, the walk of its records and its record
  resolver, which reads the states of other repositories through its provider.
* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration declares no section `targets`, or the former identifiers list the
      derived identifier.

<a id="anagraphe.targets.service.TargetChecker.reading"></a>

#### reading *: Composition*

<a id="anagraphe.targets.service.TargetChecker.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="anagraphe.targets.service.TargetChecker.config"></a>

#### config *: TargetConfig*

The section `targets`.

<a id="anagraphe.targets.service.TargetChecker.identity"></a>

#### identity *: [Identity](read-interface.md#anagraphe_read.Identity)*

<a id="anagraphe.targets.service.TargetChecker.walk"></a>

#### walk *: RecordWalk*

<a id="anagraphe.targets.service.TargetChecker.retired"></a>

#### retired *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Retirement]*

The retired identifiers of the registry, empty without a valid registry.

<a id="anagraphe.targets.service.TargetChecker.declarations"></a>

#### *property* declarations *: Declarations | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the declarations of the contracts of the schema registry, None without one.

<a id="anagraphe.targets.service.TargetChecker.repository"></a>

#### *property* repository *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Return the identifier of the checked repository, None when it has no identity.

<a id="anagraphe.targets.service.TargetChecker.resolver"></a>

#### *property* resolver *: RecordResolver*

Return the record resolver of the root, its context built on the first target into
another repository.

* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If two entries of the context select states of one repository.

<a id="anagraphe.targets.service.TargetChecker.covers"></a>

#### covers(rel)

Whether a file is a record of the checked repository; a retired manifest is none.

<a id="anagraphe.targets.service.TargetChecker.check"></a>

#### check(paths=(), strict=True)

Check the records below the given targets, the whole repository without a target.

<a id="anagraphe.targets.service.TargetChecker.check_record"></a>

#### check_record(record)

Return the issues of one record: its contract, its keys that are not strings, its
identifier, its units, its references to its own units and fields, then its targets.

<a id="module-anagraphe.targets.migration"></a>

The migration of the contracts named by the records of a repository, read from a migration plan.

When a domain tool migrates its records to a new version of their contract, the domain tool
migrates their fields, and Anagraphe rewrites the value of their binding key, `_schema` by
default. A plan in the contract `anagraphe:migration-plan@1` lists the mappings
`{from, to}`. Beyond its schema, a plan is valid when:

- every `from` and every `to` follows the grammar of a contract identifier, which Kleisis owns
  and `kleisis.contracts.is_contract_identifier()` reads;
- no `from` equals its `to`, no `from` is listed twice, and no `to` is also a `from`,
  since the order of two chained mappings would be ambiguous;
- every `to` is a contract of the schema registry of the records.

The records are those of the walk of the check of the targets. Each record whose binding key holds
a `from` is rewritten to the `to` of that mapping, read from its value before the migration, so
the mappings apply simultaneously and never chain. The rewriting replaces the characters of the
value alone, in a frontmatter, a YAML or JSON document, or a TOML document, so every other byte of
the file is kept. A rewritten record is parsed again, and must read as the record before with its
new contract. A record whose value cannot be rewritten so is `unmigratable-record`, and a record
that cannot be read is `unreadable-record`: either blocks the migration, which then writes no
file. Otherwise the migration replaces every changed file at once, and restores them all when one
replacement fails.

<a id="anagraphe.targets.migration.PLAN_CONTRACT"></a>

### anagraphe.targets.migration.PLAN_CONTRACT *= 'anagraphe:migration-plan@1'*

The contract of a migration plan.

<a id="anagraphe.targets.migration.PLAN_ID"></a>

### anagraphe.targets.migration.PLAN_ID *= 'https://github.com/esther-poniatowski/anagraphe/schemas/migration-plan.v1.schema.yml'*

The absolute `$id` of the schema of a migration plan.

<a id="anagraphe.targets.migration.PLAN_FILE"></a>

### anagraphe.targets.migration.PLAN_FILE *= 'migration-plan.v1.schema.yml'*

The package file of the schema of a migration plan.

<a id="anagraphe.targets.migration.PENDING_MIGRATION"></a>

### anagraphe.targets.migration.PENDING_MIGRATION *= 'pending-migration'*

A record whose binding key names a contract that the plan replaces, reported under `--check`.

<a id="anagraphe.targets.migration.UNMIGRATABLE_RECORD"></a>

### anagraphe.targets.migration.UNMIGRATABLE_RECORD *= 'unmigratable-record'*

A record whose binding key cannot be rewritten in place.

<a id="anagraphe.targets.migration.KINDS"></a>

### anagraphe.targets.migration.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='pending-migration', description='A record names a contract that the migration plan replaces.', blocking=True, note=False), IssueKind(kind='unmigratable-record', description='The binding key of a record cannot be rewritten in place.', blocking=True, note=False), IssueKind(kind='unreadable-record', description='A record cannot be read, so whether it names a migrated contract is unknown.', blocking=True, note=False))*

Every kind of issue that the migration can report.

<a id="anagraphe.targets.migration.UNANALYZED"></a>

### anagraphe.targets.migration.UNANALYZED *= frozenset({'unreadable-record'})*

The kinds reporting a record left unanalyzed, whose result the findings log places under `target/`.

<a id="anagraphe.targets.migration.PlanError"></a>

### *exception* anagraphe.targets.migration.PlanError

Bases: [`ConfigurationError`](read-interface.md#anagraphe_read.ConfigurationError)

Report a migration plan that cannot be read, or that is invalid.

<a id="anagraphe.targets.migration.MigrationPlan"></a>

### *class* anagraphe.targets.migration.MigrationPlan(rel, mappings)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The mappings of a valid plan, from each former contract to its successor.

<a id="anagraphe.targets.migration.MigrationPlan.rel"></a>

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

The plan as the command line names it.

<a id="anagraphe.targets.migration.MigrationPlan.mappings"></a>

#### mappings *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="anagraphe.targets.migration.check_plan"></a>

### anagraphe.targets.migration.check_plan(data, rel)

Check the content of a plan, and return its mappings.

* **Raises:**
  [**PlanError**](#anagraphe.targets.migration.PlanError) – If the plan violates its schema, holds a contract outside the grammar of Kleisis, maps a
      contract to itself, lists a `from` twice, or lists a `to` that is also a `from`.

### Examples

```pycon
>>> plan = check_plan({"_schema": PLAN_CONTRACT, "contracts": [
...     {"from": "tool:a@1", "to": "tool:a@2"}]}, "plan.yml")
>>> dict(plan.mappings)
{'tool:a@1': 'tool:a@2'}
>>> check_plan({"_schema": PLAN_CONTRACT, "contracts": [
...     {"from": "tool:a@1", "to": "tool:a@2"}, {"from": "tool:a@2", "to": "tool:a@3"}]}, "p")
Traceback (most recent call last):
...
anagraphe.targets.migration.PlanError: the plan p is invalid: /contracts/1/from: tool:a@2 is the to of another mapping, so the order of the two mappings is ambiguous
```

<a id="anagraphe.targets.migration.read_plan"></a>

### anagraphe.targets.migration.read_plan(path, rel)

Read and check the plan at `path`, which the messages name `rel`.

* **Raises:**
  [**PlanError**](#anagraphe.targets.migration.PlanError) – If the plan cannot be read or parsed, or is invalid.

<a id="anagraphe.targets.migration.Change"></a>

### *class* anagraphe.targets.migration.Change(rel, line, old, new)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The rewriting of the binding key of one record.

<a id="anagraphe.targets.migration.Change.rel"></a>

#### rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.targets.migration.Change.line"></a>

#### line *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The line of the value in the file, counted from 1.

<a id="anagraphe.targets.migration.Change.old"></a>

#### old *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.targets.migration.Change.new"></a>

#### new *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.targets.migration.Migration"></a>

### *class* anagraphe.targets.migration.Migration(plan, binding, processed, changes=(), texts=<factory>, issues=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of planning a migration: its changes, the texts to write, and its issues.

<a id="anagraphe.targets.migration.Migration.plan"></a>

#### plan *: [MigrationPlan](#anagraphe.targets.migration.MigrationPlan)*

<a id="anagraphe.targets.migration.Migration.binding"></a>

#### binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="anagraphe.targets.migration.Migration.processed"></a>

#### processed *: [int](https://docs.python.org/3/builtins/functions.html#int)*

The number of records of the walk.

<a id="anagraphe.targets.migration.Migration.changes"></a>

#### changes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#anagraphe.targets.migration.Change), ...]* *= ()*

<a id="anagraphe.targets.migration.Migration.texts"></a>

#### texts *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

The new text of each changed file.

<a id="anagraphe.targets.migration.Migration.issues"></a>

#### issues *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Issue, ...]* *= ()*

unreadable, or unmigratable.

* **Type:**
  The records that block the migration

<a id="anagraphe.targets.migration.Migration.blocked"></a>

#### *property* blocked *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether an issue blocks the migration, which then writes no file.

<a id="anagraphe.targets.migration.Migration.pending"></a>

#### pending()

Return the issue of each change, as the check of the migration reports it.

<a id="anagraphe.targets.migration.Unmigratable"></a>

### *exception* anagraphe.targets.migration.Unmigratable

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report why the binding key of a record cannot be rewritten in place.

<a id="anagraphe.targets.migration.MigrationService"></a>

### *class* anagraphe.targets.migration.MigrationService(root, targets, reserved=frozenset({}))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Rewrite the binding key of the records of one repository under a migration plan.

* **Parameters:**
  * **root** (*Path*) – The root of the repository.
  * **targets** (*TargetConfig*) – The section `targets`, which supplies the walk, the binding key and the schema registry.
  * **reserved** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Repository-relative paths that are never records, such as the record registry and the
    plan itself.
* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the section `targets` declares no schema registry under `records`.

<a id="anagraphe.targets.migration.MigrationService.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="anagraphe.targets.migration.MigrationService.targets"></a>

#### targets *: TargetConfig*

<a id="anagraphe.targets.migration.MigrationService.reserved"></a>

#### reserved *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({})*

<a id="anagraphe.targets.migration.MigrationService.walk"></a>

#### walk *: RecordWalk*

<a id="anagraphe.targets.migration.MigrationService.binding"></a>

#### *property* binding *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the key of a record naming its contract.

<a id="anagraphe.targets.migration.MigrationService.contracts"></a>

#### contracts()

Return the contracts of the schema registry of the records.

<a id="anagraphe.targets.migration.MigrationService.require_targets"></a>

#### require_targets(plan, contracts)

Require every `to` of a plan to be a contract of the schema registry.

* **Raises:**
  [**PlanError**](#anagraphe.targets.migration.PlanError) – If a `to` names no contract of the registry.

<a id="anagraphe.targets.migration.MigrationService.plan"></a>

#### plan(plan)

Return the changes of a migration, without writing any file.

* **Raises:**
  [**PlanError**](#anagraphe.targets.migration.PlanError) – If a `to` of the plan names no contract of the schema registry.

<a id="anagraphe.targets.migration.MigrationService.apply"></a>

#### apply(migration)

Write the changed files at once, unless an issue blocks the migration; return whether
the files were written.

<a id="module-anagraphe.targets.registry.service"></a>

<a id="record-registry"></a>

## Record Registry

The commands of the record registry: its generation, its check, and the retirement of an
identifier.

The generation maps each identifier of the walk of the targets to the path and the format of its
record, and carries over the retired identifiers of the current file. The check compares the
registry with the records of the walk and writes nothing; every registry that a write leaves passes
the check of the same walk. The retirement moves an identifier that no record
holds any longer from `records` into `retired`, with the day given by the clock and its
successor after a rename.

The findings of the check are disjoint. An entry naming no record is `vanished-identifier` when
it is not retired, and `stale-registry` when it is; a record holding a retired identifier is
`reused-identifier` only. An identifier held by two records is left to `duplicate-identifier`
of the check of the targets, so it is not compared.

<a id="anagraphe.targets.registry.service.WRITE"></a>

### anagraphe.targets.registry.service.WRITE *= 'anagraphe records write'*

The command that regenerates the registry, named by the findings that it repairs.

<a id="anagraphe.targets.registry.service.RETIRE"></a>

### anagraphe.targets.registry.service.RETIRE *= 'anagraphe records retire'*

The command that retires an identifier, named by the findings that it repairs.

<a id="anagraphe.targets.registry.service.RetireRefused"></a>

### *exception* anagraphe.targets.registry.service.RetireRefused

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Report an identifier that `anagraphe records retire` refuses to retire, and why.

<a id="anagraphe.targets.registry.service.WriteResult"></a>

### *class* anagraphe.targets.registry.service.WriteResult(issues, registry=None, changed=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of a write: the issues blocking it, or the registry written.

<a id="anagraphe.targets.registry.service.WriteResult.issues"></a>

#### issues *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[Issue, ...]*

The issues of the walk or of the current file that block the write; empty when it ran.

<a id="anagraphe.targets.registry.service.WriteResult.registry"></a>

#### registry *: RecordRegistry | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

The registry generated, None when the write is blocked.

<a id="anagraphe.targets.registry.service.WriteResult.changed"></a>

#### changed *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

Whether the write changed the file.

<a id="anagraphe.targets.registry.service.RegistryService"></a>

### *class* anagraphe.targets.registry.service.RegistryService(reading, clock=<built-in method today of type object>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Generate, check and extend the record registry of one repository.

* **Parameters:**
  * **reading** (*Composition*) – The composition of the read side of the repository: its section `records`, which names
    the file of the registry, the walk of the records of its section `targets`, and the
    identity that the registry names.
  * **clock** (*Callable* *[* *[* *]* *,* [*datetime.date*](https://docs.python.org/3/library/datetime.html#datetime.date) *]*) – The source of the day of a retirement, today by default.
* **Raises:**
  [**ConfigurationError**](read-interface.md#anagraphe_read.ConfigurationError) – If the configuration declares no section `records` or `targets`, or the former
      identifiers list the derived identifier.

<a id="anagraphe.targets.registry.service.RegistryService.reading"></a>

#### reading *: Composition*

<a id="anagraphe.targets.registry.service.RegistryService.clock"></a>

#### *classmethod* clock()

Current date or datetime:  same as self._\_class_\_.fromtimestamp(time.time()).

<a id="anagraphe.targets.registry.service.RegistryService.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="anagraphe.targets.registry.service.RegistryService.records"></a>

#### records *: RecordsConfig*

The section `records`, which names the file of the registry.

<a id="anagraphe.targets.registry.service.RegistryService.walk"></a>

#### walk *: RecordWalk*

<a id="anagraphe.targets.registry.service.RegistryService.identity"></a>

#### identity *: [Identity](read-interface.md#anagraphe_read.Identity)*

<a id="anagraphe.targets.registry.service.RegistryService.rel"></a>

#### *property* rel *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Return the path of the registry relative to the root, as the findings name it.

<a id="anagraphe.targets.registry.service.RegistryService.read"></a>

#### read()

Read the current file of the registry.

<a id="anagraphe.targets.registry.service.RegistryService.generation"></a>

#### generation()

Return the entry of each identifier held by exactly one record of the walk.

<a id="anagraphe.targets.registry.service.RegistryService.write"></a>

#### write()

Generate the registry and write it, unless an issue of the walk or of the current file
blocks the write; a blocked write changes no file.

The issues blocking a write are the unreadable records, the missing, invalid, duplicate and
retired identifiers of the walk, the identifiers of the current file naming no record and
not retired, the successors naming neither a record nor a retired identifier, an invalid
current file, a repository without identity, and the defects of the schemas, which
hide the identifiers of their records from the walk.

<a id="anagraphe.targets.registry.service.RegistryService.check"></a>

#### check()

Compare the registry with the generation, and write nothing.

An absent registry is one `stale-registry` of the whole file. A registry that cannot be
parsed, or that violates its contract, stops the comparisons.

<a id="anagraphe.targets.registry.service.RegistryService.retire"></a>

#### retire(identifier, successor=None)

Move an identifier that no record holds any longer from `records` into `retired`,
with the day of the clock and its successor, and write the registry.

* **Raises:**
  [**RetireRefused**](#anagraphe.targets.registry.service.RetireRefused) – If the registry is absent or invalid; if a schema of the walk cannot be read; if a
      record still holds the identifier; if the
      identifier is already retired, or absent from `records`; if the successor is neither
      a record nor a retired identifier; or if the chain of successors returns to the
      identifier.

<a id="module-anagraphe.targets.registry.rendering"></a>

The written form of a record registry in the contract `anagraphe:record-registry@1`.

Both mappings of a registry are keyed by identifier and written sorted, one flow mapping per line,
under a header stating that a command writes the file. The model of the contract and its reading
belong to the read distribution, so that a resolver reads a registry without the command line.

<a id="anagraphe.targets.registry.rendering.HEADER"></a>

### anagraphe.targets.registry.rendering.HEADER *= '# Generated by anagraphe records write; do not edit by hand.\\n'*

The first line of every registry written by Anagraphe.

<a id="anagraphe.targets.registry.rendering.render"></a>

### anagraphe.targets.registry.rendering.render(registry)

Return the written form of a registry, its mappings sorted by identifier.

The identifiers are sorted by their characters, so that the order does not depend on the
locale of a writer. A string that YAML 1.1 or the core schema of YAML 1.2 would read as another
type, such as the identifier `2024` or `no`, is quoted, as the YAML scalars specification
requires.

### Examples

```pycon
>>> from anagraphe_read._targets.registry.contract import Entry, Format, Retirement
>>> registry = RecordRegistry(
...     "lab",
...     {"sample-note": Entry("notes/sample-note.md", Format.MARKDOWN)},
...     {"removed-id": Retirement("2026-11-21")},
... )
>>> print(render(registry), end="")
# Generated by anagraphe records write; do not edit by hand.
_schema: anagraphe:record-registry@1
repository: lab
records:
  sample-note: {path: notes/sample-note.md, format: markdown}
retired:
  removed-id: {date: 2026-11-21}
```

<a id="module-anagraphe.targets.registry.kinds"></a>

The kinds of issue that the check of the record registry can report, with their descriptions.

The kinds are those of ADR 0007. Each names the registry as its resource and the JSON Pointer of
its entry as its locus. The defects of the identifiers in the walk, `missing-identifier`,
`invalid-identifier` and `duplicate-identifier`, stay findings of the check of the targets.

<a id="anagraphe.targets.registry.kinds.STALE_REGISTRY"></a>

### anagraphe.targets.registry.kinds.STALE_REGISTRY *= 'stale-registry'*

A registry that is absent, or whose entries, repository or form differ from the generation.

<a id="anagraphe.targets.registry.kinds.VANISHED_IDENTIFIER"></a>

### anagraphe.targets.registry.kinds.VANISHED_IDENTIFIER *= 'vanished-identifier'*

An identifier of `records` that names no record of the walk, and is not retired.

<a id="anagraphe.targets.registry.kinds.REUSED_IDENTIFIER"></a>

### anagraphe.targets.registry.kinds.REUSED_IDENTIFIER *= 'reused-identifier'*

A retired identifier that a record of the walk holds.

<a id="anagraphe.targets.registry.kinds.UNKNOWN_SUCCESSOR"></a>

### anagraphe.targets.registry.kinds.UNKNOWN_SUCCESSOR *= 'unknown-successor'*

A `replaced_by` naming neither a record of the walk nor a retired identifier.

<a id="anagraphe.targets.registry.kinds.KINDS"></a>

### anagraphe.targets.registry.kinds.KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[IssueKind, ...]* *= (IssueKind(kind='invalid-record-registry', description='The record registry cannot be parsed, or violates anagraphe:record-registry@1.', blocking=True, note=False), IssueKind(kind='stale-registry', description='The registry is absent, or differs from the generation in its entries, its repository or its written form.', blocking=True, note=False), IssueKind(kind='vanished-identifier', description='An identifier of records names no record of the walk, and is not retired.', blocking=True, note=False), IssueKind(kind='reused-identifier', description='A record holds a retired identifier.', blocking=True, note=False), IssueKind(kind='unknown-successor', description='replaced_by names neither a record nor a retired identifier.', blocking=True, note=False))*

Every kind of issue that the check can report.

<a id="anagraphe.targets.registry.kinds.UNANALYZED"></a>

### anagraphe.targets.registry.kinds.UNANALYZED *= frozenset({'invalid-record-registry'})*

The kinds stopping the comparisons of the registry, which makes a run incomplete.
