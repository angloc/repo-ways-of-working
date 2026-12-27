"""Fixtures for the tests of protect-repository.sh: a temporary repository and a fake `gh`."""

import json
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FAKE_GH = Path(__file__).with_name("fake_gh.py")
# The tools that the script and the fake `gh` call. The tests run with only these on the PATH, so
# that a real `gh` of the machine never answers.
TOOLS = (
    "bash",
    "cp",
    "dirname",
    "env",
    "git",
    "grep",
    "id",
    "jq",
    "paste",
    "sed",
    "sort",
)

INITIAL_STATE = {
    "logged_in": True,
    "admin": True,
    "user": {"login": "owner", "id": 42},
    "security": {"secret_scanning": "disabled", "secret_scanning_push_protection": "disabled"},
    "rulesets": [],
    "environment": None,
    "workflow": "write",
    "pvr": False,
    "alerts": False,
    "security_updates": False,
}


def _executable(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class World:
    """A repository that holds the script and the ruleset files, and a fake GitHub."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.repo = base / "repo"
        self.bin = base / "bin"
        self.state_file = base / "state.json"
        self.log_file = base / "calls.log"
        self.script = self.repo / "scripts" / "protect-repository.sh"
        self.elsewhere = base / "elsewhere"
        self.tools = base / "tools"
        for directory in (
            self.bin,
            self.tools,
            self.repo / "scripts",
            self.repo / ".github",
            self.elsewhere,
        ):
            directory.mkdir(parents=True, exist_ok=True)
        for tool in TOOLS:
            found = shutil.which(tool)
            assert found, f"the tests need {tool}"
            (self.tools / tool).symlink_to(found)
        shutil.copy(ROOT / "scripts" / "protect-repository.sh", self.script)
        shutil.copytree(ROOT / ".github" / "rulesets", self.repo / ".github" / "rulesets")
        git = ["git", "-C", str(self.repo)]
        subprocess.run([*git, "init", "-q"], check=True)
        remote = "https://github.com/example/demo.git"
        subprocess.run([*git, "remote", "add", "origin", remote], check=True)
        _executable(self.bin / "gh", f"#!{sys.executable}\n" + FAKE_GH.read_text(encoding="utf-8"))
        _executable(self.bin / "sudo", '#!/bin/sh\nexec "$@"\n')
        self.log_file.touch()
        self.set_state()

    def set_state(self, **changes) -> None:
        self.state_file.write_text(json.dumps({**INITIAL_STATE, **changes}), encoding="utf-8")

    def state(self) -> dict:
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def calls(self) -> list[str]:
        return self.log_file.read_text(encoding="utf-8").splitlines()

    def remove_gh(self) -> None:
        """Take `gh` off the PATH and let a fake `apt-get install` put it back."""
        stash = self.base / "stash"
        stash.mkdir()
        shutil.move(self.bin / "gh", stash / "gh")
        _executable(
            self.bin / "apt-get",
            f'#!/bin/sh\ncase "$*" in *install*) cp "{stash}/gh" "{self.bin}/gh";; esac\n',
        )

    def run(self, *args: str, env=None, cwd=None) -> subprocess.CompletedProcess[str]:
        """Run the script with the environment of a Codespace: the integration token is set."""
        environment = {
            "PATH": f"{self.bin}:{self.tools}",
            "HOME": str(self.base),
            "GITHUB_TOKEN": "integration-token",
            "FAKE_GH_STATE": str(self.state_file),
            "FAKE_GH_LOG": str(self.log_file),
            **(env or {}),
        }
        return subprocess.run(
            ["bash", str(self.script), *args],
            cwd=cwd or self.elsewhere,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )


@pytest.fixture
def world(tmp_path: Path) -> World:
    return World(tmp_path)
