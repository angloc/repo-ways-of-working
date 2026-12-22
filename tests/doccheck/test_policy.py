"""Rules 10, 13 and 14: the installed policy and the repository controls."""

import pytest
import yaml


def test_rule_10_local_edit_of_the_policy(repo, rules):
    with (repo / "POLICY.md").open("a", encoding="utf-8") as handle:
        handle.write("local edit\n")
    assert 10 in rules()


def test_rule_10_unrecorded_policy_file(put, rules):
    put("policy/extra.md", "# Extra\n")
    assert 10 in rules()


def test_rule_10_recorded_file_is_missing(repo, rules):
    (repo / "policy" / "python.md").unlink()
    assert 10 in rules()


def test_rule_10_missing_configuration(repo, rules):
    (repo / "docs" / "doccheck.yaml").unlink()
    assert 10 in rules()


def config(repo):
    return yaml.safe_load((repo / "docs" / "doccheck.yaml").read_text(encoding="utf-8"))


def add_source(repo, put, source_text):
    data = config(repo)
    data["policy_sources"] = {"POLICY.md": "source/policy.md"}
    put("docs/doccheck.yaml", yaml.safe_dump(data))
    put("source/policy.md", source_text)


def test_rule_10_policy_equal_to_its_source(repo, put, rules):
    add_source(repo, put, (repo / "POLICY.md").read_text(encoding="utf-8"))
    assert rules() == set()


def test_rule_10_policy_differs_from_its_source(repo, put, rules):
    add_source(repo, put, "Way-of-working edition: 0.2.0\n\nOther.\n")
    assert 10 in rules()


def test_rule_10_source_is_missing(repo, put, rules):
    add_source(repo, put, "x\n")
    (repo / "source" / "policy.md").unlink()
    assert 10 in rules()


@pytest.mark.parametrize(
    "first",
    [
        "",
        "# Policy\n",
        "Way-of-working edition: 0.2\n",
        "\nWay-of-working edition: 0.2.0\n",
        "Way-of-working edition: 01.2.0\n",
    ],
)
def test_rule_13_bad_first_line(repo, put, rules, first):
    put("POLICY.md", first)
    assert 13 in rules()


@pytest.mark.parametrize("version", ["0.2.0", "1.0.0-rc.1", "2.3.4-alpha.1+build.5"])
def test_rule_13_accepts_semantic_versions(repo, put, version):
    # The edition line only: rule 10 is exercised elsewhere.
    from repoways.doccheck import check

    put("POLICY.md", f"Way-of-working edition: {version}\n")
    assert not [e for e in check(repo, repo / "dist", "1.0.0") if e.startswith("rule 13")]


def test_rule_14_missing_codeowners(repo, rules):
    (repo / ".github" / "CODEOWNERS").unlink()
    assert 14 in rules()


@pytest.mark.parametrize(
    "pattern", ["/POLICY.md", "/policy/", "/AGENTS.md", "/Makefile", "/.github/"]
)
def test_rule_14_missing_pattern(edit, rules, pattern):
    edit(".github/CODEOWNERS", f"{pattern} @owner\n", "")
    assert 14 in rules()


def test_rule_14_pattern_without_an_owner(edit, rules):
    edit(".github/CODEOWNERS", "/Makefile @owner", "/Makefile")
    assert 14 in rules()


@pytest.mark.parametrize("name", ["default-branch.json", "tags.json"])
def test_rule_14_missing_ruleset(repo, rules, name):
    (repo / ".github" / "rulesets" / name).unlink()
    assert 14 in rules()
