"""Release tag validation: the tag format, and agreement of the tag with the edition.

The edition is the first line of the policy file of the skill. The tag, without the leading
`v` and without a release-candidate suffix, must equal the edition.

Architecture: docs/knowledge/architecture.md#tagcheck
"""

import re
from pathlib import Path

TAG_PATTERN = re.compile(r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-rc\.[1-9][0-9]*)?$")
EDITION_PATTERN = re.compile(r"^Way-of-working edition: (\S+)$")


def edition_of(policy_file: Path) -> str | None:
    """Return the edition on the first line of the policy file, or None."""
    lines = policy_file.read_text(encoding="utf-8").splitlines()
    match = EDITION_PATTERN.match(lines[0]) if lines else None
    return match.group(1) if match else None


def check(tag: str, policy_file: Path) -> list[str]:
    """Return the problems of the tag: an empty list means the tag is valid."""
    if not TAG_PATTERN.match(tag):
        return [f"tag {tag!r} does not match the format vMAJOR.MINOR.PATCH[-rc.N]"]
    edition = edition_of(policy_file)
    if edition is None:
        return [f"{policy_file} has no edition line as its first line"]
    version = tag.removeprefix("v").split("-rc.")[0]
    if version != edition:
        return [f"tag {tag} does not match edition {edition} of {policy_file}"]
    return []
