"""Skill content checks that the Agent Skills validator does not make.

The checks are mechanical: size caps (SKILL.md at most 500 lines and 20,480 bytes, each
reference file at most 20,480 bytes), paths in SKILL.md that must exist, and GitHub Actions
in template files, which carry the placeholders `@<sha> # <tag>` and never a release.

Architecture: docs/knowledge/architecture.md#skilllint
"""

import re
from pathlib import Path

MAX_SKILL_LINES = 500
MAX_BYTES = 20_480
PATH_REFERENCE = re.compile(r"`((?:references|assets)/[^`<>*\s]+)`")
USES_LINE = re.compile(r"^\s*-?\s*uses:\s*(\S+)")
PLACEHOLDER_USE = re.compile(r"uses:\s*[^@\s]+@<sha> # <tag>$")


def _skill_md(skill: Path) -> list[str]:
    path = skill / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    errors = []
    if text.count("\n") > MAX_SKILL_LINES:
        errors.append(f"{path}: more than {MAX_SKILL_LINES} lines")
    if len(text.encode("utf-8")) > MAX_BYTES:
        errors.append(f"{path}: more than {MAX_BYTES} bytes")
    for reference in sorted(set(PATH_REFERENCE.findall(text))):
        if not (skill / reference).exists():
            errors.append(f"{path}: `{reference}` does not exist")
    return errors


def _references(skill: Path) -> list[str]:
    return [
        f"{path}: more than {MAX_BYTES} bytes"
        for path in sorted((skill / "references").rglob("*"))
        if path.is_file() and path.stat().st_size > MAX_BYTES
    ]


def _action_pins(skill: Path) -> list[str]:
    errors = []
    for path in sorted((skill / "assets").rglob("*.y*ml")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if USES_LINE.match(line) and not PLACEHOLDER_USE.search(line):
                errors.append(f"{path}:{number}: write the action as `<action>@<sha> # <tag>`")
    return errors


def check(skills_dir: Path) -> list[str]:
    """Return the problems of every skill under the directory."""
    errors: list[str] = []
    for skill in sorted(p for p in skills_dir.iterdir() if (p / "SKILL.md").is_file()):
        errors += _skill_md(skill) + _references(skill) + _action_pins(skill)
    return errors
