# Security Policy

## Reporting a vulnerability

Please report security issues privately through
[GitHub's private vulnerability reporting](https://github.com/Realgagenichols/claude-restore/security/advisories/new)
rather than opening a public issue. Expect an initial response within a week.

## What it touches

`claude-restore` runs locally and makes no network calls. It reads Claude Code's
`~/.claude/sessions/*.json` and `ps` output, writes snapshots to `~/.claude-restore/`, and
(with `install`) adds one per-user LaunchAgent. Snapshots hold session IDs, working-directory
paths and launch flags, never conversation content.

Issues worth reporting include anything that makes `restore` run a command other than
`claude [saved flags] --resume <id>` in the saved directory, for example shell injection through
a crafted path or session file.
