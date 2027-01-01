# Usage

Anagraphe serves repositories whose records already declare their navigation metadata. Install the package in a dedicated environment, place the configuration file at the repository root, and keep the referenced metadata schema and index-type schemas under version control.

## Update managed blocks

Every selected index is first rendered and validated by the write command. No file is written when any blocking issue occurs:

```sh
anagraphe indexes write
```

To restrict the processing to one index, one member whose parent index must be updated, or one directory, pass its path:

```sh
anagraphe indexes write docs/
```

## Check repository drift

To detect drift, the check command compares the source files with the deterministic rendering, and preserves every byte. The same command also checks the references when the section `references` is declared in the configuration, the bindings of the texts when the section `bindings` is declared, the logical targets between records when the section `targets` is declared, and the record registry when the section `records` is declared:

```sh
anagraphe check
```

An exit status of `1` reports an index violation, a stale block, a broken reference, an invalid binding, an unresolved target or a finding of the record registry. An exit status of `2` reports an invalid configuration, or a target that names no file to read.

## Move a file or a folder

A move through Anagraphe keeps every pointer to the moved files valid, and keeps the indexes of the affected folders consistent. To print the planned rename and edits without changing a file, first run the command below:

```sh
anagraphe move notes/draft.md archive/draft.md --dry-run
```

Without the option `--dry-run`, the same command prints the plan, asks for a confirmation on a terminal, and then applies the plan in three steps. The plan is applied without the question under the option `--yes`; without a terminal and without `--yes`, the command stops with status `2` and changes no file. A declined confirmation exits with status `1` and changes no file. The three steps are:

1. **Rewrite and rename.** Every pointer to the moved files is rewritten, and the path is renamed with `git mv` when it is tracked by Git. Every edited file is restored when the rename fails.
2. **Update the indexes.** The key `index` of each moved member is set to the index of its new folder. A member taken out of its index by the move is dropped from the explicit lists of that index; a member of an index is a file of its folder or the index of a direct subfolder. A member moved out of its folder is dropped from the build manifest of that folder. The generated regions of the old and the new parent indexes are written again.
3. **Check.** The moved and edited files are checked, and each old path left in a file is printed as a warning `residue`, such as a path held by an excluded file.

When an affected index already holds a blocking issue, the index keeps its region, and its issue is printed. The move then exits with `1`, although its rename and its edits are applied.

## Check the references after a move outside Anagraphe

The pointers to a file moved or renamed outside Anagraphe become stale. Each stale pointer is reported at its line, under the kind of its defect, by the command `anagraphe refs check`:

```sh
anagraphe refs check
```

The pointers read by the check, and the repair of each reported kind, are listed in the [reference specification](references.md).

## Use another repository root

Without the option `--root`, the root is taken from the variable `ANAGRAPHE_ROOT`, and otherwise from the nearest folder, from the current one upwards, holding `anagraphe.yml` at one of its places, so that a command can run from any subfolder of the repository. The places are the folder itself, its subfolder `.config/`, and its subfolder `config/`, as stated in the [specification of Hodegos](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md). To invoke Anagraphe without changing its own working directory, an orchestrator can pass the option `--root`:

```sh
anagraphe check --root ../research-project
```

The targets, `--config` and `--output` are still read from the current folder.

The repository-owned inputs are defined in the [configuration guide](configuration.md). The complete command surface is listed in the [CLI reference](cli-reference.md).
