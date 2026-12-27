"""The delivered behaviour of scripts/protect-repository.sh, run against a fake `gh`."""

import json
from pathlib import Path

import pytest

RULESETS = Path(__file__).resolve().parents[2] / ".github" / "rulesets"
WRITES = ("PUT ", "POST ", "PATCH ")


def ruleset_file(name: str) -> dict:
    return json.loads((RULESETS / name).read_text(encoding="utf-8"))


def approvals(ruleset: dict) -> int:
    rule = next(r for r in ruleset["rules"] if r["type"] == "pull_request")
    return rule["parameters"]["required_approving_review_count"]


def by_name(state: dict) -> dict:
    return {r["name"]: r for r in state["rulesets"]}


def test_applies_every_setting_and_reads_each_back(world):
    result = world.run("example/demo")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "FAIL" not in result.stdout
    state = world.state()
    live = by_name(state)
    assert set(live) == {"default branch", "release tags"}
    assert approvals(live["default branch"]) == approvals(ruleset_file("default-branch.json"))
    assert state["environment"]["protection_rules"][0]["reviewers"] == [{"type": "User", "id": 42}]
    assert state["workflow"] == "read"
    assert state["security"] == {
        "secret_scanning": "enabled",
        "secret_scanning_push_protection": "enabled",
    }
    assert state["pvr"] is True
    assert state["security_updates"] is True


def test_a_second_run_updates_in_place(world):
    world.run("example/demo")
    ids = {r["name"]: r["id"] for r in world.state()["rulesets"]}
    world.log_file.write_text("", encoding="utf-8")

    result = world.run("example/demo")

    assert result.returncode == 0, result.stdout + result.stderr
    assert {r["name"]: r["id"] for r in world.state()["rulesets"]} == ids
    calls = world.calls()
    assert not [c for c in calls if c.startswith("POST ")]
    assert f"PUT repos/example/demo/rulesets/{ids['default branch']}" in calls


def test_corrects_a_stale_ruleset(world):
    stale = {
        "id": 7,
        "name": "default branch",
        "target": "branch",
        "enforcement": "active",
        "rules": [{"type": "pull_request", "parameters": {"required_approving_review_count": 0}}],
    }
    world.set_state(rulesets=[stale])

    result = world.run("example/demo")

    assert result.returncode == 0, result.stdout + result.stderr
    live = by_name(world.state())
    assert live["default branch"]["id"] == 7
    assert approvals(live["default branch"]) == approvals(ruleset_file("default-branch.json"))
    assert "PUT repos/example/demo/rulesets/7" in world.calls()


def test_ignores_the_integration_token_of_a_codespace(world):
    result = world.run("example/demo", env={"GITHUB_TOKEN": "integration", "GH_TOKEN": "other"})

    assert result.returncode == 0, result.stdout + result.stderr
    assert "REJECTED integration token" not in world.calls()


def test_signs_in_when_no_login_exists(world):
    world.set_state(logged_in=False)

    result = world.run("example/demo")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "auth login" in world.calls()


def test_installs_gh_when_missing(world):
    world.remove_gh()

    result = world.run("example/demo")

    assert result.returncode == 0, result.stdout + result.stderr
    assert (world.bin / "gh").is_file()


def test_fails_closed_without_administration_rights(world):
    world.set_state(admin=False)

    result = world.run("example/demo")

    assert result.returncode != 0
    assert "administration" in result.stderr
    assert not [c for c in world.calls() if c.startswith(WRITES)]


@pytest.mark.parametrize(
    ("ignored", "label"),
    [
        ("ruleset", "default branch"),
        ("env", "release environment"),
        ("workflow", "workflow token"),
        ("scan", "secret scanning"),
        ("pvr", "private vulnerability reporting"),
        ("updates", "Dependabot security updates"),
    ],
)
def test_reports_a_setting_that_did_not_stick(world, ignored, label):
    result = world.run("example/demo", env={"FAKE_GH_IGNORE": ignored})

    assert result.returncode != 0
    failures = [line for line in result.stdout.splitlines() if line.startswith("FAIL")]
    assert any(label in line for line in failures), result.stdout


def test_takes_the_repository_from_the_origin_remote(world):
    result = world.run()

    assert result.returncode == 0, result.stdout + result.stderr
    assert "GET repos/example/demo" in world.calls()


def test_an_argument_overrides_the_origin_remote(world):
    result = world.run("other/name")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "GET repos/other/name" in world.calls()
    assert not [c for c in world.calls() if "example/demo" in c]
