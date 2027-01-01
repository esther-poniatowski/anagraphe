# Reference specification

The pointers between the files of a repository are kept valid by Anagraphe. Each pointer that names no file or anchor, or breaks a convention, is reported by the command `anagraphe refs check`, and so is each block anchor token written in the prose in place of a link. Every pointer to a moved file or folder is rewritten by the command `anagraphe move`, which also performs the move. This page assumes an installed Anagraphe and an `anagraphe.yml` of the format `anagraphe:configuration@4`, as described in the [configuration guide](configuration.md).

## Kinds of pointer

A pointer is written in one **syntax**, and a syntax yields candidates that may or may not name a file. A candidate naming a file is a pointer. A candidate naming no file is reported as `broken` only where its syntax is **strict**, since a code span or a string of code may hold an example, a command or no path at all. Five syntaxes are built in:

| Syntax | Notation | Files read | Omitted suffixes | Strict by default |
| --- | --- | --- | --- | --- |
| `markdown` | `[text](notes/a.md#^claim)`, embeds included | `md` | none | yes |
| `wikilink` | `[[notes/a#^claim\|text]]`, embeds included | `md` | `.md` | yes |
| `code` | a path written alone in a code span: `` `notes/a.md` `` | `md` | none | no |
| `latex` | `\input`, `\include`, `\subfile`, `\includegraphics`, `\includepdf`, `\lstinputlisting`, `\addbibresource` | `tex`, `sty`, `cls` | `.tex`, `.pdf`, `.png`, `.jpg`, `.jpeg`, `.eps`, `.svg`, `.bib` | yes |
| `record-path` | a string value of a field marked by `x-path` in the schema of its record, as stated in [Path fields of records](#path-fields-of-records) | `md` (frontmatter), `yml`, `yaml`, `json`, `toml` | none | yes |

The Markdown syntaxes read the regions of [Merismos](https://github.com/esther-poniatowski/merismos), the span library, under its Obsidian syntax. A link inside a code block, a code span or mathematics is read by no syntax. A link written in a frontmatter value is read as in the body. The syntax `latex` skips comments and resolves each path from the compile folder of LaTeX, the folder of the main document. A **main document** is a file holding `\documentclass`. Each file reached from a main document through `\input`, `\include` or `\subfile`, at any depth, is compiled by LaTeX from the folder of the main document. For example, `tex/main.tex` includes `tex/parts/body.tex`, and `body.tex` names `tex/parts/table.tex` as `\input{parts/table}`. A graphic of `\includegraphics` or `\includepdf` is also searched by LaTeX in each folder listed by a `\graphicspath` declaration reached by the main document. When one file is reached by several main documents, a path in that file names its target as soon as the target is found by one main document.

A command whose path holds a macro, such as `\input{\RootPath/style}`, is not read by the check, and neither is a search path set by the build, such as `TEXINPUTS`. A folder can therefore be hidden from the search of a graphic by three constructions: an input whose path holds a macro, an input that leaves the repository, and a `\graphicspath` folder built from a macro. When the files of a main document hold one of these constructions, a graphic held by no searched folder counts as `unevaluated-search-path`, a warning, instead of `broken`.

Besides the pointers of the declared syntaxes, every **bare path** of every text file, such as a path in a Python string or a configuration value, is rewritten by a move when the path resolves to a moved file. A token counts as a path when it holds a slash or names a file with a suffix that holds a letter. Therefore, a bare word or a number such as `1.5` is never rewritten by a move.

## Declare the section

In the section below, three URL schemes are admitted, the Markdown links of YAML files are read as well, and a syntax of keys is declared for the `source` values of the glossary records:

```yaml
_schema: anagraphe:configuration@4
references:
  exclude:
    paths: [templates/]
  schemes: [https, mailto, zotero]
  syntaxes:
    markdown:
      when: {types: [md, yml]}
    glossary:
      when: {paths: ["/specs/glossary/"]}
      keys: [source]
```

Each key of the section is optional. Under a section written as `references: {}`, the built-in syntaxes are read under the default conventions.

| Key | Value | Default |
| --- | --- | --- |
| `exclude` | the files left unread, by pattern and by metadata, after the shared `exclude`, as stated in the [configuration guide](configuration.md) | none |
| `schemes` | the URL schemes resolved outside the repository, as a list or as a mapping to glosses | `https`, `http`, `mailto` |
| `fragments` | `block` admits only a block anchor `#^name`; `any` admits every fragment | `block` |
| `syntaxes` | redefinitions of the built-in syntaxes, and further syntaxes by name | the built-in syntaxes |
| `conventions` | the rules fixing the syntaxes, the path styles and the strictness admitted, by location, type, metadata, region or syntax | see below |
| `unlinkable` | the files that must not be cited by the other files, such as notes unfiled or superseded | none |
| `build_products` | the folders written by a build, as patterns in the syntax of `.gitignore` | none |
| `ignore` | the kinds of issue left unreported | none |

## Syntaxes

A built-in syntax is redefined under its name, with the keys `when`, `omit`, `unresolved` and `enabled` of the table below. A further syntax is declared under a new name, either by a pattern or by keys:

```yaml
references:
  syntaxes:
    latex:
      omit: [.tex, .pdf, .png]
    python:
      when: {types: [py]}
      pattern: "[\"'](?P<target>[\\w./-]+/[\\w.-]+)[\"']"
      comment: "#"
      unresolved: ignore
    sources:
      when: {types: [json, toml, yml]}
      keys: [source, inputs]
      form: path
```

| Key | Value | Default |
| --- | --- | --- |
| `when` | the files read, as a condition on `paths`, `types` and `where`, stated in the [configuration guide](configuration.md) | every file |
| `pattern` | a regular expression capturing the target in a group named `target` | one of `pattern` and `keys` |
| `keys` | the keys of a YAML, JSON or TOML document whose values are pointers, at any depth | one of `pattern` and `keys` |
| `form` | for `keys`: `path` for a bare path, `link` for one Markdown link or wikilink | `path` |
| `comment` | for `pattern`: a marker opening a comment to the end of its line, whose targets are not read | none |
| `omit` | the suffixes that a target may omit | none |
| `unresolved` | `report` or `ignore` a target naming no file | `report` |
| `enabled` | whether the syntax is read | `true` |

A value of a key may be one string or a list of strings, and a bare path is read as written, without percent-decoding. When a key holds values of several kinds across the repository, only the files holding paths should be named under `when`. For example, a `source` key may hold a path in the glossary records and the name of a website in an asset registry. A record whose schema declares its path fields needs no syntax of keys, as stated in the next section.

## Path fields of records

Each field of a record whose values are paths to files of the repository can be marked by the keyword `x-path` in the schema of the record contract. The value of the mark is the path style from which every value of the field resolves: `relative`, `root`, `absolute`, `shortest`, `document`, or `{base: folder}`, as defined in the table of [Conventions](#conventions). The mark must sit on the schema node of a string field, on the `items` of an array of strings, or on a definition reached by a `$ref`:

```yaml
type: object
properties:
  source: {type: string, x-path: root}
  figures:
    type: array
    items: {type: string, x-path: {base: figures}}
  cover: {$ref: '#/$defs/file'}
$defs:
  file: {type: string, x-path: relative}
```

A record of this contract may then write `source: notes/a.md#^claim`, `figures: [plot.png]` and `cover: ../covers/a.png`. Each value is a bare path with an optional fragment, read as written by the built-in syntax `record-path`:

- **Records read**: a note, through its frontmatter, or a YAML, JSON or TOML document, when the binding key of the record, `_schema` by default, names a contract of the schema registry. The registry is the schema registry declared under `targets.records`, else under `bindings.records`; without a registry, no file is read by the syntax. A record naming no contract, or a contract outside the registry, is not read.
- **Path style**: the path styles of the conventions are replaced, for the field, by the style of the mark. A value naming its file under another style is reported as `convention`.
- **Other settings**: the syntax is governed by a rule of `conventions` or an entry of `unlinkable` only when `record-path` is named by the `syntaxes` of that rule or entry. Under a rule naming no syntax, `record-path` therefore remains admitted, with the strictness of its definition. The syntax can be redefined under its name, such as `record-path: {enabled: false}`. When a marked key is also read by a syntax of keys, a broken value is reported a second time by that syntax, so the key should be removed from it.
- **Values read**: a non-empty string alone; a number, an empty string, and the value of a mark on an object or an array node yield no pointer.

A mark naming no style, a mark at the root of a schema, and a mark under an applicator other than `properties`, `items` as a single schema, `additionalProperties`, `allOf`, `anyOf`, `oneOf` and `$ref` are reported as `invalid-path-declaration`, at the mark in the schema file, and their field is not read. The invalid marks of every contract of the registry are reported by the check, including on a run that names files. The decision is recorded in [ADR 0021](../adr/0021-path-fields-of-records.md).

## Conventions

A convention fixes how the pointers of a file are written: in which **syntaxes**, in which **path styles**, and which syntaxes are **strict**. The path styles are the starting points of a path:

| Style | Starting point | Example from `notes/sub/a.md` to `docs/b.md` |
| --- | --- | --- |
| `relative` | the folder of the holding file | `../../docs/b.md` |
| `root` | the repository root | `docs/b.md` |
| `absolute` | the repository root, after a slash | `/docs/b.md` |
| `shortest` | the shortest end of the path naming one file, as Obsidian writes wikilinks | `b` |
| `{base: folder}` | a declared folder, such as the root of a project inside a vault | `b.md`, under `{base: docs}` |
| `document` | for LaTeX, the folder of a main document compiling the file, or a folder of its `\graphicspath` for a graphic | `docs/b.md`, when `main.tex` at the root compiles the file |

The conventions are declared as a list of rules in the section `conventions`. Each rule holds an optional condition under `when`, and sets `format`, `path` or `strict`, each as one value or as a list of admitted values:

```yaml
references:
  conventions:
    - format: [markdown, code]
      path: relative
    - when: {regions: [metadata]}
      path: root
    - when: {paths: ["/journal/"]}
      format: wikilink
      path: shortest
    - when: {paths: ["/docs/"]}
      strict: [markdown, wikilink, code]
    - when: {syntaxes: [latex]}
      path: [relative, {base: manuscript}]
```

A condition admits five parts, and a rule applies to a pointer meeting every part stated by the rule:

| Part | Value |
| --- | --- |
| `paths` | patterns in the syntax of `.gitignore`, matched against the path of the holding file |
| `types` | file suffixes, such as `md` or `tex` |
| `where` | metadata filters of the form of the `where` of a group; one matching filter suffices |
| `regions` | `metadata`, the span holding the fields read by the metadata source of the file, or `content` |
| `syntaxes` | the syntaxes of the pointers governed by the rule; without it, every syntax but `record-path` |

The rules cascade. The built-in rules come first:

- every syntax is admitted, and each syntax keeps its default strictness;
- a pointer of the content is `relative`, and a pointer of the metadata is `root`;
- a backticked path admits both `relative` and `root`, as backticked paths are customarily written;
- a LaTeX path admits `document` and `relative`.

Each declared rule follows in its order, and a matching rule overrides only the keys set by that rule. A rule setting a format alone therefore keeps the path style of an earlier rule. The keys of an index that name files, such as `members` and `external`, are links in the metadata of the index, and are checked as such.

## Unlinkable files

Some files must not be cited by the rest of a repository, since their content is provisional or superseded. Such files are selected under the key `target` of each entry of the section `unlinkable`. Under the entries below, an archived or deprecated note must not be cited, except from an index, and a link into an unfiled note is reported as a warning:

```yaml
references:
  unlinkable:
    - target: {where: [{status: [archived, deprecated]}]}
      unless: {where: [{role: index}]}
    - target: {where: [{status: inbox}]}
      blocking: false
```

| Key | Value | Default |
| --- | --- | --- |
| `target` | the cited files, as a condition on `paths`, `types` and `where`, which must state one part | required |
| `unless` | the citing files exempted from the entry, as a condition | none |
| `blocking` | whether a citation is a violation, or a warning when `false` | `true` |
| `syntaxes` | the syntaxes of the pointers governed by the entry | `markdown`, `wikilink` |

A pointer breaks an entry when its syntax is listed, its cited file meets `target`, and its holding file does not meet `unless`. The first entry broken is reported. A file selected by the `target` of an entry may cite freely, since the rule protects the other files from depending on that material, not the material from itself. A file excluded by path in the section, such as a template, is never unlinkable, since its metadata belongs to the notes instantiated from it. A file excluded by its metadata, such as an archived note left unchecked, stays unlinkable.

## Build products

A file written by a build can be named by a source before the build runs. For example, the LaTeX of a chapter is written by a converter into `tex/generated/` before each compilation, and read by the main document with `\input{generated/chapter}`. The folder is ignored by Git, so the file is absent from a fresh clone, and its path names no file there. The folders written by a build should be listed under the key `build_products`, as patterns in the syntax of `.gitignore`:

```yaml
references:
  build_products: ["**/tex/generated/"]
```

A path that names no file is not reported as `broken` when one of the paths sought for it lies below a declared folder that is absent. When several folders of the path match a pattern, the exemption is decided by the outermost of them. Once that folder exists, the build has run, so a file not written by the build is `broken`. The declaration applies to every syntax and every path style, such as the folder of a main document compiling the file. No issue is reported for an exempt path. The decision is recorded in [ADR 0022](../adr/0022-build-products.md).

## Raw anchors

The anchor of a block is declared by a token `^name` closing a line of the block, and cited by a fragment `#^name`. The same token written elsewhere in the prose is a **raw anchor**: the token is visible to a reader, and no link leads to the block. A raw anchor is reported as `raw-anchor` in each Markdown file read by the check:

```markdown
A bound holds for every input. ^bound-claim

Use ^bound-claim for details.
Use [the bound](#^bound-claim) for details.
```

The first paragraph declares the anchor. In the second paragraph, the first line holds a raw anchor, and the second line cites the block by a link. A token is a caret followed by a block anchor name, after the start of a line, a space, an opening parenthesis or the `#` of a fragment. A caret after a word or a closing bracket, as in `x^2` or `\mathbb{R}^d`, is a superscript, and a footnote `[^1]` opens on a bracket, so neither is a token. A token closing its line after a space is read as the declaration of an anchor, as in the check of `broken-anchor`, so it is never reported.

The prose is read through the regions of Merismos. A token inside a link, its text included, a code span, a code block, mathematics or the frontmatter lies outside the prose, so it is never reported. Each raw anchor is reported, several on one line included. To leave the prose unread, list the kind under `ignore`.

## Move a file or a folder

To move one file or one folder, run the command `anagraphe move OLD NEW`. Every pointer to it is then rewritten in the files left unexcluded by the section. A rewritten pointer keeps its syntax, its path style, its fragment, a suffix omitted by its syntax and, in a Markdown link, its percent-encoding. A wikilink written by its shortest end takes the shortest end naming the moved file alone. A file-relative pointer held by a moved file is recomputed from its new folder. A value of a field marked by `x-path` keeps the style of its mark, a base folder of the mark included, even when its path also names a file under another style. When the configuration declares the section `indexes`, the indexes are also updated by the move, as described in the [usage guide](usage.md). Every planned rename and edit is printed under the option `--dry-run`, which changes no file.

## Read the reported issues

Each issue is printed as `path:line: kind: target: detail`. For each kind of issue, the cause and the repair are as follows:

| Kind | Cause | Repair |
| --- | --- | --- |
| `broken` | the path of a strict syntax names no file under any path style, and lies below no absent folder of `build_products`; the detail names each starting point from which the path was sought, such as the folder of the file, the repository root or a base folder | correct the path, restore the file, or, for a file written by a build, declare its folder under `build_products` |
| `unevaluated-search-path` | a warning: a LaTeX graphic names no file in the folders searched, and the files of its main document hide a folder of the search | none when the build finds the graphic; otherwise correct the path |
| `ambiguous-link` | the end of a path names several files, and no other style names one | write a longer end, or a path from the root |
| `link-format` | the pointer is written in a syntax left out by its convention | rewrite the pointer in an admitted syntax |
| `outside-repository` | the path names a file outside the repository, so it resolves on one machine only | move the file into the repository, or cite it by a URL |
| `convention` | the path names a file only under a path style left out by its convention | rewrite the path in an admitted style |
| `broken-anchor` | the fragment `#^name` names no block anchor of the cited file | add the anchor `^name` at the end of the cited line, or correct the fragment |
| `heading-fragment` | under `fragments: block`, a fragment opens on no caret, as the slug of a heading does | cite a block anchor `#^name`, since a slug changes with the heading |
| `foreign-scheme` | the target carries a URL scheme outside `schemes`, such as an address written by an editor | replace the address by a path, or declare the scheme |
| `raw-anchor` | a block anchor token `^name` is written in the prose, elsewhere than at the end of its line | cite the block by a link, such as `[text](#^name)`, or move the token to the end of the line declared by it |
| `unlinkable-target` | the cited file is declared unlinkable under `unlinkable`, and the holding file is not | cite a linkable file, or change the status of the cited file |
| `unreadable-file` | a document read by a syntax of keys cannot be parsed | correct the syntax of the document |
| `invalid-path-declaration` | a mark `x-path` of a record schema names no path style, marks the root of the schema, or sits under another applicator | write one path style on the node of the string field |

A kind listed under `ignore` is not reported. The kinds `unreadable-file` and `invalid-path-declaration` cannot be ignored, since a file left unparsed, or a field whose mark is invalid, hides its pointers. The command exits with `1` when an issue is reported, and with `2` when the configuration or a named target is invalid.
