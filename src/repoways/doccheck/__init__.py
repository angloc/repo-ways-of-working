"""Documentation check: the mechanical rules of the documentation policy.

The module hides the list of rules and the way that each rule reads the repository. A caller
passes the repository root, the `dist/` directory and the version, and receives the failures,
each starting with `rule N:`. Rules that need judgement stay with the reviewer.

Architecture: docs/knowledge/architecture.md#doccheck
"""

from pathlib import Path

from repoways.doccheck import (
    audience,
    content,
    decisions,
    dist,
    knowledge,
    links,
    plan,
    policy,
    usecases,
)
from repoways.doccheck.common import Context

RULE_MODULES = (knowledge, links, plan, decisions, dist, policy, audience, usecases, content)


def check(root: Path, dist: Path, version: str) -> list[str]:
    """Return the failures of the documentation rules, ordered by rule number."""
    context = Context(root.resolve(), dist.resolve(), version)
    errors = [error for module in RULE_MODULES for error in module.check(context)]
    return sorted(errors, key=lambda e: int(e.split(":", 1)[0].removeprefix("rule ")))
