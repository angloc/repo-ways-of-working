"""Rules 8 and 15: the declared content types, and the elements that the types require."""

import re
from collections.abc import Iterable
from dataclasses import dataclass

from repoways.doccheck.common import Context

CONTENT_LINE = re.compile(r"^Content:[ \t]*(.*)$", re.MULTILINE)
LANGUAGE = re.compile(r"^code:([a-z]+)$")


@dataclass(frozen=True)
class Elements:
    """The elements that one content type adds. A path in `allowed` may come later."""

    policy: tuple[str, ...] = ()
    concepts: tuple[str, ...] = ()
    paths: tuple[str, ...] = ()
    allowed: tuple[str, ...] = ()


BASE = Elements(
    policy=("bash", "ci", "content", "docs", "knowledge", "pull-request"),
    concepts=("open-questions",),
)
CODE_CONCEPTS = ("architecture", "tech-stack")
TYPES = {
    "product": Elements(concepts=("use-cases",), allowed=("docs/user",)),
    "release": Elements(
        policy=("release",), concepts=("platforms",), paths=(".github/workflows/release.yml",)
    ),
    "install": Elements(allowed=("docs/installer",)),
    "skill": Elements(policy=("skills",), paths=("skills",)),
    "pages": Elements(policy=("web",)),
    "analysis": Elements(policy=("rap",)),
    "experiment": Elements(policy=("research",)),
}
NEEDS = {"install": "product", "experiment": "analysis"}


def _elements(name: str) -> Elements | None:
    language = LANGUAGE.match(name)
    if language:
        return Elements(policy=(language.group(1),), concepts=CODE_CONCEPTS)
    return TYPES.get(name)


def _declared(ctx: Context) -> tuple[list[str], list[str]]:
    """Return the declared content types and the problems of the line that declares the types."""
    agents = ctx.root / "AGENTS.md"
    text = agents.read_text(encoding="utf-8") if agents.is_file() else ""
    lines = CONTENT_LINE.findall(text)
    if len(lines) != 1:
        return [], [ctx.fail(15, agents, "has one line `Content: <types>` or `Content: none`")]
    if lines[0].strip() == "none":
        return [], []
    names = [name.strip() for name in lines[0].split(",")]
    problems = [f"unknown content type: {name!r}" for name in names if _elements(name) is None]
    problems += [f"{n} is declared twice" for n in sorted({n for n in names if names.count(n) > 1})]
    problems += [
        f"{name} needs {other}"
        for name, other in NEEDS.items()
        if name in names and other not in names
    ]
    return names, [ctx.fail(15, agents, problem) for problem in problems]


def _compare(
    ctx: Context, rule: int, required: set[str], allowed: set[str], present: Iterable[str]
) -> list[str]:
    found = set(present)
    return [
        ctx.fail(rule, ctx.root / path, "a declared content type or the base set requires this")
        for path in sorted(required - found)
    ] + [
        ctx.fail(rule, ctx.root / path, "no declared content type requires this")
        for path in sorted(found - required - allowed)
    ]


def check(ctx: Context) -> list[str]:
    """Return the failures of rules 8 and 15."""
    names, problems = _declared(ctx)
    if problems:
        return problems
    active = [BASE, *(found for name in names if (found := _elements(name)))]
    known_concepts = {c for e in (BASE, *TYPES.values()) for c in e.concepts} | set(CODE_CONCEPTS)
    known_paths = {p for e in TYPES.values() for p in e.paths + e.allowed}
    concepts = {c for e in active for c in e.concepts}
    present_concepts = {
        c
        for c in known_concepts
        if (ctx.knowledge / f"{c}.md").is_file() or (ctx.knowledge / c).is_dir()
    }
    return (
        _compare(
            ctx,
            8,
            {f"docs/knowledge/{c}" for c in concepts},
            set(),
            {f"docs/knowledge/{c}" for c in present_concepts},
        )
        + _compare(
            ctx,
            15,
            {f"policy/{name}.md" for e in active for name in e.policy},
            set(),
            {f"policy/{p.name}" for p in (ctx.root / "policy").glob("*.md")},
        )
        + _compare(
            ctx,
            15,
            {p for e in active for p in e.paths},
            {p for e in active for p in e.allowed},
            {p for p in known_paths if (ctx.root / p).exists()},
        )
    )
