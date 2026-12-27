"""Behaviour of the skill content checks through the public interface and command line."""

import pytest

from repoways.skilllint import check

USE = "- uses: actions/checkout@<sha> # <tag>\n"


@pytest.fixture
def skills(tmp_path):
    skill = tmp_path / "skills" / "demo"
    (skill / "references").mkdir(parents=True)
    (skill / "assets").mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: demo\ndescription: x\n---\n\nRead `references/a.md`.\n", encoding="utf-8"
    )
    (skill / "references" / "a.md").write_text("a\n", encoding="utf-8")
    (skill / "assets" / "ci.yml").write_text("steps:\n  " + USE, encoding="utf-8")
    return tmp_path / "skills"


def test_valid_skill_gives_no_errors(skills):
    assert check(skills) == []


def test_skill_md_over_500_lines_is_rejected(skills):
    (skills / "demo" / "SKILL.md").write_text("line\n" * 501, encoding="utf-8")
    assert any("500 lines" in e for e in check(skills))


def test_skill_md_over_byte_cap_is_rejected(skills):
    (skills / "demo" / "SKILL.md").write_text("x" * 20481, encoding="utf-8")
    assert any("20480 bytes" in e for e in check(skills))


def test_skill_md_at_the_limits_is_accepted(skills):
    (skills / "demo" / "SKILL.md").write_text(("y" * 39 + "\n") * 500, encoding="utf-8")
    assert check(skills) == []


def test_reference_file_over_byte_cap_is_rejected(skills):
    (skills / "demo" / "references" / "a.md").write_text("x" * 20481, encoding="utf-8")
    assert any("references/a.md" in e and "20480 bytes" in e for e in check(skills))


def test_dangling_path_in_skill_md_is_rejected(skills):
    skill_md = skills / "demo" / "SKILL.md"
    skill_md.write_text(skill_md.read_text() + "Read `references/missing.md`.\n", encoding="utf-8")
    assert any("references/missing.md" in e for e in check(skills))


def test_placeholder_paths_are_not_checked(skills):
    skill_md = skills / "demo" / "SKILL.md"
    skill_md.write_text(skill_md.read_text() + "Copy `references/<name>.md`.\n", encoding="utf-8")
    assert check(skills) == []


@pytest.mark.parametrize(
    "line",
    [
        "- uses: actions/checkout@v4\n",
        "- uses: actions/checkout@<sha>\n",
        "- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n",
    ],
)
def test_action_without_the_placeholders_is_rejected(skills, line):
    (skills / "demo" / "assets" / "ci.yml").write_text("steps:\n  " + line, encoding="utf-8")
    assert any("ci.yml" in e and "@<sha> # <tag>" in e for e in check(skills))


def test_command_line_reports_problems(skills, module_runner, tmp_path):
    (skills / "demo" / "SKILL.md").write_text("line\n" * 501, encoding="utf-8")
    result = module_runner("repoways.skilllint", str(skills), cwd=tmp_path)
    assert result.returncode == 1
    assert "500 lines" in result.stderr


def test_command_line_accepts_valid_skills(skills, module_runner, tmp_path):
    result = module_runner("repoways.skilllint", str(skills), cwd=tmp_path)
    assert result.returncode == 0, result.stderr


def test_command_line_usage_error(module_runner, tmp_path):
    assert module_runner("repoways.skilllint", cwd=tmp_path).returncode == 2
