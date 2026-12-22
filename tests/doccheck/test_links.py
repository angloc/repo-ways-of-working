"""Rule 3: relative links and fragments resolve."""

import pytest

SOURCES = [
    "README.md",
    "AGENTS.md",
    "PROJECT_PLAN.md",
    "docs/decisions/0001-demo.md",
    "docs/knowledge/tech-stack.md",
]


def append(repo, rel, text):
    with (repo / rel).open("a", encoding="utf-8") as handle:
        handle.write(text)


@pytest.mark.parametrize("rel", SOURCES)
def test_broken_link_in_each_checked_document(repo, rules, rel):
    append(repo, rel, "\n[x](missing.md)\n")
    assert 3 in rules()


def test_broken_fragment(repo, rules):
    append(repo, "README.md", "\n[x](docs/knowledge/architecture.md#nope)\n")
    assert 3 in rules()


def test_broken_fragment_in_the_same_file(repo, rules):
    append(repo, "README.md", "\n[x](#nope)\n")
    assert 3 in rules()


def test_valid_links_and_fragments(repo, rules):
    (repo / "src").mkdir()
    append(
        repo,
        "README.md",
        "\n# Top\n\n[a](docs/knowledge/architecture.md#tagcheck) [b](#top) [c](src/)\n",
    )
    assert rules() == set()


def test_external_links_and_code_blocks_are_ignored(repo, rules):
    append(
        repo,
        "README.md",
        "\n[w](https://example.org/x) [m](mailto:a@b.c)\n\n```\n[x](missing.md)\n```\n",
    )
    assert rules() == set()


def test_audience_documents_are_checked(repo, put, rules):
    put("docs/developer/README.md", "# Developer\n\n[x](missing.md)\n")
    assert 3 in rules()


def test_wip_is_skipped(repo, put, rules):
    put("wip/notes.md", "[x](missing.md)\n")
    assert rules() == set()
