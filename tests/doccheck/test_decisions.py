"""Rule 7: decision records."""

import pytest

RECORD = "docs/decisions/0001-demo.md"


def record(number):
    return (
        f"# {number}: Other\n\n## Status\n\nAccepted\n\n## Context\n\nc\n\n"
        "## Decision\n\nd\n\n## Consequences\n\ne\n"
    )


@pytest.mark.parametrize("name", ["1-x.md", "0002_x.md", "0002.md", "notes.md"])
def test_bad_file_name(put, rules, name):
    put(f"docs/decisions/{name}", "# x\n")
    assert 7 in rules()


def test_duplicate_number(put, rules):
    put("docs/decisions/0001-other.md", record("0001"))
    assert 7 in rules()


@pytest.mark.parametrize("section", ["Status", "Context", "Decision", "Consequences"])
def test_missing_section(edit, rules, section):
    edit(RECORD, f"## {section}", "## Other")
    assert 7 in rules()


@pytest.mark.parametrize("status", ["Maybe", "Accepted on a day", "Superseded by 12"])
def test_bad_status(edit, rules, status):
    edit(RECORD, "## Status\n\nAccepted", f"## Status\n\n{status}")
    assert 7 in rules()


@pytest.mark.parametrize("status", ["Proposed", "Accepted", "Rejected", "Withdrawn"])
def test_each_plain_status_is_accepted(edit, rules, status):
    edit(RECORD, "## Status\n\nAccepted", f"## Status\n\n{status}")
    assert rules() == set()


def test_superseding_record_must_exist(edit, rules):
    edit(RECORD, "## Status\n\nAccepted", "## Status\n\nSuperseded by 0009")
    assert 7 in rules()


def test_superseding_record_that_exists(put, edit, rules):
    put("docs/decisions/0002-new.md", record("0002"))
    edit(RECORD, "## Status\n\nAccepted", "## Status\n\nSuperseded by 0002")
    assert rules() == set()
