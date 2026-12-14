<p align="center">
  <a href="https://github.com/Realgagenichols/claude-restore/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/Realgagenichols/claude-restore/actions/workflows/ci.yml/badge.svg"></a>
  <a href="#"><img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white"></a>
  <a href="#"><img alt="macOS" src="https://img.shields.io/badge/platform-macOS-lightgrey?logo=apple"></a>
  <a href="#"><img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-2EA043"></a>
  <a href="https://github.com/Realgagenichols/claude-restore/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-8957E5"></a>
</p>

# claude-restore

**Get every open Claude Code session back after a reboot, OS update or crash.**

You have six terminals open, each one deep in a different Claude Code conversation. macOS
wants to update. `claude --continue` only brings back the *last* session per directory, and
the `--resume` picker means hunting down every conversation by hand.

`claude-restore` snapshots exactly which session is running where, and reopens all of them,
each in its own terminal window, in its original directory, with its original flags.

```console
$ claude-restore save
Saved 4 session(s) to ~/.claude-restore/snapshot.json
  api-3f             0b6c2c1e-…  ~/code/api
  api-9a             7d41e0b2-…  ~/code/api  --model opus
  web-12             c2f9a8d4-…  ~/code/web
  notes-77           5e8b1f03-…  ~/notes

# …reboot…

$ claude-restore restore
Snapshot from 2026-12-14T12:49:03: 4 session(s)
  opening: api-3f (~/code/api)
  opening: api-9a (~/code/api)
  opening: web-12 (~/code/web)
  opening: notes-77 (~/notes)
```

## Install

A single stdlib-only script. It runs on the `/usr/bin/python3` bundled with macOS, so a
Homebrew or `uv` upgrade can't break it.

```sh
git clone https://github.com/Realgagenichols/claude-restore.git
ln -s "$PWD/claude-restore/claude-restore" ~/.local/bin/claude-restore   # any dir on PATH
claude-restore install    # optional: autosave every 5 minutes via launchd
```

## Usage

| Command | What it does |
|---|---|
| `claude-restore save` | Snapshot the sessions running now |
| `claude-restore list` | Show the current snapshot |
| `claude-restore restore` | Reopen every snapshotted session that isn't already running |
| `claude-restore restore --dry-run` | Show what would open |
| `claude-restore restore --print` | Print `cd … && claude --resume …` lines instead of opening windows |
| `claude-restore restore --from FILE` | Restore an older snapshot from `~/.claude-restore/history/` |
| `claude-restore install [--interval N]` | Autosave every N seconds (default 300) with a LaunchAgent |
| `claude-restore uninstall` | Remove the LaunchAgent |

## How it works

Claude Code writes `~/.claude/sessions/<pid>.json` for each live interactive session, mapping
the process to its session ID and working directory. `save` reads those files and keeps
only the sessions whose process is still alive *and* whose start time matches the recorded
one, so a PID reused by an unrelated process is never mistaken for a session. It also records
the launch flags, dropping the ones that pick a session (`--resume`, `--continue`, …), so
`--model opus` and similar flags carry over.

`restore` opens a new [Ghostty](https://ghostty.org) window per session running
`claude [flags] --resume <id>` in the saved directory, and leaves a shell behind when you
`/exit`.

Safety properties:

- **An empty save never overwrites a snapshot.** Autosave firing right after a reboot, before
  you've reopened anything, can't wipe what you saved.
- **`restore` is idempotent.** Sessions that are already running are skipped.
- **History is kept.** The last 200 snapshots live in `~/.claude-restore/history/`.
- **Nothing leaves the machine.** Snapshots hold session IDs, paths and flags, never
  conversation content. Session IDs that aren't UUIDs are refused.

## Limitations

- **macOS only.** It relies on BSD `ps` and launchd.
- **Ghostty is the only terminal it opens windows in.** With any other terminal, use
  `restore --print` and paste the commands.
- **It reads Claude Code internals.** `~/.claude/sessions/` is an undocumented format and may
  change. `save` reports zero sessions rather than guessing if it does.
- **The autosave agent runs a copy** at `~/.claude-restore/claude-restore`, because macOS
  privacy rules stop launchd jobs from reading `~/Desktop` and `~/Documents`. Re-run
  `claude-restore install` after updating.

Not affiliated with Anthropic.

## Development

```sh
uvx ruff check .
uvx --python 3.9 --with pytest pytest -q
```

## License

[MIT](LICENSE)
