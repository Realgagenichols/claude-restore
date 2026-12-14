import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path

import pytest

_path = str(Path(__file__).parent / "claude-restore")
_loader = importlib.machinery.SourceFileLoader("claude_restore", _path)
_spec = importlib.util.spec_from_loader("claude_restore", _loader)
cr = importlib.util.module_from_spec(_spec)
_loader.exec_module(cr)


@pytest.mark.parametrize("argv,expected", [
    (["claude"], []),
    (["claude", "--resume"], []),
    (["claude", "--continue"], []),
    (["claude", "--resume", "abc-123", "--model", "opus"], ["--model", "opus"]),
    (["claude", "-r", "abc", "--dangerously-skip-permissions"], ["--dangerously-skip-permissions"]),
    (["claude", "--resume=abc", "-c"], []),
    (["claude", "--resume", "--verbose"], ["--verbose"]),
])
def test_strip_session_flags(argv, expected):
    assert cr.strip_session_flags(argv) == expected


def _write(d, pid, **kw):
    data = {"pid": pid, "sessionId": f"s{pid}", "cwd": "/tmp", "kind": "interactive", **kw}
    (d / f"{pid}.json").write_text(json.dumps(data))


def test_live_sessions_filters_dead_reused_and_noninteractive(tmp_path):
    me = os.getpid()
    real_start = cr._ps(me, "lstart")
    _write(tmp_path, me, procStart=real_start)                    # live, matches
    _write(tmp_path, 999999)                                       # dead pid
    (tmp_path / "x.json").write_text("not json")                   # garbage
    found = cr.live_sessions(tmp_path)
    assert [s["sessionId"] for s in found] == [f"s{me}"]

    _write(tmp_path, me, procStart="Thu Jan  1 00:00:00 1970")     # pid reused
    assert cr.live_sessions(tmp_path) == []

    _write(tmp_path, me, procStart=real_start, kind="sdk")         # not interactive
    assert cr.live_sessions(tmp_path) == []


def test_resume_command_quotes():
    s = {"sessionId": "abc", "cwd": "/a b", "args": ["--model", "opus"]}
    assert cr.resume_command(s) == "claude --model opus --resume abc"
    assert cr.shell_line(s) == "cd '/a b' && claude --model opus --resume abc"


def test_save_never_clobbers_with_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "SNAPSHOT", tmp_path / "snapshot.json")
    monkeypatch.setattr(cr, "STATE_DIR", tmp_path)
    monkeypatch.setattr(cr, "live_sessions", list)
    (tmp_path / "snapshot.json").write_text('{"keep": 1}')
    cr.save(quiet=True)
    assert json.loads((tmp_path / "snapshot.json").read_text()) == {"keep": 1}


LIVE = "11111111-1111-1111-1111-111111111111"
DEAD = "22222222-2222-2222-2222-222222222222"
GONE = "33333333-3333-3333-3333-333333333333"


def test_restore_skips_running_missing_and_invalid(tmp_path, monkeypatch, capsys):
    snap = tmp_path / "s.json"
    snap.write_text(json.dumps({"savedAt": "now", "sessions": [
        {"sessionId": LIVE, "cwd": str(tmp_path), "args": []},
        {"sessionId": DEAD, "cwd": str(tmp_path), "args": []},
        {"sessionId": GONE, "cwd": "/nonexistent/dir", "args": []},
        {"sessionId": "x; touch pwned", "cwd": str(tmp_path), "args": []},
    ]}))
    monkeypatch.setattr(cr, "live_sessions", lambda: [{"sessionId": LIVE}])
    cr.restore(snap, dry_run=False, print_only=True)
    out = capsys.readouterr().out
    assert f"--resume {DEAD}" in out
    assert f"--resume {LIVE}" not in out
    assert "missing directory" in out
    assert "invalid session id" in out
    commands = [line for line in out.splitlines() if line.startswith("cd ")]
    assert len(commands) == 1
    assert "pwned" not in commands[0]


@pytest.mark.regression
def test_ps_lstart_is_utc_regardless_of_local_tz(monkeypatch):
    # Claude writes procStart in UTC; a local-time lstart made every session look dead.
    import subprocess
    me = os.getpid()
    utc = subprocess.run(["ps", "-o", "lstart=", "-p", str(me)], capture_output=True,
                         text=True, check=True, env={**os.environ, "TZ": "UTC"}).stdout
    monkeypatch.setenv("TZ", "America/Denver")
    assert cr._norm_ws(cr._ps(me, "lstart")) == cr._norm_ws(utc)
