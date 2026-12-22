"""Rule 5: the structure of PROJECT_PLAN.md."""

import pytest


@pytest.mark.parametrize(
    "line",
    [
        "Benefit: Users can install the skill.\n",
        "Deliver: The release.\n",
        "Docs: add docs/user/README.md\n",
        "Use cases: install-skill\n",
        "Publishes: none\n",
        "Acceptance: The release exists.\n",
        "Read first: [Architecture](docs/knowledge/architecture.md)\n",
    ],
)
def test_missing_field(edit, rules, line):
    edit("PROJECT_PLAN.md", line, "")
    assert 5 in rules()


def test_read_first_without_a_link(edit, rules):
    edit("PROJECT_PLAN.md", "[Architecture](docs/knowledge/architecture.md)", "the architecture")
    assert 5 in rules()


def test_multi_line_field_values_are_accepted(edit, rules):
    edit("PROJECT_PLAN.md", "Deliver: The release.\n", "Deliver:\n* one\n* two\n")
    assert rules() == set()


@pytest.mark.parametrize("value", ["edit docs/user/README.md", "add", "add a b", "none, add x.md"])
def test_bad_docs_entry(edit, rules, value):
    edit("PROJECT_PLAN.md", "add docs/user/README.md", value)
    assert 5 in rules()


def test_change_of_a_missing_path(edit, rules):
    edit("PROJECT_PLAN.md", "add docs/user/README.md", "change docs/user/README.md")
    assert 5 in rules()


def test_change_of_an_existing_path(edit, rules):
    edit("PROJECT_PLAN.md", "add docs/user/README.md", "change README.md")
    assert rules() == set()


def test_change_of_a_path_added_by_an_earlier_increment(edit, rules):
    edit(
        "PROJECT_PLAN.md",
        "## Deferred",
        "## second: Second\nBenefit: b\nDeliver: d\nDocs: change docs/user/README.md, add x.md\n"
        "Use cases: none\nPublishes: none\nAcceptance: a\n"
        "Read first: [Architecture](docs/knowledge/architecture.md)\n\n## Deferred",
    )
    assert rules() == set()


def test_change_of_a_path_added_by_a_later_increment(edit, rules):
    edit(
        "PROJECT_PLAN.md",
        "Docs: add docs/user/README.md",
        "Docs: change later.md",
    )
    edit(
        "PROJECT_PLAN.md",
        "## Deferred",
        "## second: Second\nBenefit: b\nDeliver: d\nDocs: add later.md\nUse cases: none\n"
        "Publishes: none\nAcceptance: a\n"
        "Read first: [Architecture](docs/knowledge/architecture.md)\n\n## Deferred",
    )
    assert 5 in rules()


def test_unknown_use_case_id(edit, rules):
    edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: no-such-case")
    assert 5 in rules()


def test_use_cases_none_is_accepted(edit, rules):
    edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: none")
    assert rules() == set()


def test_section_that_is_not_an_increment_or_deferred(edit, rules):
    edit("PROJECT_PLAN.md", "## Deferred", "## Notes\n\nx\n")
    assert 5 in rules()


def test_missing_plan(repo, rules):
    (repo / "PROJECT_PLAN.md").unlink()
    assert 5 in rules()
