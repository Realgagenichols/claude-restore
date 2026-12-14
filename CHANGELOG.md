# Changelog

Notable changes to `claude-restore`. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[semantic versioning](https://semver.org/).

## [Unreleased]

Nothing yet.

## [0.1.0] — 2026-12-14

### Added
- `save`, `list` and `restore` (with `--dry-run`, `--print` and `--from`).
- `install` / `uninstall` for a launchd agent that autosaves every 5 minutes.
- PID liveness check against Claude Code's recorded start time, so reused PIDs are ignored.
