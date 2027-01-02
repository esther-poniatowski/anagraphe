# anagraphe-read

The distribution `anagraphe-read` reads the addressing of Anagraphe in Python. The distribution covers these objects of a repository:

- its identity;
- its files: their metadata, their pointers, and whether the shared exclusions leave them out;
- its indexes: the type of each index, and the key that holds each field of the index protocol;
- its records, each with the contract that it names and the position of each of its nodes;
- the logical targets of its records;
- the records named by those targets in other repositories;
- the bindings of its texts.

When a tool only reads the records of Anagraphe, the tool depends on this distribution alone, without the command line. The distribution reads files and writes none. The command line of Anagraphe, the distribution `anagraphe`, depends on it.

## Installation

A consumer pins the distribution by a commit of the repository of Anagraphe and the subdirectory that holds it. The `dependencies` of the `pyproject.toml` of the consumer, or the `pip` section of its `environment.yml`, hold this requirement, with the commits of the three tools that the distribution requires by version ranges, since pip finds them on no index:

```text
hodegos @ git+https://github.com/esther-poniatowski/hodegos.git@<commit>
kleisis @ git+https://github.com/esther-poniatowski/kleisis.git@<commit>
merismos @ git+https://github.com/esther-poniatowski/merismos.git@<commit>
anagraphe-read @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>#subdirectory=packages/read-python
```

Each commit is a full commit identifier. Each release of Anagraphe also attaches the wheel of the distribution, `anagraphe_read-<version>-py3-none-any.whl`, to its GitHub release.

When a consumer and Anagraphe change together, the consumer installs a local clone of Anagraphe in editable mode instead:

```sh
pip install -e ../anagraphe/packages/read-python
```

## Interface

The module `anagraphe_read` is the interface, and its `__all__` lists every public name. The subpackages and modules below it open on an underscore: they are private, and they can change without a change of the version.

