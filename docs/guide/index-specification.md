# Index Specification

The collection of an index is specified in its frontmatter: how the members divide into groups, and how each group orders, nests and displays its members. The groups are rendered by the generator between the markers of the region of groups, and no group or order is read from the members themselves.

This page assumes two prerequisites: a repository configured by the [configuration guide](configuration.md), and an index holding the region of groups in its body:

```markdown
<!-- index groups -->
<!-- /index -->
```

Every link of the frontmatter must name its file from the repository root, except a web address under `external`.

## Declare the groups

The groups are listed under the key `groups`, in their rendering order. In the index below, three groups are declared, one for each step of the assignment of the members:

```yaml
groups:
  - id: talks
    heading: Talks
    where: {kind: [keynote, talk]}
    sort: [kind, date]
    show: [description]
  - id: parts
    heading: Parts
    mode: sequence
    sequence:
      - "[Motivation](module/motivation.md)"
      - "[Model](module/model.md)"
  - id: "*"
    heading: Other notes
    show: [description, status]
```

Each group admits the keys below, and only its identifier `id` is required:

| Key | Value |
| --- | --- |
| `id` | the identifier of the group; `*` names the catch-all group |
| `heading` | the heading rendered above the group; a group without heading stands under the heading of the group before it, and must share its mode |
| `description` | one sentence rendered under the heading |
| `where` | a mapping from a key of the members to one value or a list of values; a key holding a list matches when the list holds an admitted value |
| `members` | a list of links to members |
| `mode` | `registry` or `sequence`; the default comes from the type of the index |
| `sort` | one sort key, or a list of sort keys |
| `order` | the list of values of the first sort key, in their order |
| `sequence` | a list of links to members, in their order |
| `nest` | the key of the members naming the parent of each member, as a dotted path |
| `show` | the keys displayed after each entry: the key of a field (e.g. `description`, `status`), any other key of the members, or a field path into a key (e.g. `authors[*].name`) |

A group names keys of the members under `show`, `sort`, `where`, `order` and `nest`. The sort names `title` and `file` are the exceptions. Fields are bound to keys in the configuration, under `indexes.field_keys`, as stated in the [configuration guide](configuration.md). The keys bound to the displayed fields take the display of their field:

- the key bound to `description` follows the title after a colon;
- the keys bound to `status` and `blocked_by` stand in parentheses;
- each clause of the key bound to `details` forms a nested item under the entry.

Any other key stands in parentheses when it holds a scalar or a list of scalars. The values held below a key are displayed by a [field path](../specification/field-paths.md): for a member whose key `authors` lists mappings, the names are displayed by `authors[*].name`, separated by commas. A key of the member prevails over the path of the same text. A value written as one link to a file, such as `superseded_by`, names the file from the repository root, as every frontmatter link does, so its path is written in the region relative to the index. Among the sort keys, the key bound to `date` sorts by date, as stated in the next section.

## Assign the members

The members of an index are the files of its folder whose type is admitted in the configuration under `indexes.members`, and the indexes of its subfolders. By default, an index lists its Markdown notes and its YAML records, as stated in the [configuration guide](configuration.md). Each member of the folder belongs to one group. The members are assigned by the generator in three steps, and an earlier step prevails over a later one:

1. A group holds the files listed in its `members`. A group whose only membership key is `sequence` holds the files listed in that sequence, whatever its mode. A file named by two groups belongs to the first.
2. A member held by no list belongs to the first group with a filter `where` matching that member.
3. Any other member belongs to the catch-all group `*`, if that group is declared by the index. Otherwise, the member is reported.

A filter suits a grouping by a property of the members: a new member joins its group without any edit of the index. An explicit list suits a grouping that follows no property.

## Order a group

The mode of a group selects its source of order. A **registry** sorts its members by the keys under `sort`:

- `title`, the default, sorts by the title of each member, else by its file stem, or by the name of its folder for a child index;
- `file` sorts by the path;
- the key bound to the field `date`, `date` by default, sorts by date. A member without that key takes the ISO date opening its file name, and the members without a date follow;
- any other key sorts by the value of that key, and the members without a value follow. The numbers, as YAML reads them, come first and compare by value. The other values follow and compare as text, so `day: 2` precedes `day: 10`, and both precede `day: late`. A quoted number, such as `day: "10"`, is text.

The ties of each key of `sort` are broken by the next key. The remaining ties are broken by the title, then by the path.

