"""Rules 10, 13 and 14: the installed policy, the edition line and the repository controls."""

import hashlib
import re

import yaml

from repoways.doccheck.common import Context

SEMVER = (
    r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?"
)
EDITION = re.compile(rf"^Way-of-working edition: {SEMVER}$")
PROTECTED = ("/POLICY.md", "/policy/", "/AGENTS.md", "/Makefile", "/.github/")
RULESETS = ("default-branch.json", "tags.json")


def _configuration(ctx: Context) -> dict:
    path = ctx.root / "docs" / "doccheck.yaml"
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.is_file() else {}


def _hash_errors(ctx: Context) -> list[str]:
    config_path = ctx.root / "docs" / "doccheck.yaml"
    if not config_path.is_file():
        return [ctx.fail(10, config_path, "the configuration with the policy hashes is missing")]
    config = _configuration(ctx)
    recorded = config.get("policy_hashes") or {}
    policy_dir = ctx.root / "policy"
    files = [ctx.root / "POLICY.md"] + sorted(p for p in policy_dir.rglob("*") if p.is_file())
    errors = []
    for path in files:
        name = ctx.relative(path)
        if name not in recorded:
            errors.append(ctx.fail(10, path, "no hash is recorded"))
        elif path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() != recorded[name]:
            errors.append(
                ctx.fail(
                    10, path, "the hash differs from the recorded hash: the file has a local edit"
                )
            )
    errors += [
        ctx.fail(10, ctx.root / name, "a hash is recorded for a missing file")
        for name in sorted(recorded)
        if not (ctx.root / name).is_file()
    ]
    for name, source in sorted((config.get("policy_sources") or {}).items()):
        path, origin = ctx.root / name, ctx.root / source
        if not origin.is_file():
            errors.append(ctx.fail(10, origin, "the source of an installed file is missing"))
        elif not path.is_file() or path.read_bytes() != origin.read_bytes():
            errors.append(ctx.fail(10, path, f"the file differs from its source {source}"))
    return errors


def _edition_errors(ctx: Context) -> list[str]:
    policy = ctx.root / "POLICY.md"
    if not policy.is_file():
        return [ctx.fail(13, policy, "POLICY.md is missing")]
    lines = policy.read_text(encoding="utf-8").splitlines()
    if not lines or not EDITION.match(lines[0]):
        return [ctx.fail(13, policy, "the first line is `Way-of-working edition: <SemVer>`")]
    return []


def _control_errors(ctx: Context) -> list[str]:
    codeowners = ctx.root / ".github" / "CODEOWNERS"
    errors = []
    if not codeowners.is_file():
        errors.append(ctx.fail(14, codeowners, "CODEOWNERS is missing"))
    else:
        owned = {}
        for line in codeowners.read_text(encoding="utf-8").splitlines():
            fields = line.split("#")[0].split()
            if fields:
                owned[fields[0]] = [f for f in fields[1:] if f.startswith("@")]
        errors += [
            ctx.fail(14, codeowners, f"no owner for {pattern}")
            for pattern in PROTECTED
            if not owned.get(pattern)
        ]
    errors += [
        ctx.fail(14, ctx.root / ".github" / "rulesets" / name, "the ruleset definition is missing")
        for name in RULESETS
        if not (ctx.root / ".github" / "rulesets" / name).is_file()
    ]
    return errors


def check(ctx: Context) -> list[str]:
    """Return the failures of rules 10, 13 and 14."""
    return _hash_errors(ctx) + _edition_errors(ctx) + _control_errors(ctx)
