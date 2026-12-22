"""Rule 9: `dist/` holds exactly the files that `platforms` lists."""


def test_matching_dist_passes(add_platforms, rules):
    add_platforms()
    assert rules() == set()


def test_unlisted_file(add_platforms, put, rules):
    add_platforms()
    put("dist/extra.txt", "x\n")
    assert 9 in rules()


def test_listed_file_missing(add_platforms, repo, rules):
    add_platforms()
    (repo / "dist" / "demo_1.0.0.zip").unlink()
    assert 9 in rules()


def test_directory_entry_with_no_files(add_platforms, repo, rules):
    import shutil

    add_platforms()
    shutil.rmtree(repo / "dist" / "site")
    assert 9 in rules()


def test_checksums_file_missing(add_platforms, repo, rules):
    add_platforms()
    (repo / "dist" / "SHA256SUMS").unlink()
    assert 9 in rules()


def test_version_is_substituted(add_platforms, rules):
    add_platforms()
    assert 9 in rules("2.0.0")


def test_dist_without_platforms_concept(put, rules):
    put("dist/x.zip", "x\n")
    assert 9 in rules()


def test_empty_or_absent_dist_without_platforms(repo, rules):
    (repo / "dist").mkdir()
    assert rules() == set()
