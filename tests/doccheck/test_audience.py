"""Rules 11 and 12: audience documents and use cases."""

import pytest

HOWTO_END = "\nNot verified: needs a chat platform.\n"


def user_docs(put, edit):
    """A user audience with one delivered use case."""
    put(
        "docs/user/README.md",
        "# User\n\n* [Reference](reference.md) - Look up.\n"
        "* [Install](how-to/install-skill.md) - Install.\n",
    )
    put("docs/user/reference.md", "# Reference\n")
    put("docs/user/how-to/install-skill.md", "# Install the skill\n\n1. Do it.\n" + HOWTO_END)
    edit(
        "docs/knowledge/use-cases.md",
        "Status: not yet built",
        "Status: delivered\n\nHow-to: [Install](../user/how-to/install-skill.md)",
    )


def test_complete_user_audience_passes(put, edit, rules):
    user_docs(put, edit)
    assert rules() == set()


@pytest.mark.parametrize(
    "rel",
    [
        "docs/user/notes.md",
        "docs/user/how-to/random.md",
        "docs/installer/tutorial.md",
        "docs/installer/explanation.md",
        "docs/developer/tutorial.md",
        "docs/developer/explanation.md",
        "docs/developer/how-to/install.md",
        "docs/installer/how-to/set-up-environment.md",
    ],
)
def test_rule_11_path_not_permitted(put, edit, rules, rel):
    user_docs(put, edit)
    put(rel, "# x\n" + HOWTO_END)
    assert 11 in rules()


@pytest.mark.parametrize(
    "rel",
    [
        "docs/installer/how-to/install.md",
        "docs/installer/how-to/fix-no-network.md",
        "docs/developer/how-to/set-up-environment.md",
        "docs/developer/how-to/protect-the-repository.md",
        "docs/developer/how-to/fix-slow-tests.md",
        "docs/user/how-to/fix-error-12.md",
        "docs/user/tutorial.md",
        "docs/user/explanation.md",
    ],
)
def test_rule_11_permitted_path_linked_from_the_readme(put, edit, declare, rules, rel):
    declare("code:python, product, install")
    user_docs(put, edit)
    audience = rel.split("/")[1]
    put(rel, "# x\n" + HOWTO_END)
    readme = "docs/user/README.md" if audience == "user" else f"docs/{audience}/README.md"
    link = f"* [x]({rel.removeprefix(f'docs/{audience}/')}) - x.\n"
    if audience == "user":
        edit(readme, "* [Reference]", link + "* [Reference]")
    else:
        put(readme, "# Readme\n\n" + link)
    assert rules() == set()


def test_rule_11_document_not_linked_from_the_readme(put, edit, rules):
    user_docs(put, edit)
    put("docs/user/how-to/fix-error-12.md", "# Fix\n" + HOWTO_END)
    assert 11 in rules()


def test_rule_11_audience_without_a_readme(put, edit, repo, rules):
    user_docs(put, edit)
    (repo / "docs" / "user" / "README.md").unlink()
    assert 11 in rules()


def test_rule_11_how_to_without_the_closing_line(put, edit, rules):
    user_docs(put, edit)
    put("docs/user/how-to/install-skill.md", "# Install the skill\n\n1. Do it.\n")
    assert 11 in rules()


def test_rule_11_closing_line_must_be_last(put, edit, rules):
    user_docs(put, edit)
    put("docs/user/how-to/install-skill.md", "# Install\n\nNot verified: x.\n\nMore text.\n")
    assert 11 in rules()


def test_rule_11_verified_by_existing_paths(put, edit, rules):
    user_docs(put, edit)
    put("tests/a.py", "x\n")
    put("tests/b.py", "x\n")
    put("docs/user/how-to/install-skill.md", "# Install\n\nVerified by: tests/a.py, `tests/b.py`\n")
    assert rules() == set()


def test_rule_11_verified_by_missing_path(put, edit, rules):
    user_docs(put, edit)
    put("docs/user/how-to/install-skill.md", "# Install\n\nVerified by: tests/missing.py\n")
    assert 11 in rules()


def test_rule_11_tutorial_needs_the_closing_line(put, edit, rules):
    user_docs(put, edit)
    put("docs/user/tutorial.md", "# Tutorial\n")
    edit("docs/user/README.md", "* [Reference]", "* [Tutorial](tutorial.md) - t.\n* [Reference]")
    assert 11 in rules()


def test_rule_12_bad_id(edit, rules):
    edit("docs/knowledge/use-cases.md", "## install-skill: Install", "## Install Skill: Install")
    assert 12 in rules()


def test_rule_12_missing_status(edit, rules):
    edit("docs/knowledge/use-cases.md", "Status: not yet built\n", "")
    assert 12 in rules()


def test_rule_12_bad_status(edit, rules):
    edit("docs/knowledge/use-cases.md", "Status: not yet built", "Status: done")
    assert 12 in rules()


def test_rule_12_delivered_without_how_to(edit, rules):
    edit("docs/knowledge/use-cases.md", "Status: not yet built", "Status: delivered")
    assert 12 in rules()


def test_rule_12_how_to_file_missing(put, edit, repo, rules):
    user_docs(put, edit)
    (repo / "docs" / "user" / "how-to" / "install-skill.md").unlink()
    assert 12 in rules()


def test_rule_12_how_to_names_another_file(put, edit, rules):
    user_docs(put, edit)
    edit("docs/knowledge/use-cases.md", "install-skill.md)", "reference.md)")
    assert 12 in rules()
