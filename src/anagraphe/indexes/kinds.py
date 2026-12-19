"""The kinds of issue that the indexes report, each with its description and default level.

The catalogue lists every kind that :mod:`anagraphe.indexes` can report, whether or not a run
reports it, so that a findings log declares the rules that the section evaluates. A new kind of
issue joins the catalogue; the tests compare the catalogue with the kinds written in the sources.
"""

from __future__ import annotations

from anagraphe_read._core.issues import IssueKind

#: The kind of a file whose metadata cannot be parsed, whose fields are therefore left unchecked.
UNREADABLE_METADATA = "unreadable-metadata"

KINDS: tuple[IssueKind, ...] = (
    IssueKind("stale-block", "A generated region differs from its rendering."),
    IssueKind("unreadable-metadata", "The metadata of a file cannot be parsed."),
    IssueKind("ungenerated-index", "An index that must be generated holds no region of groups."),
    IssueKind("index-type", "An index declares an unknown or invalid index type."),
    IssueKind("index-schema", "The metadata of an index breaks the schema of its type."),
    IssueKind(
        "undeclared-index-key",
        "An index holds a key that neither its type nor the metadata schema declares.",
    ),
    IssueKind(
        "unordered-keys",
        "The keys of a frontmatter stand out of the order of the metadata schema.",
    ),
    IssueKind("malformed-block", "A marker of a generated region is malformed."),
    IssueKind("malformed-groups", "The declaration of the groups of an index is malformed."),
    IssueKind("index-prose", "An index holds prose outside its slots.", blocking=False),
    IssueKind("retired-key", "A file declares a retired key."),
    IssueKind(
        "migration-key",
        "A file declares a retired key tolerated by a declared migration class.",
        blocking=False,
    ),
    IssueKind(
        "unmigrated-member",
        "A member declares no entry field, so no group lists it yet.",
        blocking=False,
    ),
    IssueKind("unplaced-member", "No group of its index holds a member."),
    IssueKind("unknown-file", "The key files of an index names no file of its folder."),
    IssueKind("mixed-modes", "A group stands under the heading of a group of another mode."),
    IssueKind("nest-cycle", "A member closes a cycle of the nesting key of its group."),
    IssueKind("ignored-order", "An order declared for a group is ignored."),
    IssueKind("undeclared-value", "A value lies outside the declared values of its key."),
    IssueKind(
        "unranked-value",
        "A member holds a value that the order of its group does not rank.",
        blocking=False,
    ),
    IssueKind("missing-sequence", "A sequence group has neither a sequence nor a build manifest."),
    IssueKind("invalid-link", "A link declared in the metadata names no file, or is malformed."),
    IssueKind(
        "unsequenced-member", "The sequence of its group does not list a member.", blocking=False
    ),
    IssueKind("invalid-context-relation", "A context relation is malformed or undeclared."),
    IssueKind("invalid-external", "The key external names a member of the collection."),
    IssueKind("unarchived-superseded", "A file declares superseded_by without an archived status."),
    IssueKind("missing-alias", "A listed file declares no title."),
    IssueKind("title-mismatch", "The heading of a note differs from its title."),
    IssueKind("index-location", "The field index of a file names another index than its own."),
    IssueKind(
        "missing-description",
        "A group displays a description that a member does not declare.",
        blocking=False,
    ),
    IssueKind("unknown-task", "The field blocked_by names no declared task."),
    IssueKind("finished-blocker", "The field blocked_by names a closed task.", blocking=False),
    IssueKind(
        "undeclared-field-key",
        "The metadata schema declares no key bound to a field of the index protocol.",
        blocking=False,
    ),
    IssueKind("duplicate-member", "Groups name one member twice."),
    IssueKind("unknown-filter-key", "A filter of a group names a key that no member declares."),
)