The entry point `open_repository(root, *, config=None, provider=None)` returns a `RepositoryReader` for the repository at `root`. The function locates `anagraphe.yml` through Hodegos, at the root, in its subfolder `.config/`, or in its subfolder `config/`, as the [specification of Hodegos](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states, unless `config` names another file. Two places holding the file is an error. A root holding no file at these places opens with an empty configuration, so that its submodules still resolve. The provider reads the selected states of other repositories, and defaults to the Git provider returned by `git_provider()`. That provider reads a state from a local clone of its repository when the machine holds one, else from the cache of the machine. The configuration of a state lies at the same places of that state, unless the key `config` of its entry under `resolution.repositories` names another file of the state. When no accepted place of a state holds the file, the default place named by the key `resolution.config` is read.

The script below opens a repository, resolves a target into another repository and reads the record that the target names:

```python
from pathlib import Path

from anagraphe_read import Outcome, Role, Target, open_repository

reader = open_repository(Path("."))
print(reader.identity.id)
resolution = reader.resolve(Target.parse({"repository": "other-lab", "id": "ada"}))
if resolution.outcome is Outcome.RECORD:
    read = reader.read(resolution, (("test:person",),))
    print(read.verified, read.provenance)
binding = reader.bindings("notes/a.md", Role("onomasia.glossary"))
```

The reader exposes the members below:

| Member | Returns |
| --- | --- |
| `root` | the root of the repository, resolved |
| `identity` | the `Identity` of the repository: its identifier, its former identifiers and its problems |
| `configuration` | the `Configuration`, whose fields hold, among others, the sections `targets`, `records`, `bindings`, `resolution` and `repository` of `anagraphe.yml`, and the part of the section `indexes` that the read side parses |
| `roles` | the names of the roles declared by the section `bindings` |
| `binding` | the key of a record naming its contract, `_schema` by default |
| `schema_registry` | the path of the schema registry declared by the section `targets`, or `None` |
| `metadata_schema` | the path of the JSON Schema of the metadata of the files, named by `indexes.metadata_schema`, or `None` |
| `records()` | the `RecordFile` of each record of the walk: its path, the contract that it names, its data, its declared identifier and its problem; its method `position(path)` returns the line and the column where a node of the data opens |
| `resolve(target)` | the `Resolution` of a `Target`: its outcome, its findings and its provenance |
| `read(resolution, contracts=())` | the `RecordRead` of a resolved target: the bytes of the record, their provenance and the findings of their verification; its property `verified` states that none failed |
| `references(path)` | the `Pointer` of each target written in a file: its place, its raw text, its syntax, its region (`metadata` or `content`), the repository-relative file that it names, or `None` when it names no file of the repository, an external URL or a path outside it, and the path that it names under the conventions of the repository (`named`), which a broken link keeps; a candidate naming no file counts only when its syntax reports unresolved targets |
| `mentions(path)` | the `Mention` of each path written in a file, in a syntax or bare, as `anagraphe move` reads it, whether or not a file lies there: its place, its raw text, its syntax (`bare` for a bare path), its region, the existing file or folder that it names or `None`, and its `readings`, the paths of the repository that it may name |
| `metadata(path)` | the metadata of a file, read from the source that the configuration declares for it, the built-in sources without one; empty when the file holds none or cannot be read |
| `index_type(path)` | the name of the type of the index at a path, placed as the [configuration guide](../../docs/guide/configuration.md#place-the-index-types) states |
| `field_key(name)` | the key bound to a field of the index protocol by `indexes.field_keys`, else its default key; `None` for a removed field; raises `ValueError` for a name that is no field |
| `exempt(path)` | whether the shared exclusions leave a file out: the hidden paths, the top-level `exclude`, and the paths that Git ignores when the configuration says so |
| `bindings(path, role)` | the `Binding` of a text for a `Role`, resolved along the directory chain |

The other public names fall into six groups:

- the value types of the results: `Finding`, `Outcome`, `Provenance`, `InvalidTarget`, `Merge`;
- the port of a repository-state provider, `StateProvider`, with the types of the values that it returns (`State`, `Reading`, `Blob`, `Mode`, `Missing`, `Escaping`, `Unavailable`, `Availability`) and the in-memory provider `MemoryProvider` for tests;
- the kinds of the findings carried by a resolution, a read or an identity, such as `RENAMED_REPOSITORY`, `RENAMED_TARGET` and `UNVERIFIED_TARGET`;
- the field paths, as the [specification of field paths](../../docs/specification/field-paths.md) states: `parse_field_path` and `print_field_path` read and write the text naming one node, `to_pointer`, `from_pointer` and `pointer_tokens` convert it to and from a JSON Pointer, `parse_field_path_pattern`, `match_nodes` and `expand` read a pattern with the wildcards `ANY_ITEM` and `ANY_KEY`, and `FieldPathError` and `PointerError` carry the reason of a defect;
- the functions of YAML, as the [YAML scalars specification](../../docs/specification/yaml-scalars.md) states: the function `load_yaml` reads a YAML text by the core schema of YAML 1.2, the function `reads_alike` tells whether YAML 1.1 and the core schema read a plain scalar alike, and the function `scalar` returns the written form of a string, valid in every position or, with the option `flow=False`, in a block position;
- the published specification: the identifier `ADDRESSING_ID` of the resource `addressing.v1`, the function `addressing_schema()` returning a copy of that resource, and the mapping `IMPLEMENTED_SPECIFICATION` of the versions that the distribution implements.

Every invalid configuration raises `ConfigurationError`.

## Versioning

The distribution carries a version of its own. The version follows [Semantic Versioning](https://semver.org/) and starts at `0.1.0`. The version changes only when the interface or the behaviour of `anagraphe_read` changes. Before 1.0.0, a breaking change raises the minor version. The version of the command line changes apart, and a release of the command line leaves this version unchanged.

The test suites of Anagraphe run the conformance cases under `specs/conformance/` against this distribution, as they run them against the TypeScript read package [`@anagraphe/read`](../read/README.md).
