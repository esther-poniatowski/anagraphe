"""Write the issues of a check as a log of the findings profile of Elenchos, a subset of SARIF 2.1.0.

The log holds one run of the driver ``anagraphe``, whose driver lists every kind of every section
as the rule ``<section>/<kind>``, whether or not the run reports it. Each result names its rule,
its level and its message, the file as a physical location relative to ``SRCROOT``, and one logical
location ``path:<file>#<locus>``. The physical location holds the line of an issue that has one,
and no region for an issue of the whole file or of a key of the metadata. The gate builds the identity of
each result and writes its suppressions; a producer writes neither.

A file of the tree that a section cannot parse yields a result of the rule ``target/<reason>``,
which the profile reserves for a target left unanalyzed, and the other files keep their results.
Two sections that report one file for one reason yield one result.

The run holds one invocation, which states whether the analysis ran to its end. A run that stopped,
such as on an invalid schema or record registry, declares a failed invocation with one notification
of level ``error`` stating why. A run whose analysis never began, such as a run with an invalid
configuration, omits ``results``. The writer of ``elenchos_profile`` builds the log in the canonical
form of the profile.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

import elenchos_profile as profile
from anagraphe_read._core.issues import Issue, IssueKind

TOOL_NAME = "anagraphe"

TARGET_NAMESPACE = "target"
"""The leading component that the profile reserves for the rules of a target left unanalyzed."""

_LEVELS: dict[str, Literal["error", "warning", "note"]] = {
    "error": "error",
    "warning": "warning",
    "note": "note",
}
"""The level of the profile for each level that an issue or a kind of Anagraphe states."""


@dataclass(frozen=True)
class Section:
    """The issues reported by one section of the configuration, and every kind it can report."""

    name: str
    kinds: tuple[IssueKind, ...]
    issues: tuple[Issue, ...] = ()
    #: The reason of each kind that reports a file of the tree left unanalyzed, whose rule is then
    #: ``target/<reason>``.
    targets: Mapping[str, str] = field(default_factory=dict)

    def rule_id(self, kind: str) -> str:
        """Return the identifier of the rule of a kind.

        The identifier is ``target/<reason>`` for a kind that reports a file left unanalyzed, and
        ``<section>/<kind>`` for any other kind.

        Examples
        --------
        >>> Section("references", ()).rule_id("broken")
        'references/broken'
        >>> Section("bindings", (), targets={"unreadable-binding-source": "unreadable-source"}).rule_id(
        ...     "unreadable-binding-source"
        ... )
        'target/unreadable-source'
        """
        if kind in self.targets:
            return f"{TARGET_NAMESPACE}/{self.targets[kind]}"
        return f"{self.name}/{kind}"


def _finding(section: Section, issue: Issue) -> profile.Finding:
    """Return the finding of the profile for one issue of a section."""
    return profile.Finding(
        rule_id=section.rule_id(issue.kind),
        message=issue.detail,
        resource=f"path:{issue.rel}",
        locus=issue.locus,
        region=None if issue.line is None else profile.Region(issue.line),
        level=_LEVELS[issue.level],
        discriminator=issue.discriminator,
    )


def sarif_log(
    sections: Sequence[Section],
    version: str,
    stopped: str | None = None,
    began: bool = True,
) -> dict[str, Any]:
    """Return the log of one run of anagraphe of ``version``, with one result per issue.

    ``sections`` lists every section that the command can check, so that the driver declares all
    their rules, including the sections that the run did not reach. A rule ``target/<reason>``
    shared by two sections is declared once, with the description of the first section, and a file
    left unanalyzed for one reason by two sections yields the result of the first section. ``stopped`` states why the run
    is incomplete, and is ``None`` for a complete run. ``began`` is false when the analysis never
    began, and the run then omits ``results``. The log takes the canonical form of the profile,
    which ``elenchos_profile.log_text`` writes as text.

    Raises
    ------
    ValueError
        When an issue holds a kind that the catalogue of its section does not list, since its rule
        would then be absent from the driver, or when a run that never began states no reason.
    """
    rules: dict[str, profile.Rule] = {}
    for section in sections:
        for kind in section.kinds:
            rule_id = section.rule_id(kind.kind)
            rules.setdefault(rule_id, profile.Rule(rule_id, kind.description, _LEVELS[kind.level]))
    tool = profile.Tool(name=TOOL_NAME, version=version, rules=list(rules.values()))
    outcome: profile.Complete | profile.Incomplete = (
        profile.Complete()
        if stopped is None and began
        else profile.Incomplete([] if stopped is None else [stopped], begun=began)
    )
    findings: list[profile.Finding] = []
    unanalyzed: set[tuple[str, str, str, str]] = set()
    for section in sections if began else ():
        for issue in section.issues:
            finding = _finding(section, issue)
            if issue.kind in section.targets:
                identity = (finding.rule_id, finding.resource, finding.locus, finding.discriminator)
                if identity in unanalyzed:
                    continue
                unanalyzed.add(identity)
            findings.append(finding)
    return profile.build_log(tool, findings, outcome)
