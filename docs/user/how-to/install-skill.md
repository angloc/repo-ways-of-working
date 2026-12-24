# Install the skill

You need the zip file of a [release](https://github.com/angloc/repo-ways-of-working/releases), named `repo-way-of-working_<version>.zip`. For Claude on the web or desktop, you also need code execution turned on. On an Enterprise plan, an owner must first turn on skills for the organisation.

## Claude on the web or desktop

1. Download the zip file. Do not unpack the file.
2. Open Plugins (claude.ai/plugins). Select "Add", then "Upload plugin", and choose the zip file. If your sidebar shows "Customize" instead, open Customize, then Skills, select "+", then "Create skill", then "Upload a skill".

The installation worked when `repo-way-of-working` appears in your list of skills and is turned on.

## Claude Code

1. Unpack the zip file into `~/.claude/skills/`, so that `~/.claude/skills/repo-way-of-working/SKILL.md` exists.
2. Start a new session.

The installation worked when `/skills` lists `repo-way-of-working`.

A skill that you turned on in Claude on the web also loads in Claude Code when you sign in with the same account. In that case, skip these two steps.

## Upgrade

Remove the old version, then install the new version.

## Remove

In Claude on the web or desktop, open the menu of the skill and select "Delete". In Claude Code, delete the directory `~/.claude/skills/repo-way-of-working/`.

Not verified: the steps use a graphical interface and need an external account.
