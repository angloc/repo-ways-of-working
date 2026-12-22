"""Skill packaging: one reproducible zip for each skill under `skills/`.

The package hides the zip layout and the rewrites that make a skill self-contained: the version
in `metadata.version` and in the edition line, and a copy of every human document that the
skill links to, with the links rewritten to the copies. The same inputs give the same bytes.

Architecture: docs/knowledge/architecture.md#packaging
"""

import os
import re
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import yaml

from repoways.markdown import links

EDITION_LINE = re.compile(r"\AWay-of-working edition: \S+(?=\n)")
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
COPIED_DOCS_ROOT = "docs"


class PackagingError(Exception):
    """The skills cannot be packaged."""


def _with_version(skill_md: str, version: str, source: Path) -> str:
    head, separator, rest = skill_md.removeprefix("---\n").partition("\n---\n")
    if not skill_md.startswith("---\n") or not separator:
        raise PackagingError(f"{source}: no frontmatter")
    data = yaml.safe_load(head)
    metadata = data.get("metadata") or {}
    if "version" in metadata:
        raise PackagingError(f"{source}: the source must not carry metadata.version")
    data["metadata"] = {**metadata, "version": version}
    dumped = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10**6)
    return f"---\n{dumped}---\n{rest}"


def _local_target(source_file: Path, href: str) -> Path | None:
    """Return the file that a relative link names, or None for a link that is not a file link."""
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    return Path(os.path.normpath(source_file.parent / parsed.path))


def _document(repo_root: Path, source_file: Path, target: Path) -> Path:
    """Check that a link target outside the skill is a document under docs/, and return it."""
    if not target.is_relative_to(repo_root / COPIED_DOCS_ROOT) or target.suffix != ".md":
        raise PackagingError(
            f"{source_file}: link to {target.name} is not a Markdown document under docs/"
        )
    if not target.is_file():
        raise PackagingError(f"{source_file}: linked document {target.name} does not exist")
    return target


def _copy_documents(repo_root: Path, skill: Path, files: dict[str, bytes]) -> None:
    """Copy each linked document, and each document that a copy links to, into references/."""
    pending = [
        (skill / name, files[name].decode("utf-8"))
        for name in sorted(files)
        if name.endswith(".md")
    ]
    copied: set[Path] = set()
    while pending:
        source_file, text = pending.pop()
        for href in dict.fromkeys(links(text)):
            target = _local_target(source_file, href)
            if target is None or target.is_relative_to(skill):
                continue
            document = _document(repo_root, source_file, target)
            if document not in copied:
                copied.add(document)
                relative = document.relative_to(repo_root).as_posix()
                files[f"references/{relative}"] = document.read_bytes()
                pending.append((document, document.read_text(encoding="utf-8")))


def _rewrite_links(repo_root: Path, skill: Path, files: dict[str, bytes]) -> None:
    for name in sorted(files):
        if not name.endswith(".md") or name.startswith("references/docs/"):
            continue
        text = files[name].decode("utf-8")
        source_file = skill / name
        for href in dict.fromkeys(links(text)):
            target = _local_target(source_file, href)
            if target is None or target.is_relative_to(skill):
                continue
            copy = (
                skill
                / "references"
                / _document(repo_root, source_file, target).relative_to(repo_root)
            )
            new = Path(os.path.relpath(copy, source_file.parent)).as_posix()
            fragment = urlparse(href).fragment
            text = text.replace(f"]({href})", f"]({new}#{fragment})" if fragment else f"]({new})")
        files[name] = text.encode("utf-8")


def _skill_files(skill: Path) -> dict[str, bytes]:
    return {
        p.relative_to(skill).as_posix(): p.read_bytes()
        for p in sorted(skill.rglob("*"))
        if p.is_file()
    }


def _package(repo_root: Path, skill: Path, version: str, out_dir: Path) -> Path:
    files = _skill_files(skill)
    _copy_documents(repo_root, skill, files)
    _rewrite_links(repo_root, skill, files)
    files["SKILL.md"] = _with_version(
        files["SKILL.md"].decode("utf-8"), version, skill / "SKILL.md"
    ).encode("utf-8")
    for name, content in files.items():
        if name.startswith("references/") and name.endswith(".md"):
            text = content.decode("utf-8")
            files[name] = EDITION_LINE.sub(f"Way-of-working edition: {version}", text).encode(
                "utf-8"
            )
    target = out_dir / f"{skill.name}_{version}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{skill.name}/{name}", FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[name])
    return target


def build_all(repo_root: Path, version: str, out_dir: Path) -> list[Path]:
    """Write `dist/<name>_<version>.zip` for each skill under `skills/` and return the paths."""
    repo_root = Path(os.path.normpath(repo_root.resolve()))
    out_dir.mkdir(parents=True, exist_ok=True)
    skills = sorted(p for p in (repo_root / "skills").iterdir() if (p / "SKILL.md").is_file())
    return [_package(repo_root, skill, version, out_dir) for skill in skills]
