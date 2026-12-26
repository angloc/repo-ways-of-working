"""Shared fixtures: a valid repository that each test copies and then breaks in one way."""

import hashlib
import re
import shutil

import pytest
import yaml

from repoways.doccheck import check

CONCEPT = (
    "---\ntype: {type}\ntitle: {title}\ndescription: {title} of the demonstration.\n---\n\n"
    "# {title}\n\n## tagcheck\n\nText.\n"
)

FILES = {
    "POLICY.md": "Way-of-working edition: 0.2.0\n\n# Development policy\n",
    **{
        f"policy/{name}.md": f"# {name}\n"
        for name in ("bash", "ci", "content", "docs", "knowledge", "pull-request", "python")
    },
    "AGENTS.md": "# Agent rules\n\nRead POLICY.md.\n\nContent: code:python, product\n",
    "README.md": "# Demo\n",
    ".github/CODEOWNERS": (
        "/POLICY.md @owner\n/policy/ @owner\n/AGENTS.md @owner\n/Makefile @owner\n"
        "/.github/ @owner\n"
    ),
    ".github/rulesets/default-branch.json": "{}\n",
    ".github/rulesets/tags.json": "{}\n",
    "PROJECT_PLAN.md": (
        "# Project plan\n\n## first-release: First release\n"
        "Benefit: Users can install the skill.\nDeliver: The release.\n"
        "Docs: add docs/user/README.md\nUse cases: install-skill\nPublishes: none\n"
        "Acceptance: The release exists.\n"
        "Read first: [Architecture](docs/knowledge/architecture.md)\n\n"
        "## Deferred\n\n* Nothing.\n"
    ),
    "docs/knowledge/index.md": (
        '---\nokf_version: "0.2"\n---\n\n# Knowledge base\n\n'
        "* [Architecture](architecture.md) - How the parts fit together.\n"
        "* [Open questions](open-questions.md) - Unresolved questions.\n"
        "* [Tech stack](tech-stack.md) - Tools chosen.\n"
        "* [Use cases](use-cases.md) - What users do.\n"
    ),
    "docs/knowledge/architecture.md": CONCEPT.format(type="architecture", title="Architecture"),
    "docs/knowledge/open-questions.md": CONCEPT.format(
        type="open-questions", title="Open questions"
    ),
    "docs/knowledge/tech-stack.md": CONCEPT.format(type="reference", title="Tech stack"),
    "docs/knowledge/use-cases.md": (
        "---\ntype: use-cases\ntitle: Use cases\ndescription: What users do.\n---\n\n"
        "# Use cases\n\n## install-skill: Install the skill\n\nA user installs the skill.\n\n"
        "Motivation: The skill cannot be used before it is installed.\n\n"
        "Status: not yet built\n"
    ),
    "docs/decisions/0001-demo.md": (
        "# 0001: Demo\n\n## Status\n\nAccepted\n\n## Context\n\nWhy.\n\n## Decision\n\nWhat.\n\n"
        "## Consequences\n\nProject-wide.\n"
    ),
}


@pytest.fixture(scope="session")
def template(tmp_path_factory):
    """A valid repository, built once and never changed."""
    root = tmp_path_factory.mktemp("doccheck-template")
    for rel, text in FILES.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    hashes = {
        rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
        for rel in FILES
        if rel == "POLICY.md" or rel.startswith("policy/")
    }
    (root / "docs" / "doccheck.yaml").write_text(
        yaml.safe_dump({"policy_hashes": hashes}), encoding="utf-8"
    )
    return root


@pytest.fixture
def repo(template, tmp_path):
    target = tmp_path / "repo"
    shutil.copytree(template, target)
    return target


@pytest.fixture
def put(repo):
    def _put(rel, text):
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    return _put


@pytest.fixture
def edit(repo):
    def _edit(rel, old, new):
        text = (repo / rel).read_text(encoding="utf-8")
        assert old in text, f"{old!r} not in {rel}"
        (repo / rel).write_text(text.replace(old, new, 1), encoding="utf-8")

    return _edit


@pytest.fixture
def declare(edit):
    """Replace the content types that the repository declares."""

    def _declare(types):
        edit("AGENTS.md", "Content: code:python, product", f"Content: {types}")

    return _declare


@pytest.fixture
def add_policy(repo, put):
    """Install a policy file and record its hash."""

    def _add(name):
        put(f"policy/{name}.md", f"# {name}\n")
        config = repo / "docs" / "doccheck.yaml"
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
        digest = hashlib.sha256((repo / f"policy/{name}.md").read_bytes()).hexdigest()
        data["policy_hashes"][f"policy/{name}.md"] = digest
        config.write_text(yaml.safe_dump(data), encoding="utf-8")

    return _add


@pytest.fixture
def errors(repo):
    def _errors(version="1.0.0"):
        return check(repo, repo / "dist", version)

    return _errors


@pytest.fixture
def rules(errors):
    """The numbers of the rules that fail."""

    def _rules(version="1.0.0"):
        return {int(m) for e in errors(version) for m in re.findall(r"^rule (\d+):", e)}

    return _rules


@pytest.fixture
def add_platforms(put, edit, declare, add_policy):
    """Declare `release`, with a `platforms` concept and a matching `dist/`."""

    def _add():
        declare("code:python, product, release")
        add_policy("release")
        put(".github/workflows/release.yml", "name: release\n")
        put(
            "docs/knowledge/platforms.md",
            CONCEPT.format(type="reference", title="Platforms").replace(
                "## tagcheck\n\nText.",
                "## All platforms\n\n* `demo_<version>.zip` - The package.\n"
                "* `site/` - The site.\n\nTested by: the `test` CI job.",
            ),
        )
        edit(
            "docs/knowledge/index.md",
            "* [Tech stack]",
            "* [Platforms](platforms.md) - Deliverables.\n* [Tech stack]",
        )
        for rel in ("demo_1.0.0.zip", "SHA256SUMS", "site/a.html", "site/b/c.html"):
            put(f"dist/{rel}", "x\n")

    return _add
