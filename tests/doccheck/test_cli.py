"""The command line of the documentation check."""


def test_accepts_a_valid_repository(repo, module_runner, tmp_path):
    result = module_runner(
        "repoways.doccheck", str(repo), str(repo / "dist"), "1.0.0", cwd=tmp_path
    )
    assert result.returncode == 0, result.stderr


def test_reports_the_violated_rule(repo, module_runner, tmp_path):
    (repo / "README.md").write_text("[x](missing.md)\n", encoding="utf-8")
    result = module_runner(
        "repoways.doccheck", str(repo), str(repo / "dist"), "1.0.0", cwd=tmp_path
    )
    assert result.returncode == 1
    assert "rule 3:" in result.stderr


def test_usage_error(module_runner, tmp_path):
    assert module_runner("repoways.doccheck", cwd=tmp_path).returncode == 2
