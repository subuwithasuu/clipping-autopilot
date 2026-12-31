#!/usr/bin/env python3
"""One command keeps the loop on after its window closes and after a restart, and while it has no mail login the old GitHub alerts tell the owner.
A made-up home folder and stand-ins for launchctl, gh and Python: nothing is started, nothing is sent."""
import fcntl
import json
import os
import plistlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import alert_issues as I  # noqa: E402
import health as H  # noqa: E402


def main():
    with tempfile.TemporaryDirectory() as t:
        home, repo, calls = Path(t) / "home", Path(t) / "pro edit" / "repo", Path(t) / "calls"
        for d in (home / "Library/LaunchAgents", home / "lemo-opuscar/.venv/bin", repo / "deploy", repo / "logs", repo / "data/outbox", repo / "state", Path(t) / "bin"):
            d.mkdir(parents=True)
        shutil.copy(R / "start_autopilot.sh", repo); shutil.copy(R / "deploy/com.scalemindsetdaily.autopilot.plist", repo / "deploy")
        for f, name in ((home / "lemo-opuscar/.venv/bin/python", "python"), (Path(t) / "bin/launchctl", "launchctl"), (Path(t) / "bin/caffeinate", "caffeinate")):
            f.write_text(f'#!/bin/bash\necho "{name} $*" >> "{calls}"\n'); f.chmod(0o755)

        (repo / ".venv/bin").mkdir(parents=True)
        f = repo / ".venv/bin/python"; f.write_text(f'#!/bin/bash\nexec "{R}/.venv/bin/python" "$@"\n'); f.chmod(0o755)

        def start(*args):
            calls.write_text("")
            r = subprocess.run(["bash", str(repo / "start_autopilot.sh"), *args], capture_output=True, text=True, env={"HOME": str(home), "PATH": f"{t}/bin:/usr/bin:/bin"}, cwd="/")
            return r.stdout + r.stderr, calls.read_text().splitlines()

        agent = home / "Library/LaunchAgents/com.scalemindsetdaily.autopilot.plist"
        said, did = start()
        assert agent.exists() and f"launchctl load -w {agent}" in did and did[-1] == "python supervisor.py --status" and "close this window" in said, (said, did)
        line = plistlib.loads(agent.read_bytes())["ProgramArguments"][-1]
        assert "start_autopilot.sh --stay" in line and plistlib.loads(agent.read_bytes())["KeepAlive"] and plistlib.loads(agent.read_bytes())["ProcessType"] == "Interactive", line      # not the bare command: that one would switch itself on for ever
        assert start("--stay")[1][-1].startswith("caffeinate -s ") and "--stay" in (R / "deploy/clipping-autopilot.service").read_text()
        assert start("--yes", "reel-1")[1] == ["python core/approval.py --approve reel-1"]
        assert start("--no", "reel-1", "too slow")[1] == ["python core/approval.py --reject reel-1 too slow"]
        assert start("--pick", "boxabl")[1] == ["python core/campaigns.py --pick boxabl"]
        assert start("--once")[1] == ["python supervisor.py --once"]
        said, did = start("--stop")
        assert not agent.exists() and f"launchctl unload -w {agent}" in did and "off" in said, (said, did)
        print("ok  one command: on for good, off, pick, yes, no")

        # Google shows the mail password in four groups with spaces
        (repo / ".env").write_text("# mail\nOWNER_EMAIL = owner@example.com\nSMTP_PASS=abcd efgh ijkl mnop   # from Google\nOTHER='a & b; c'\n")
        f = home / "lemo-opuscar/.venv/bin/python"; was = f.read_text(); f.write_text(was + f'echo "$OWNER_EMAIL|$SMTP_PASS|$OTHER" >> "{calls}"\n')
        said, did = start("--status")
        assert did[-1] == "owner@example.com|abcd efgh ijkl mnop|a & b; c" and not said, (said, did)
        f.write_text(was)
        print("ok  .env: values may hold spaces")

        # the setup asks, then the loop goes on with what was just stored
        (repo / "scripts").mkdir(); ask = repo / "scripts/setup_owner.py"
        ask.write_text("raise SystemExit(1)\n")
        assert not any("launchctl load" in x for x in start("--setup")[1])                                # stopped half-way: nothing is switched on
        f.write_text(was + f'echo "$SMTP_PASS" >> "{calls}"\n')
        ask.write_text("open('.env', 'a').write('SMTP_PASS=new words\\n')\n")
        did = start("--setup")[1]
        assert any("launchctl load" in x for x in did) and did[-2:] == ["python supervisor.py --status", "new words"], did
        f.write_text(was); start("--stop")
        print("ok  setup: switches the loop on only after all answers")

        # what the health check on the Mac sees
        os.environ["HOME"] = str(home); H.ROOT, H.STATE = repo, repo / "state"
        ids = lambda: [i["id"] for i in H.loop_issues()]
        assert ids() == []                                                                                 # never used: silence
        c = sqlite3.connect(repo / "data/clipping.db"); c.execute("CREATE TABLE reels (id TEXT, status TEXT)"); c.execute("CREATE TABLE runs (job TEXT, fails INT, error TEXT)"); c.execute("INSERT INTO reels VALUES ('r1', 'waiting')"); c.commit()
        assert ids() == []                                                                                 # it was mailed
        (repo / "data/outbox/ask_r1.eml").write_text("x")
        assert ids() == ["loop-no-mail"]
        c.execute("UPDATE reels SET status='rejected'"); c.commit()
        assert ids() == []
        c.execute("INSERT INTO runs VALUES ('mail', 3, 'SMTPAuthenticationError: (535, no)')"); c.commit()
        assert ids() == ["loop-no-mail"] and "refused" in H.loop_issues()[0]["title"], H.loop_issues()     # no mail can tell the owner that mail is broken
        c.execute("UPDATE runs SET fails=0, error=''"); c.commit()
        assert ids() == []
        agent.write_text("x"); (repo / "logs/launchd.log").write_text("Cannot read the reel engine\n")
        assert ids() == ["loop-off"] and "Cannot read the reel engine" in H.loop_issues()[0]["detail"]
        with open(repo / "data/supervisor.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            assert ids() == []
        print("ok  health: says when reels wait but no mail can go out, and when the loop does not stay on")

        # an alert only this Mac can see: the run on GitHub must not close it as "fixed"
        I.ROOT, did = repo, []
        (repo / "state/health.json").write_text(json.dumps({"issues": []}))
        local = lambda *i: (repo / "state/health.local.json").write_text(json.dumps({"issues": [{"id": x, "who": "you", "title": x, "detail": "d", "fix": "f"} for x in i]}))
        open_ = []
        I.gh = lambda *a, **_k: did.append(a) or (json.dumps(open_) if a[:2] == ("issue", "list") else "")
        local("loop-off"); I.main()
        new = next(a for a in did if a[:2] == ("issue", "create")); body = new[new.index("--body") + 1]
        open_.append({"number": 7, "title": "loop-off", "body": body, "updatedAt": "2099-01-01T00:00:00Z"})
        closed = lambda: did.clear() or I.main() or any(a[:2] == ("issue", "close") for a in did)
        (repo / "state/health.local.json").unlink(); I.MAC = False                                      # GitHub or the server, which closed "Google refused the mail password" after 2.5 hours (29 Dec 2026)
        assert not closed(), did
        I.MAC = True; local()
        assert closed(), did
        print("PROVEN: a Mac-only alert stays open until the Mac says it is gone")


if __name__ == "__main__":
    main()
