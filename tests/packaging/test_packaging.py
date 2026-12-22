"""Behaviour of skill packaging through its public interface and command line."""

import zipfile

import pytest
import skills_ref
import yaml

from repoways.packaging import PackagingError, build_all

SKILL_MD = """---
name: demo
description: A demonstration skill. Use it in tests.
---

Read `references/policy.md`.
"""


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    skill = root / "skills" / "demo"
    (skill / "references").mkdir(parents=True)
    (skill / "assets").mkdir()
    (skill / "SKILL.md").write_text(SKILL_MD, encoding="utf-8")
    (skill / "references" / "policy.md").write_text(
        "Way-of-working edition: 0.2.0\n\n# Policy\n", encoding="utf-8"
    )
    (skill / "references" / "a.md").write_text("A\n", encoding="utf-8")
    (skill / "assets" / "t.txt").write_bytes(b"t\r\n")
    return root


def read(zip_path, name):
    with zipfile.ZipFile(zip_path) as z:
        return z.read(name).decode("utf-8")


def build(repo, tmp_path, version="1.2.3"):
    out = tmp_path / "dist"
    return build_all(repo, version, out), out


def test_one_zip_for_each_skill_named_with_the_version(repo, tmp_path):
    paths, out = build(repo, tmp_path)
    assert paths == [out / "demo_1.2.3.zip"] and paths[0].is_file()


def test_single_top_level_directory_and_sorted_entries(repo, tmp_path):
    (path,), _ = build(repo, tmp_path)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    assert names == sorted(names)
    assert {n.split("/")[0] for n in names} == {"demo"}
    assert "demo/SKILL.md" in names and "demo/references/a.md" in names


def test_same_inputs_give_the_same_bytes_with_fixed_timestamps(repo, tmp_path):
    (first,), _ = build(repo, tmp_path)
    first_bytes = first.read_bytes()
    (second,), _ = build(repo, tmp_path)
    assert second.read_bytes() == first_bytes
    with zipfile.ZipFile(second) as z:
        assert {i.date_time for i in z.infolist()} == {(1980, 1, 1, 0, 0, 0)}


def test_metadata_version_is_injected_as_a_string(repo, tmp_path):
    (path,), _ = build(repo, tmp_path, "1.2.3-rc.1")
    front = read(path, "demo/SKILL.md").split("---\n")[1]
    assert yaml.safe_load(front)["metadata"] == {"version": "1.2.3-rc.1"}


def test_existing_metadata_block_receives_the_version(repo, tmp_path):
    skill_md = repo / "skills" / "demo" / "SKILL.md"
    skill_md.write_text(SKILL_MD.replace("---\n\nRead", "metadata:\n  author: me\n---\n\nRead"))
    (path,), _ = build(repo, tmp_path)
    front = read(path, "demo/SKILL.md").split("---\n")[1]
    assert yaml.safe_load(front)["metadata"] == {"author": "me", "version": "1.2.3"}


def test_source_that_already_carries_a_version_is_rejected(repo, tmp_path):
    skill_md = repo / "skills" / "demo" / "SKILL.md"
    skill_md.write_text(SKILL_MD.replace("---\n\nRead", 'metadata:\n  version: "9"\n---\n\nRead'))
    with pytest.raises(PackagingError, match="version"):
        build(repo, tmp_path)


def test_edition_line_follows_the_version(repo, tmp_path):
    (path,), _ = build(repo, tmp_path, "1.2.3-rc.1")
    assert read(path, "demo/references/policy.md") == (
        "Way-of-working edition: 1.2.3-rc.1\n\n# Policy\n"
    )


def test_other_files_are_byte_identical(repo, tmp_path):
    (path,), _ = build(repo, tmp_path)
    with zipfile.ZipFile(path) as z:
        assert z.read("demo/assets/t.txt") == b"t\r\n"
        assert z.read("demo/references/a.md") == b"A\n"


def test_packaged_skill_is_valid_for_the_specification_validator(repo, tmp_path):
    (path,), _ = build(repo, tmp_path)
    target = tmp_path / "unpacked"
    with zipfile.ZipFile(path) as z:
        z.extractall(target)
    assert skills_ref.validate(target / "demo") == []


def add_docs(repo):
    docs = repo / "docs" / "user"
    (docs / "how-to").mkdir(parents=True)
    (docs / "how-to" / "x.md").write_text("[ref](../reference.md#r)\n", encoding="utf-8")
    (docs / "reference.md").write_text("# R\n", encoding="utf-8")


def link_in_skill(repo, target):
    skill_md = repo / "skills" / "demo" / "SKILL.md"
    skill_md.write_text(SKILL_MD + f"\nSee [how]({target}).\n", encoding="utf-8")


def test_linked_documents_are_copied_transitively_and_links_rewritten(repo, tmp_path):
    add_docs(repo)
    link_in_skill(repo, "../../docs/user/how-to/x.md#steps")
    (path,), _ = build(repo, tmp_path)
    assert "(references/docs/user/how-to/x.md#steps)" in read(path, "demo/SKILL.md")
    assert "(../reference.md#r)" in read(path, "demo/references/docs/user/how-to/x.md")
    assert read(path, "demo/references/docs/user/reference.md") == "# R\n"


def test_link_to_a_file_that_is_not_a_document_is_rejected(repo, tmp_path):
    (repo / "src").mkdir()
    (repo / "src" / "x.py").write_text("x = 1\n", encoding="utf-8")
    link_in_skill(repo, "../../src/x.py")
    with pytest.raises(PackagingError, match="x.py"):
        build(repo, tmp_path)


def test_link_to_a_missing_file_is_rejected(repo, tmp_path):
    link_in_skill(repo, "../../docs/missing.md")
    with pytest.raises(PackagingError, match="missing.md"):
        build(repo, tmp_path)


def test_external_and_same_page_links_are_left_alone(repo, tmp_path):
    skill_md = repo / "skills" / "demo" / "SKILL.md"
    skill_md.write_text(SKILL_MD + "\n[w](https://example.org) [s](#top) [r](references/a.md)\n")
    (path,), _ = build(repo, tmp_path)
    packaged = read(path, "demo/SKILL.md")
    assert "(https://example.org)" in packaged and "(#top)" in packaged
    assert "(references/a.md)" in packaged


def test_command_line_builds_the_zips(repo, tmp_path, module_runner):
    out = tmp_path / "out"
    result = module_runner("repoways.packaging", str(repo), "1.2.3", str(out), cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert (out / "demo_1.2.3.zip").is_file()


def test_command_line_reports_a_packaging_error(repo, tmp_path, module_runner):
    link_in_skill(repo, "../../docs/missing.md")
    result = module_runner(
        "repoways.packaging", str(repo), "1.2.3", str(tmp_path / "out"), cwd=tmp_path
    )
    assert result.returncode == 1 and "missing.md" in result.stderr


def test_command_line_usage_error(module_runner, tmp_path):
    assert module_runner("repoways.packaging", cwd=tmp_path).returncode == 2
