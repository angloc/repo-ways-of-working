"""Rules 1, 2, 4, 6 and 8: the structure of the knowledge base."""

import pytest

CONCEPT_FILE = "docs/knowledge/tech-stack.md"
FRONT = (
    "---\ntype: reference\ntitle: Tech stack\ndescription: Tech stack of the demonstration.\n---\n"
)


def test_valid_repository_passes(errors):
    assert errors() == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (FRONT, "# Tech stack\n"),
        (FRONT, "---\ntype: [unclosed\n---\n"),
        (FRONT, "---\ntype: reference\ntitle: Tech stack\n---\n"),
        (FRONT, FRONT.replace("title: Tech stack", "title: ''")),
        (FRONT, FRONT.replace("type: reference", "type: 3")),
        (
            FRONT,
            FRONT.replace(
                "description: Tech stack of the demonstration.", "description: |\n  a\n  b"
            ),
        ),
        (FRONT, FRONT.replace("---\ntype", "---\ntags: one\ntype")),
        (FRONT, FRONT.replace("---\ntype", "---\ntags: [1]\ntype")),
        (FRONT, FRONT.replace("---\ntype", "---\ntimestamp: x\ntype")),
        (FRONT, "- a\n- b\n"),
    ],
    ids=[
        "no-frontmatter",
        "bad-yaml",
        "no-description",
        "empty-title",
        "type-not-string",
        "multiline-description",
        "tags-not-list",
        "tags-not-strings",
        "timestamp",
        "not-a-mapping",
    ],
)
def test_rule_1_concept_frontmatter(edit, rules, old, new):
    edit(CONCEPT_FILE, old, new)
    assert 1 in rules()


def test_rule_1_accepts_tags_list(edit, rules):
    edit(CONCEPT_FILE, "---\ntype", "---\ntags: [a, b]\ntype")
    assert rules() == set()


@pytest.mark.parametrize(
    "front",
    [
        '---\nokf_version: "0.1"\n---\n',
        "---\nokf_version: 0.2\n---\n",
        '---\nokf_version: "0.2"\ntitle: x\n---\n',
        "",
        "---\n- a\n---\n",
    ],
    ids=["wrong-version", "number-not-string", "extra-key", "missing", "not-a-mapping"],
)
def test_rule_1_root_index_frontmatter(edit, rules, front):
    edit("docs/knowledge/index.md", '---\nokf_version: "0.2"\n---\n', front)
    assert 1 in rules()


def test_rule_1_other_index_has_no_frontmatter(put, edit, rules):
    put("docs/knowledge/topic/index.md", "---\ntitle: x\n---\n")
    edit("docs/knowledge/index.md", "* [Use", "* [Topic](topic/index.md) - A topic.\n* [Use")
    assert 1 in rules()


def test_rule_1_log_file_is_rejected(put, rules):
    put("docs/knowledge/log.md", "log\n")
    assert 1 in rules()


def test_rule_2_unlisted_concept(put, rules):
    put("docs/knowledge/extra.md", FRONT.replace("Tech stack", "Extra") + "\n# Extra\n")
    assert 2 in rules()


def test_rule_2_unlisted_subdirectory(put, rules):
    put("docs/knowledge/topic/index.md", "# Topic\n")
    assert 2 in rules()


def test_rule_2_listed_subdirectory_with_listed_concept(put, edit, rules):
    put("docs/knowledge/topic/index.md", "# Topic\n\n* [Deep](deep.md) - Deep concept.\n")
    put("docs/knowledge/topic/deep.md", FRONT.replace("Tech stack", "Deep") + "\n# Deep\n")
    edit("docs/knowledge/index.md", "* [Use", "* [Topic](topic/index.md) - A topic.\n* [Use")
    assert rules() == set()


def test_rule_2_directory_without_index(put, rules):
    put("docs/knowledge/topic/deep.md", FRONT.replace("Tech stack", "Deep") + "\n# Deep\n")
    assert 2 in rules()


def test_rule_2_entry_that_does_not_resolve(edit, rules):
    edit("docs/knowledge/index.md", "* [Use", "* [Gone](gone.md) - Missing.\n* [Use")
    assert 2 in rules()


def test_rule_2_malformed_entry(edit, rules):
    edit("docs/knowledge/index.md", "* [Use", "* [No description](architecture.md)\n* [Use")
    assert 2 in rules()


def test_rule_4_knowledge_file_over_cap(repo, rules):
    with (repo / CONCEPT_FILE).open("a", encoding="utf-8") as handle:
        handle.write("x" * 20_480 + "\n")
    assert 4 in rules()


def test_rule_4_agents_file_over_cap(repo, rules):
    with (repo / "AGENTS.md").open("a", encoding="utf-8") as handle:
        handle.write("x" * 12_288 + "\n")
    assert 4 in rules()


def test_rule_6_year_in_heading(edit, rules):
    edit(CONCEPT_FILE, "# Tech stack\n", "# Tech stack\n\n## Plan for 2026\n")
    assert 6 in rules()


def test_rule_6_allows_other_numbers(edit, rules):
    edit(CONCEPT_FILE, "# Tech stack\n", "# Tech stack\n\n## Section 12345\n")
    assert rules() == set()


@pytest.mark.parametrize("name", ["architecture", "tech-stack", "open-questions", "use-cases"])
def test_rule_8_required_concept_missing(repo, rules, name):
    (repo / "docs" / "knowledge" / f"{name}.md").unlink()
    assert 8 in rules()


def test_rule_8_accepts_a_topic_directory(repo, put, edit, rules):
    (repo / "docs/knowledge/open-questions.md").unlink()
    put("docs/knowledge/open-questions/index.md", "# Open questions\n")
    edit("docs/knowledge/index.md", "(open-questions.md)", "(open-questions/index.md)")
    assert rules() == set()


def test_rule_8_concept_of_an_undeclared_content_type(declare, rules):
    declare("code:python")
    assert 8 in rules()


def test_rule_8_platforms_required_with_release(add_platforms, repo, edit, rules):
    add_platforms()
    (repo / "docs/knowledge/platforms.md").unlink()
    assert 8 in rules()
