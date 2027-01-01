# ADR 0023: Mentions of a path

**Status**: Accepted by the researcher on 2026-12-27. The researcher ratified these points:

- a mention is every candidate of a syntax, whether or not a file lies there and whether or not its syntax is strict, and every bare path of a text file, each counted once;
- `anagraphe_read` publishes the mentions of one file, and the consumer chooses the files that it reads;
- a mention naming no file carries every path that a move tries for it.

The drafter derived the remaining rules from these points and from accepted records. The researcher has not ratified them separately:

- the method is `RepositoryReader.mentions(path)`, and it returns one `Mention` per written path, with its `target` and its `readings`;
- a mention naming an existing file or folder carries that path alone;
- the mentions read the Markdown links and the wikilinks of every text file, as a move reads them;
- the move and the mentions share one pattern of a bare path and one function listing the readings of a target.

---

## Problem Statement

A layout of Architekta declares retired path prefixes, and its rule `path/retired` reports a text that still names one. The rule searched the raw text of each file for the prefix, after removing the URLs and the absolute paths. The search reads the characters of a path, not the path that they name. For example, a relative link `notes/research/a.md` in `docs/` holds the prefix `research/`, although it names `docs/notes/research/a.md`. The move of Anagraphe rewrites every pointer and every bare path that names a moved file. Anagraphe therefore already knows how a text names a path. However, `RepositoryReader.references` keeps only the pointers, and it keeps a candidate naming no file only when its syntax is strict. The syntax `code` of a code span is not strict. No file lies at a retired path, so the pointers hide the very paths that the rule seeks.

**Questions to be addressed**:

1. Which written paths count as naming a path?
2. Which files does the answer cover?
3. Which path does a mention name when no file lies there?

---

## Decision Drivers

- **Same forms**: the move and every check that a text names a path read the same forms, so that a path that a move would rewrite is the path that a check reports.
- **Consumer owns its files**: the consumer decides which files it reads, such as the tracked files of a layout without its exempt records.
- **No lost mention**: a path written in prose, in a script or in a configuration value counts, as the former search counted it.
- **One finding per mention**: a path found by two syntaxes, or by a syntax and the bare search, counts once.

---

## Considered Options

1. **Pointers only**: the consumer reads `RepositoryReader.references`.
2. **Syntaxes without bare paths**: every candidate of the syntaxes, whether or not it names a file.
3. **Syntaxes and bare paths, per file**: every candidate of the syntaxes and every bare path of one file.
4. **Syntaxes and bare paths, per repository**: one query returns the mentions of a prefix across the files that Anagraphe walks.

---

## Analysis of Options

### Individual Assessment

- **Pointers only**: the method exists. However, a code span counts only when it names a file, so a code span naming a retired path is dropped.
- **Syntaxes without bare paths**: every syntax counts, strict or not. However, a path in prose or in a script string escapes every syntax, and the former search reported it.
- **Syntaxes and bare paths, per file**: the forms are those of the move, and the consumer applies its own exclusions, such as the records that a layout retains.
- **Syntaxes and bare paths, per repository**: the query matches the question as the consumer asks it. However, the walk of Anagraphe leaves out the hidden files and the files of its exclusions. A layout still reads these files.

A mention naming no file can be read from the folder of its file, from the root, or under another style. By default, the conventions read the content of a file from its folder first. Under that first style alone, `research/a.md` written in `docs/note.md` names `docs/research/a.md`, and the retired prefix `research/` escapes. The readings that a move tries cover both paths.

### Summary: Comparison by Criteria

| Option | One definition | Consumer owns its files | No lost mention | One finding per mention |
| --- | --- | --- | --- | --- |
| Pointers only | no: a code span counts only when it names a file | yes | no: a code span naming a retired path escapes | yes |
| Syntaxes without bare paths | no: the move also rewrites bare paths | yes | no: a path in prose or in a script escapes | yes |
| Syntaxes and bare paths, per file | yes | yes | yes | yes |
| Syntaxes and bare paths, per repository | yes | no: the walk of Anagraphe decides | yes | yes |

---

## Conclusions

### Decision

**Chosen option**: syntaxes and bare paths, per file, with every reading of a mention naming no file.

**Justification**: the move already defines how a text names a path. Anagraphe publishes these forms file by file. Then every consumer reads the forms of the move, and chooses its own files.

**Discarded options**:

- **Pointers only** and **Syntaxes without bare paths**: each loses mentions that the former search reported.
- **Syntaxes and bare paths, per repository**: the walk of Anagraphe would replace the files of the consumer.

### Final Answers

1. Every candidate of a syntax and every bare path of a text file counts, once, where no earlier syntax took its span.
2. Each call covers one file, named by the consumer.
3. A mention naming an existing file or folder names it alone. Otherwise it may name every path that a move tries: from the folder of its file, from the root, from each base folder, and from each folder from which LaTeX compiles the file.
4. A bare token without a slash counts only when the text after its last dot holds a letter, for the move as for the mentions. The SVG drawings of the Geonexus vault hold 6.3 million numbers such as `1.5`, and each counted as a mention under the former shape. These numbers took 22 s of the 90 s that the mentions of the vault took.

---

## Implications

- **Read side**: `RepositoryReader.mentions(path)` returns the `Mention` of each written path. The method first appeared in version 0.20.0. The bare path and the readings of a target move into `anagraphe_read`, and `anagraphe move` reads them there.
- **Consumers**: the rule `path/retired` of Architekta reports a mention whose readings lie under a retired prefix, in the files that its layout reads.
- **Remaining gap**: a path written without a slash and without a suffix, such as the bare word `research`, counts as a word, not as a mention.

---

## See Also

### Related Decisions

- [ADR 0003](0003-pointers-across-moves.md): Extends. The forms that a move rewrites become a published answer.
- [ADR 0016](0016-latex-compile-folder.md): Relates to. A LaTeX path is also read from the folder of each main document compiling its file.
- [ADR 0021](0021-path-fields-of-records.md): Relates to. A field marked by `x-path` is a mention of the syntax `record-path`.