A categorical key sorts in the order of its declared values: the enumeration of the key in the metadata schema named by `indexes.metadata_schema`, as shown in the [configuration guide](configuration.md). That order can be overridden, for the first sort key, by the key `order` of a group:

```yaml
groups:
  - id: "*"
    sort: kind
    order: [talk, keynote]
```

A value omitted by the `order` does not block the index. The members holding it follow the ranked values, sorted as by any other key. Each of them is reported as a warning by the check command. A value outside the declared values of its key remains a violation.

A **sequence** follows the build manifest of its folder when the configuration declares a manifest for that folder, and the `sequence` of the group otherwise. The members absent from that list follow it, in the order of the sort keys, and each of them is reported as a warning.

## Nest the members

To place each member beneath its parent within the group, declare the key `nest`. The value of `nest` names a key of the members, whose value designates the parent: a file stem, an identifier, a logical target holding an identifier alone, such as `{id: pastry-cooks}`, or a link. A logical target that names a repository or a unit designates no member. The identifier of a member is the one resolved by the check of the targets: the field declared by `x-identifier` in its schema, when the section `targets` is declared, else the key bound to the field `id`, as stated in the [targets guide](targets.md). When the key named by `nest` holds a list, the parent is designated by the first value of that list naming a member of the group. The entries of the children are indented beneath the entry of their parent. Two kinds of member stand at the first level:

- a member whose key names no parent;
- a member whose parent lies outside the group.

A cycle of parents, such as `a` naming `b` and `b` naming `a`, leaves some members without a chain of parents to the first level. These members belong to the cycle or stand beneath it. Each of them is reported as `nest-cycle` by the check command. To place them, the generator takes them in the order of the group: each member not yet placed stands at the first level, and its descendants nest beneath it. Therefore, the first member of a cycle, in the order of the group, stands at the first level, and the other members of the cycle nest beneath it.

## Declare dependencies and distinctions

The specification of a collection is completed by three further keys:

- The dependencies of the index outside its folder are listed under the index key `external`. Each entry states the file under `target` and its use under `for`. When a target is a web address, such as a permanent link into another repository, its existence is not checked by Anagraphe.
- A distinction between two members is stated under the index key `context_relations`, as a mapping `{source, relation, target, for}`. The admitted relations are enumerated in the metadata schema, under `properties.context_relations.items.properties.relation`; without that enumeration, every relation is admitted.
- To link an archived note to the note replacing it, declare the field `superseded_by` in the archived note. A note declaring this field must hold a status declared under `indexes.archived_statuses`, as shown in the [configuration guide](configuration.md). This check covers every member of an index holding the region of groups, including a member held by no group.

One dependency and one distinction are declared by the entries below:

```yaml
external:
  - target: "[Kernel methods](foundations/kernel-methods.md)"
    for: the kernel used by the model of this module
context_relations:
  - source: "[Rate model](module/rate-model.md)"
    relation: contrasts
    target: "[Spiking model](module/spiking-model.md)"
    for: the time scale of the response
```

## List files that are not notes

A file of the folder that cannot declare its own entry fields, such as a PDF or a figure, can be listed under the index key `files`. Each entry must declare the `file`, relative to the folder, and its `title`. An entry may also declare a `group`, and a description under the key bound to the field `description`. A file declared under `files` takes this entry, and is not listed a second time as a member. An entry without `group` belongs to the group `*`. The entries of a group follow its members, in the order of their titles:

```yaml
files:
  - file: results/summary.csv
    title: Summary of the results
    description: records the largest errors of each run
    group: data
```

## Read the reported issues

Each issue of a specification is reported by the check command as a violation, unless marked as a warning in the table. A retired key is reported under every index, and the other issues only under an index holding the region of groups:

| Issue | Cause |
| --- | --- |
| `invalid-link` | a link of `members`, `sequence`, `external` or `superseded_by` names no file |
| `invalid-link` | a link of `members`, or of a sequence holding the members of its group, names a file absent from the members of the index |
| `invalid-link` | the value of `superseded_by` is not a link |
| `duplicate-member` | two groups, or one group twice, name the same file |
| `unknown-filter-key` | a filter names a key absent from every member |
| `undeclared-value` | a value of a filter or of an `order` lies outside the declared values of its key |
| `undeclared-value` | a member holds, under a categorical sort key of its group, a value outside the declared values of that key |
| `unranked-value` | a member holds, under the first sort key of its group, a value omitted by the `order` of the group but admitted by the vocabulary (warning) |
| `unarchived-superseded` | a note declares `superseded_by`, and its status is absent or not declared under `archived_statuses` |
| `ignored-order` | a `sequence` is declared by a registry group |
| `ignored-order` | the first sort key of a group declaring `order` is `title`, `file` or the key bound to the field `date` |
| `ignored-order` | a build manifest overrides the `sequence` of a group; the message asks to move its links under `members` when they define the members, else to remove it |
| `ignored-order` | a build manifest names a member of a registry group |
| `ignored-order` | a `sequence` names a file outside its group |
| `missing-sequence` | a sequence group lacks both a `sequence` and a build manifest |
| `nest-cycle` | a cycle of the parents named through `nest` separates the member from the first level |
| `invalid-external` | `external` names a member of the index |
| `invalid-context-relation` | a relation of `context_relations` lies outside the enumeration of the metadata schema, or names a file absent from the members |
| `malformed-groups` | a key of a slot is malformed (e.g. an unknown key, a duplicate id, both `members` and `where`), whether or not the index holds a generated region |
| `malformed-groups` | a text, such as a heading or a title, is a list or a mapping; or `show` or `sort` is neither a name nor a list of names |
| `malformed-groups` | no member of a group holds one of its sort keys |
| `malformed-groups` | a group declares the retired key `strategy` or the retired mode `construction`, or names a retired member key (`group`, `cites`) in `show` |
| `malformed-groups` | a name in `show` opens a bracket and is not a field path |
| `mixed-modes` | two groups of different modes stand under one heading |
| `unplaced-member` | a member that declares a description belongs to no group; when the configuration removes the field `description`, every member that belongs to no group is reported |
| `unmigrated-member` | a member lacking a description belongs to no group (warning) |
| `unsequenced-member` | a member of a group is not listed by the sequence of that group (warning) |
| `retired-key` | a member or the index declares a retired key (`group`, `cites`, the index keys `sequence` and `goal`), and the message names its replacement |
| `migration-key` | a retired key lies inside a migration class declared by the configuration (warning) |
| `unreadable-metadata` | the metadata of the index or of a member cannot be parsed, such as a frontmatter that is not valid YAML or never closes; the fields of the file are left unchecked, and an index so reported keeps its regions as written |

The issues below are also reported by the command. These issues concern the regions of an index, its type, its listed files and the keys of their fields. A listed file without metadata, such as a PDF, raises none of the issues of a listed file:

| Issue | Cause |
| --- | --- |
| `stale-block` | a generated region differs from its rendering, which can be restored by `anagraphe indexes write` |
| `malformed-block` | a marker of a generated region is malformed |
| `ungenerated-index` | an index of a generated area, or an index created since the last commit, holds no region of groups |
| `index-type` | the index declares a type that is not loaded, or a type other than the type fixed by its location |
| `index-schema` | the metadata of the index breaks the schema of its type, reported at the key in error; the built-in type `plain` checks no metadata |
| `undeclared-index-key` | under `closed_metadata`, the index holds a key that is not common to every index, and that is declared neither by the schema of its type nor by the metadata schema; reported at that key |
| `unordered-keys` | under `ordered_metadata`, the keys of a frontmatter stand out of the order of the metadata schema; every file with a frontmatter is checked, whether or not it is listed by an index |
| `index-prose` | the index holds a unit other than its slots, its title, its control block and its embedded views (warning) |
| `unknown-file` | an entry of `files` names no file of the folder |
| `missing-alias` | a listed file declares no title |
| `title-mismatch` | the H1 heading of a listed note differs from its title |
| `index-location` | the field `index` of a listed file names an index other than the index listing the file |
| `missing-description` | a group displays the key bound to the field `description`, and a listed member declares none (warning) |
| `unknown-task` | the field `blocked_by` names no declared task |
| `finished-blocker` | the field `blocked_by` names a closed task (warning) |
| `undeclared-field-key` | a key bound to a field, the default keys included, is absent from the top-level properties of the metadata schema; reported at the schema (warning) |

On a retired construction of an index-type schema, such as `x-default-mode: construction`, the command stops with a configuration error. Each retired construction is listed with its replacement in [ADR 0002](../adr/0002-collection-owned-order.md).
