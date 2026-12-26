"""Rule 15: the content types, and the elements that the types require."""

import pytest


@pytest.mark.parametrize(
    "line",
    ["", "Content:", "Content: software", "Content: code:", "Content: product, product"],
)
def test_content_line_missing_or_not_valid(edit, rules, line):
    edit("AGENTS.md", "Content: code:python, product", line)
    assert rules() == {15}


def test_content_line_is_stated_once(edit, rules):
    edit("AGENTS.md", "Content: code:python, product", "Content: product\nContent: product")
    assert rules() == {15}


@pytest.mark.parametrize(("name", "other"), [("experiment", "analysis"), ("install", "product")])
def test_content_type_that_needs_another_type(declare, errors, name, other):
    declare(f"code:python, {name}")
    assert any(e.startswith("rule 15:") and f"{name} needs {other}" in e for e in errors())


@pytest.mark.parametrize(
    ("name", "policy"),
    [
        ("release", "release"),
        ("skill", "skills"),
        ("pages", "web"),
        ("analysis", "rap"),
        ("code:go", "go"),
    ],
)
def test_policy_file_of_a_declared_type_is_missing(declare, errors, name, policy):
    declare(f"code:python, product, {name}")
    assert any(e.startswith(f"rule 15: policy/{policy}.md") for e in errors())


def test_policy_file_of_the_base_set_is_missing(repo, errors):
    (repo / "policy/docs.md").unlink()
    assert any(e.startswith("rule 15: policy/docs.md") for e in errors())


def test_policy_file_that_no_declared_type_requires(add_policy, rules):
    add_policy("web")
    assert rules() == {15}


def test_experimental_analysis_with_its_policy_files(declare, add_policy, repo, edit, rules):
    declare("code:python, analysis, experiment")
    add_policy("rap")
    add_policy("research")
    (repo / "docs/knowledge/use-cases.md").unlink()
    edit("docs/knowledge/index.md", "* [Use cases](use-cases.md) - What users do.\n", "")
    edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: none")
    assert rules() == set()


def test_no_content_type(declare, repo, edit, rules):
    declare("none")
    for name in ("architecture", "tech-stack", "use-cases"):
        (repo / f"docs/knowledge/{name}.md").unlink()
    edit(
        "docs/knowledge/index.md",
        "* [Architecture](architecture.md) - How the parts fit together.\n",
        "",
    )
    edit("docs/knowledge/index.md", "* [Tech stack](tech-stack.md) - Tools chosen.\n", "")
    edit("docs/knowledge/index.md", "* [Use cases](use-cases.md) - What users do.\n", "")
    edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: none")
    edit(
        "PROJECT_PLAN.md",
        "[Architecture](docs/knowledge/architecture.md)",
        "[Knowledge](docs/knowledge/index.md)",
    )
    (repo / "policy/python.md").unlink()
    config = repo / "docs/doccheck.yaml"
    lines = config.read_text(encoding="utf-8").splitlines(keepends=True)
    config.write_text("".join(x for x in lines if "python" not in x), encoding="utf-8")
    assert rules() == set()


@pytest.mark.parametrize(
    "path", [".github/workflows/release.yml", "skills/demo/SKILL.md", "docs/installer/README.md"]
)
def test_element_of_an_undeclared_type(put, errors, path):
    put(path, "x\n")
    assert any(e.startswith("rule 15:") and "no declared content type" in e for e in errors())


def test_user_documents_need_product(declare, put, errors):
    declare("code:python")
    put("docs/user/README.md", "x\n")
    assert any(e.startswith("rule 15: docs/user") for e in errors())


@pytest.mark.parametrize(
    ("name", "path"), [("release", ".github/workflows/release.yml"), ("skill", "skills")]
)
def test_element_of_a_declared_type_is_missing(declare, errors, name, path):
    declare(f"code:python, product, {name}")
    assert any(e.startswith(f"rule 15: {path}") for e in errors())
