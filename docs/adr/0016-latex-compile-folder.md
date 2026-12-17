# ADR 0016: Compile folder of a LaTeX path

**Status**: Accepted by the researcher on 2026-12-17. The researcher ratified these points:

- the syntax `latex` reads from the sources the folder in which LaTeX compiles a file: the folder
  of each main document that reaches the file through its inputs;
- when two or more main documents reach a file, a path of that file is `broken` only when no main
  document finds its target;
- the check reports as a warning of its own kind a graphic found in no searched folder when the
  sources hide a folder of the search.

The drafter derived the remaining rules from these points and from the semantics of LaTeX. The
researcher has not ratified them separately:

- a main document is a file holding `\documentclass`;
- the path style is named `document`, and the warning kind `unevaluated-search-path`;
- the check searches together the folders of every `\graphicspath` that a main document reaches;
- an input that leaves the repository hides a folder of the search of graphics, as an input built
  from a macro does.

---

## Problem Statement

LaTeX compiles from the folder of the main document, and resolves the path of `\input`,
`\include` and `\subfile` from that folder. LaTeX resolves the path of `\includegraphics` and
`\includepdf` from the same folder and from each folder that `\graphicspath` declares. Up to
0.16.3, the syntax `latex` resolved a path from the folder of its holding file or from the
repository root. For example, `tex/main.tex` includes `tex/parts/body.tex`, and `body.tex` writes
its inputs from `tex/`; the check reported each of these inputs as `broken`. In the project
mixture-input-encoding, 39 of the 64 `broken` findings in LaTeX files named an existing file. A
move also left such an input unchanged, because the input named no file under the styles of the
move.

The path style `{base: folder}` starts from one fixed folder. The compile folder differs between
artifacts, so this style needs one convention rule per artifact.

**Questions to be addressed**:

1. Which unit owns the folder from which a LaTeX path resolves?
2. What does the check report for a graphic found in no searched folder, when the sources hide a
   folder of the search?

---

## Decision Drivers

- **Decoupling**: Anagraphe holds no layout of a consumer, such as `artifacts/*/tex/`, and a
  consumer restates no fact that its sources already state.
- **Correctness**: a LaTeX path is `broken` only when LaTeX, compiling from a main document, would
  not find its file.
- **Robustness**: a new artifact needs no declaration, and a path behind a macro raises no false
  `broken`.
- **Usability**: `anagraphe move` keeps the inputs of an included file valid.

---

## Considered Options

1. **Declared bases**: each consumer declares one `{base: <artifact>/tex}` per artifact.
2. **Compile folders derived from the sources**: the syntax `latex` finds the main documents and
   follows their inputs, and reads the literal folders of `\graphicspath`.
3. **Marker path style**: a configurable style resolves from the nearest ancestor folder holding
   a marker file, such as `ktisma.toml`.
4. **Build record**: Anagraphe reads the files opened by a build, recorded by the build tool or by
   `latexmk -recorder`.
5. **Lenient syntax**: a consumer marks the syntax `latex` as not strict.

---

## Analysis of Options

1. **Declared bases**
* Pros:
  - No change of Anagraphe.
* Cons:
  - Decoupling: the configuration repeats the list of artifacts.
  - Robustness: a new artifact reports `broken` until its rule exists.

2. **Compile folders derived from the sources**
* Pros:
  - Decoupling and correctness: the folder follows from `\documentclass` and the inputs, as
    LaTeX reads them.
  - Usability: a move rewrites an input from the compile folder.
* Cons:
  - A folder built from a macro, or a search path set by the build environment, stays unread.

3. **Marker path style**
* Pros:
  - Generic beyond LaTeX.
* Cons:
  - Correctness: a standalone figure document between a file and its main document is taken as
    the main document, and a file included by two main documents receives one folder only.

4. **Build record**
* Pros:
  - Correctness: the record holds the files that macros and the build environment select.
* Cons:
  - Robustness: the record exists only after a build and goes stale; a move runs before any
    build.

5. **Lenient syntax**
* Cons:
  - Correctness: every missing file in a LaTeX source passes unreported.

---

## Conclusions

### Decision

**Chosen option**: Compile folders derived from the sources.

**Justification**: The sources and the semantics of LaTeX fix the compile folder, and the syntax
`latex` already owns both. The consumer therefore declares nothing, and Anagraphe holds no layout
of a consumer.

**Discarded options**:
- **Declared bases**: the configuration repeats the artifacts.
- **Marker path style**: the nearest marker is not the compile folder of a standalone figure.
- **Build record**: a move cannot wait for a build.
- **Lenient syntax**: every missing file of a LaTeX source passes unreported.

### Final Answers

1. The syntax `latex` of Anagraphe owns the compile folder. A path names its target under the
   style `document` when the target lies at that path from the folder of a main document that
   reaches the holding file. The built-in conventions admit `document` and `relative` for LaTeX.
   The check also searches a graphic, but not an input, in the folders of `\graphicspath`.
2. The check reports a graphic found in no searched folder as the warning
   `unevaluated-search-path` when the files of its main document hide a folder of the search: an
   input or a graphics folder built from a macro, or an input that leaves the repository.
   Otherwise the graphic is `broken`.

---

## Implications

- **Read distribution**: `anagraphe-read` gains the module `_references/latex.py`, the path style
  `document` and the field `Resolution.unevaluated`, and raises its version.
- **Move**: a move writes the new path of a moved input from the compile folder.
  A main document moved alone changes the compile folder of its included files, and the move does
  not rewrite their inputs.
- **Open**: the check does not read a search path that the build sets, such as `TEXINPUTS`.

---

## See Also

### Related Decisions

- [ADR-0003](./0003-pointers-across-moves.md): Extends the styles under which a move rewrites a
  pointer.
