"""Rules 1, 2, 4, 6 and 8: the structure of the knowledge base."""

import re
from pathlib import Path
from typing import Any

import yaml

from repoways.doccheck.common import Context
from repoways.markdown import headings

KNOWLEDGE_CAP = 20_480
AGENTS_CAP = 12_288
YEAR = re.compile(r"\b(19|20)\d{2}\b")
ENTRY = re.compile(r"^\* \[[^\]]+\]\(([^)\s]+)\) - \S")
REQUIRED = ("architecture", "tech-stack", "open-questions", "use-cases")


def parse_frontmatter(text: str) -> tuple[bool, Any, str | None]:
    """Return whether the text opens with frontmatter, the parsed data and a problem."""
    if not text.startswith("---\n"):
        return False, None, None
    end = text.find("\n---\n", 3)
    if end < 0 and text.endswith("\n---"):
        end = len(text) - 4
    if end < 0:
        return True, None, "frontmatter is not closed"
    try:
        return True, yaml.safe_load(text[4:end]), None
    except yaml.YAMLError:
        return True, None, "frontmatter is not valid YAML"


def _concept(ctx: Context, path: Path, text: str) -> list[str]:
    present, data, problem = parse_frontmatter(text)
    if not present:
        return [ctx.fail(1, path, "a concept opens with frontmatter")]
    if problem:
        return [ctx.fail(1, path, problem)]
    if not isinstance(data, dict):
        return [ctx.fail(1, path, "frontmatter is not a mapping")]
    errors = [
        ctx.fail(1, path, f"{key} must be a non-empty string")
        for key in ("type", "title", "description")
        if not isinstance(data.get(key), str) or not data[key].strip()
    ]
    if isinstance(data.get("description"), str) and "\n" in data["description"].strip():
        errors.append(ctx.fail(1, path, "description must be one line"))
    tags = data.get("tags")
    if "tags" in data and not (isinstance(tags, list) and all(isinstance(t, str) for t in tags)):
        errors.append(ctx.fail(1, path, "tags must be a list of strings"))
    if "timestamp" in data:
        errors.append(ctx.fail(1, path, "timestamp is not allowed; Git holds dates"))
    return errors


def _index_frontmatter(ctx: Context, path: Path, text: str) -> list[str]:
    present, data, problem = parse_frontmatter(text)
    if path.parent != ctx.knowledge:
        return [ctx.fail(1, path, "an index has no frontmatter")] if present else []
    if problem:
        return [ctx.fail(1, path, problem)]
    if not present or data != {"okf_version": "0.2"}:
        return [ctx.fail(1, path, 'the root index has only okf_version: "0.2"')]
    return []


def _frontmatter_rule(ctx: Context) -> list[str]:
    errors = []
    for path in ctx.markdown_files(ctx.knowledge):
        text = path.read_text(encoding="utf-8")
        if path.name == "log.md":
            errors.append(ctx.fail(1, path, "log.md is not allowed"))
        elif path.name == "index.md":
            errors += _index_frontmatter(ctx, path, text)
        else:
            errors += _concept(ctx, path, text)
    return errors


def _directory_index(ctx: Context, directory: Path) -> list[str]:
    index = directory / "index.md"
    if not index.is_file():
        return [ctx.fail(2, directory, "the directory has no index.md")]
    errors, listed = [], set()
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.startswith("* ["):
            continue
        entry = ENTRY.match(line)
        if not entry:
            errors.append(
                ctx.fail(2, index, f"entry is not `* [Title](file.md) - description`: {line}")
            )
            continue
        listed.add(entry.group(1))
        if not (directory / entry.group(1)).exists():
            errors.append(ctx.fail(2, index, f"entry does not resolve: {entry.group(1)}"))
    expected = {p.name for p in directory.glob("*.md") if p.name not in ("index.md", "log.md")}
    expected |= {f"{p.name}/index.md" for p in directory.iterdir() if p.is_dir()}
    errors += [ctx.fail(2, index, f"{name} is not listed") for name in sorted(expected - listed)]
    return errors


def _index_rule(ctx: Context) -> list[str]:
    if not ctx.knowledge.is_dir():
        return []
    directories = [ctx.knowledge, *sorted(p for p in ctx.knowledge.rglob("*") if p.is_dir())]
    return [error for d in directories for error in _directory_index(ctx, d)]


def _size_rule(ctx: Context) -> list[str]:
    files = sorted(ctx.knowledge.rglob("*")) if ctx.knowledge.is_dir() else []
    errors = [
        ctx.fail(4, p, f"larger than {KNOWLEDGE_CAP} bytes")
        for p in files
        if p.is_file() and p.stat().st_size > KNOWLEDGE_CAP
    ]
    agents = ctx.root / "AGENTS.md"
    if agents.is_file() and agents.stat().st_size > AGENTS_CAP:
        errors.append(ctx.fail(4, agents, f"larger than {AGENTS_CAP} bytes"))
    return errors


def _year_rule(ctx: Context) -> list[str]:
    return [
        ctx.fail(6, path, f"heading contains a year: {heading}")
        for path in ctx.markdown_files(ctx.knowledge)
        for _, heading in headings(path.read_text(encoding="utf-8"))
        if YEAR.search(heading)
    ]


def _required_rule(ctx: Context) -> list[str]:
    names = list(REQUIRED)
    if ctx.dist_files():
        names.append("platforms")
    return [
        ctx.fail(8, ctx.knowledge / name, "the required concept does not exist")
        for name in names
        if not ((ctx.knowledge / f"{name}.md").is_file() or (ctx.knowledge / name).is_dir())
    ]


def check(ctx: Context) -> list[str]:
    """Return the failures of rules 1, 2, 4, 6 and 8."""
    return (
        _frontmatter_rule(ctx)
        + _index_rule(ctx)
        + _size_rule(ctx)
        + _year_rule(ctx)
        + _required_rule(ctx)
    )
