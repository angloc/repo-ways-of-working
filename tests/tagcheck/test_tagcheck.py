"""Behaviour of tag validation through its public interface and command line."""

import pytest

from repoways.tagcheck import check

EDITION_FILE = "Way-of-working edition: 0.2.0\n\n# Development policy\n"


@pytest.fixture
def policy(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text(EDITION_FILE, encoding="utf-8")
    return path


@pytest.mark.parametrize("tag", ["v0.2.0", "v0.2.0-rc.1", "v0.2.0-rc.12"])
def test_valid_tags_give_no_errors(tag, policy):
    assert check(tag, policy) == []


@pytest.mark.parametrize(
    "tag",
    ["0.2.0", "v0.2", "v01.2.0", "v0.2.0-rc.0", "v0.2.0-beta.1", "v0.2.0+build", "v0.2.0-rc.01"],
)
def test_malformed_tags_are_rejected(tag, policy):
    errors = check(tag, policy)
    assert errors and "format" in errors[0]


def test_tag_that_differs_from_edition_is_rejected(policy):
    errors = check("v0.3.0", policy)
    assert errors and "edition 0.2.0" in errors[0]


def test_release_candidate_of_another_edition_is_rejected(policy):
    assert check("v0.3.0-rc.1", policy)


def test_policy_without_edition_line_is_rejected(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text("# Development policy\n", encoding="utf-8")
    errors = check("v0.2.0", path)
    assert errors and "edition line" in errors[0]


def test_command_line_accepts_valid_tag(policy, module_runner, tmp_path):
    result = module_runner("repoways.tagcheck", "v0.2.0", str(policy), cwd=tmp_path)
    assert result.returncode == 0, result.stderr


def test_command_line_rejects_bad_tag_and_names_the_problem(policy, module_runner, tmp_path):
    result = module_runner("repoways.tagcheck", "v0.3.0", str(policy), cwd=tmp_path)
    assert result.returncode == 1
    assert "edition 0.2.0" in result.stderr
