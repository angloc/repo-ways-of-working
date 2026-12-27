"""A small in-memory GitHub behind the `gh` command, for the tests of protect-repository.sh.

The fake is the external process boundary. It keeps its state in the JSON file that
FAKE_GH_STATE names and appends one line to FAKE_GH_LOG for each call. FAKE_GH_IGNORE lists the
settings whose writes the fake accepts and discards, which models a setting that does not stick.
"""

import json
import os
import re
import subprocess
import sys


class NotFound(Exception):
    """The requested resource does not exist."""


def _parse(argv):
    path, method, body_path, jq, fields = argv[0], "GET", None, None, {}
    rest = argv[1:]
    i = 0
    while i < len(rest):
        arg = rest[i]
        if arg in ("--method", "-X"):
            method = rest[i + 1]
        elif arg == "--input":
            body_path = rest[i + 1]
        elif arg == "--jq":
            jq = rest[i + 1]
        elif arg in ("-f", "-F"):
            key, value = rest[i + 1].split("=", 1)
            fields[key] = value
        else:
            raise SystemExit(f"fake gh: unsupported argument {arg}")
        i += 2
    return path, method, body_path, jq, fields


def _read_body(body_path):
    if body_path is None:
        return None
    if body_path == "-":
        return json.loads(sys.stdin.read())
    with open(body_path, encoding="utf-8") as handle:
        return json.load(handle)


def _repository(state, tail, method, body, fields, ignore):
    if tail == "":
        if method == "PATCH" and "scan" not in ignore:
            for key, value in body["security_and_analysis"].items():
                state["security"][key] = value["status"]
        updates = "enabled" if state["security_updates"] else "disabled"
        settings = {**state["security"], "dependabot_security_updates": updates}
        security = {key: {"status": value} for key, value in settings.items()}
        return {"permissions": {"admin": state["admin"]}, "security_and_analysis": security}
    if tail == "/rulesets":
        if method == "POST":
            if "ruleset" not in ignore:
                next_id = max([r["id"] for r in state["rulesets"]], default=0) + 1
                state["rulesets"].append({**body, "id": next_id})
            return {}
        keys = ("id", "name", "enforcement", "target")
        return [{key: r[key] for key in keys} for r in state["rulesets"]]
    ruleset = re.fullmatch(r"/rulesets/(\d+)", tail)
    if ruleset:
        existing = next((r for r in state["rulesets"] if r["id"] == int(ruleset.group(1))), None)
        if existing is None:
            raise NotFound
        if method == "PUT" and "ruleset" not in ignore:
            existing.clear()
            existing.update({**body, "id": int(ruleset.group(1))})
        return existing
    if tail == "/environments/release":
        if method == "PUT" and "env" not in ignore:
            rule = {"type": "required_reviewers", "reviewers": body.get("reviewers", [])}
            state["environment"] = {"protection_rules": [rule] if rule["reviewers"] else []}
        if state["environment"] is None and method == "GET":
            raise NotFound
        return state["environment"] or {}
    if tail == "/actions/permissions/workflow":
        if method == "PUT" and "workflow" not in ignore:
            state["workflow"] = fields["default_workflow_permissions"]
        return {"default_workflow_permissions": state["workflow"]}
    if tail == "/private-vulnerability-reporting":
        if method == "PUT" and "pvr" not in ignore:
            state["pvr"] = True
        return {"enabled": state["pvr"]}
    if tail == "/vulnerability-alerts" and method == "PUT":
        state["alerts"] = True
        return {}
    if tail == "/automated-security-fixes" and method == "PUT":
        if "updates" not in ignore:
            state["security_updates"] = state["alerts"]
        return {}
    raise NotFound


def _api(state, argv):
    path, method, body_path, jq, fields = _parse(argv)
    body = _read_body(body_path)
    ignore = set(filter(None, os.environ.get("FAKE_GH_IGNORE", "").split(",")))
    if path == "user":
        return state["user"], jq
    match = re.fullmatch(r"repos/[^/]+/[^/]+(/.*)?", path)
    if not match:
        raise NotFound
    return _repository(state, match.group(1) or "", method, body, fields, ignore), jq


def _log(line):
    with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as handle:
        handle.write(line)


def main(argv):
    with open(os.environ["FAKE_GH_STATE"], encoding="utf-8") as handle:
        state = json.load(handle)
    if argv[:2] == ["auth", "status"]:
        _log("auth status\n")
        return 0 if state["logged_in"] else 1
    if argv[:2] == ["auth", "login"]:
        _log("auth login\n")
        state["logged_in"] = True
    elif argv[0] == "api":
        method = argv[argv.index("--method") + 1] if "--method" in argv else "GET"
        _log(f"{method} {argv[1]}\n")
        if os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"):
            _log("REJECTED integration token\n")
            print("gh: Resource not accessible by integration (HTTP 403)", file=sys.stderr)
            return 1
        if not state["logged_in"]:
            print("gh: To get started with GitHub CLI, please run: gh auth login", file=sys.stderr)
            return 4
        try:
            payload, jq = _api(state, argv[1:])
        except NotFound:
            print("gh: Not Found (HTTP 404)", file=sys.stderr)
            return 1
        if jq:
            result = subprocess.run(
                ["jq", "-r", jq], input=json.dumps(payload), text=True, capture_output=True
            )
            sys.stdout.write(result.stdout)
            sys.stderr.write(result.stderr)
            if result.returncode:
                return 5
        else:
            print(json.dumps(payload))
    else:
        return 2
    with open(os.environ["FAKE_GH_STATE"], "w", encoding="utf-8") as handle:
        json.dump(state, handle)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
