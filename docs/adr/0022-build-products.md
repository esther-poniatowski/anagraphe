# ADR 0022: Folders written by a build

**Status**: Accepted by the researcher on 2026-12-24. The researcher ratified these points:

- the configuration of the references declares the folders that a build writes, so that a fresh clone passes the check before any build;
- the check reports no issue for a path that this declaration exempts, not even a warning.

The drafter derived the remaining rules from these points and from accepted records. The researcher has not ratified them separately:

- the key is named `references.build_products`, and it lists patterns in the syntax of `.gitignore`;
- a path is exempt only while its declared folder is absent, so a file that a completed build did not write stays `broken`.

---

## Problem Statement

A build can write a file that a source names before the build runs. For example, Metaplasmos converts the Markdown text of a document into LaTeX in the folder `tex/generated/` before each compilation, and the main document reads that LaTeX through `\input{generated/chapter}`. Git ignores the folder, since a build regenerates its content. Therefore, a fresh clone lacks the file, and the check reports the pointer as `broken`. The gate of Geonexus checks a fresh checkout of the staged tree before each commit, so it refuses the commit for this reason alone.

**Questions to be addressed**:

1. Which pointers naming a file that the build has yet to write does the check accept?
2. Who declares the folders that a build writes?
3. What does the check report once the build has run?

---

## Decision Drivers

- **No false break**: a fresh clone passes the check before any build.
- **No lost check**: every other rule still checks the file that holds the pointer, and a misspelled path below a build folder is still reported after a build.
- **Repository owns its folders**: following [ADR 0001](0001-repository-boundary.md), Anagraphe names no folder of a consumer, so each repository declares where its own builds write.
- **Zero warnings**: a fresh clone that passes the check emits no warning, so that the count of warnings stays at zero.

---

## Considered Options

1. **Tracked build output**: the repository commits the files that its build writes, such as the LaTeX converted from Markdown.
2. **Suppressed findings**: the commit gate of the consumer suppresses each finding of such a pointer.
3. **Excluded holders**: the repository lists each file holding such a pointer under `exclude.paths`.
4. **Folders inferred from Git**: every folder that Git ignores counts as a folder written by a build.
5. **Declared folders, exempt while absent**: the repository lists the folders that a build writes; a path below a listed folder is exempt while the folder is absent.
6. **Declared folders, exempt always**: the repository lists the same folders; a path below a listed folder is never reported as `broken`.

---

## Analysis of Options

### Individual Assessment

- **Tracked build output**: each clone holds the files, so the check passes without any change to Anagraphe. However, the tracked files duplicate their source, and they differ from it after each edit of the source that precedes a build.
- **Suppressed findings**: the gate of the consumer already offers the mechanism. However, each new document adds entries, whereas the suppressions of Geonexus record a frozen set of earlier findings that only shrinks.
- **Excluded holders**: the configuration already offers the mechanism. However, the excluded main document loses every other rule of the check, its other inputs and its graphics included.
- **Folders inferred from Git**: the repository declares no new key, since the configuration already reads the rules of Git under `exclude.git_ignored`. However, Git also ignores files that no build writes, such as a configuration file of one machine or an unfinished file of another session. A pointer to such a file is broken in every other clone, yet the inferred folders exempt it.
- **Declared folders, exempt while absent**: the repository states which folders its build writes, and the check reads the absence of such a folder as a build that has not run. Once the folder exists, a file that the build did not write is broken, so a misspelled path is reported after the first build.
- **Declared folders, exempt always**: the rule is simpler, since the check never inspects the folder. However, a misspelled path below a declared folder is never reported, even after a build.

### Summary: Comparison by Criteria

| Option | No false break | No lost check | Repository owns its folders | Zero warnings |
| --- | --- | --- | --- | --- |
| Tracked build output | yes, while the copies match their source | yes | yes | yes |
| Suppressed findings | yes | no: entries accumulate | yes | yes |
| Excluded holders | yes | no: every rule leaves the holder | yes | yes |
| Folders inferred from Git | yes | no: a pointer to an ignored file of one machine passes | no: Git decides | yes |
| Declared folders, exempt while absent | yes | yes, after the first build | yes | yes |
| Declared folders, exempt always | yes | no: a misspelled path passes | yes | yes |

---

## Conclusions

### Decision

**Chosen option**: declared folders, exempt while absent.

**Justification**: only the repository knows which folders its build writes. Once such a folder exists, the build has run, so a missing file below it is a genuine break.

**Discarded options**:

- **Tracked build output**: the tracked files duplicate their source and fall out of step with it.
- **Suppressed findings** and **Excluded holders**: each loses checks, entry by entry or file by file.
- **Folders inferred from Git**: an ignored file is not always written by a build.
- **Declared folders, exempt always**: a misspelled path is never reported.

The check reports no issue for an exempt path. [ADR 0016](0016-latex-compile-folder.md) reports a graphic behind a hidden search folder as a warning, since the check cannot tell whether the graphic exists. An exempt path differs: the declaration states that a build writes its file, so the check knows why the file is absent, and a warning would appear in every fresh clone.

### Final Answers

1. A path that names no file is not broken when one of the paths sought for it lies below a declared folder that is absent. The outermost folder of the path that a pattern names decides.
2. The repository declares the folders under `references.build_products`, as patterns in the syntax of `.gitignore`.
3. Once the folder exists, the check reports a missing file as `broken`, like any other path.

---

## Implications

- **Read side**: `Resolution.sought` of `anagraphe_read` lists the repository-relative paths sought under each path style of a target, and the read distribution takes the version 0.19.0.
- **Consumers**: Geonexus declares `**/tex/generated/` once it pins the release that carries the key. The project repositories that convert Markdown into LaTeX in the same folder can declare the same pattern.
- **Remaining gap**: before the first build, a misspelled path below an absent build folder raises no issue. The check of the working tree after a build reports it.

---

## See Also

### Related Decisions

- [ADR 0001](0001-repository-boundary.md): Relates to. Each repository declares its own build folders, and Anagraphe names none.
- [ADR 0003](0003-pointers-across-moves.md): Extends. The check of the references gains an exemption from the kind `broken`.
- [ADR 0016](0016-latex-compile-folder.md): Relates to. A LaTeX path is sought from the folder of each main document compiling its file, and these paths count among the paths sought for an exemption.
