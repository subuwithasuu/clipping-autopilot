#!/usr/bin/env python3
"""This Mac, the server and GitHub write the same state files. Whoever pulls: every entry and row of both sides survives, no file breaks, nobody gets stuck.
Runs the real pull lines on throw-away git copies. No network."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import mac_helper as M  # noqa: E402

ARM = (R / "scripts" / "arm_cr.sh").read_text().splitlines()
ARM_START, ARM_END = (next(ln for ln in ARM if ln.startswith(w)) for w in ("git rebase --abort", "git add state/"))


def run(d, line):
    return subprocess.run(["bash", "-c", line], cwd=d, capture_output=True, text=True)


def queue(d):
    return {x["id"]: x["status"] for x in json.loads((d / "state/post_queue.json").read_text())}


def change(d, row, **new):
    f = d / "state/post_queue.json"
    q = [{**x, "status": new.pop(x["id"], x["status"])} for x in json.loads(f.read_text())]
    f.write_text(json.dumps([x for x in q if x["status"] != "removed"] + [{"id": k, "status": v} for k, v in new.items()], indent=1))
    with (d / "campaigns/x/posted.csv").open("a") as c:
        c.write(row + "\n")


def main():
    with tempfile.TemporaryDirectory() as t:
        hub, mac, arm = (Path(t) / n for n in ("hub", "mac", "arm"))
        run(t, "git init -q --bare -b main hub && git clone -q hub mac")
        for d in ("state", "campaigns/x", "scripts"):
            (mac / d).mkdir(parents=True)
        for f in (".gitattributes", "scripts/pull.sh", "scripts/push.sh", "scripts/merge_state.py"):
            if (R / f).exists():
                shutil.copy(R / f, mac / f)
        (mac / "state/post_queue.json").write_text(json.dumps([{"id": f"old{i}", "status": "ready"} for i in range(4)], indent=1))
        (mac / "campaigns/x/posted.csv").write_text("platform,url\n")
        save = "git add -A && git commit -qm x && git push -q origin HEAD:main"
        me = "git config user.name t; git config user.email t@t; "
        assert not run(mac, me + save).returncode
        run(t, "git clone -q hub arm"); run(arm, me)
        M.ROOT = mac

        change(arm, "instagram,s1", s1="new"); run(arm, save)
        change(mac, "instagram,m1", m1="mac_ready")                                  # not committed yet: the loop writes at any time
        r = M.git_pull()
        rows = (mac / "campaigns/x/posted.csv").read_text().split()
        assert not r.returncode and queue(mac) == {**{f"old{i}": "ready" for i in range(4)}, "s1": "new", "m1": "mac_ready"}, r.stderr
        assert sorted(rows[1:]) == ["instagram,m1", "instagram,s1"] and not run(mac, "git stash list").stdout, rows
        print("ok  the loop's new reel survives the helper's pull, the file stays whole")

        run(mac, save); run(arm, ARM_START)
        change(arm, "instagram,s2", s1="posted", old0="removed"); run(arm, save)
        change(mac, "instagram,m2", m1="mac_approved", m2="mac_ready", old1="posted"); run(mac, "git commit -qam x")
        assert not M.git_pull().returncode and not run(mac, "git push -q origin HEAD:main").returncode
        assert queue(mac) == {"old1": "posted", "old2": "ready", "old3": "ready", "s1": "posted", "m1": "mac_approved", "m2": "mac_ready"}, queue(mac)
        print("ok  what each side changed counts, removed entries stay removed")

        run(arm, ARM_START)
        change(mac, "instagram,m3", m3="mac_ready", old2="posted"); run(mac, save)
        change(arm, "instagram,s3", s3="new", old2="by the server")
        run(arm, ARM_END)
        for _ in range(2):                                                          # the next two runs of the server
            r = run(arm, ARM_START)
            assert not r.returncode, "the server is stuck"
        assert not M.git_pull().returncode and queue(mac) == queue(arm) and {"m3", "s3"} <= set(queue(mac)) and queue(mac)["old2"] == "by the server", queue(mac)
        rows = (mac / "campaigns/x/posted.csv").read_text().split()
        assert len(rows) == 7 == len(set(rows)), rows
        print("ok  the server never gets stuck. Both changed the same value: the one that pulls wins")

        # somebody else saves in the very second between our pull and our push: on 31 December a finished reel was lost that way
        change(mac, "instagram,m4", m4="mac_ready"); run(mac, "git add -A && git commit -qm x")
        hook = arm / ".git/hooks/pre-push"
        hook.write_text(f'#!/bin/bash\n[ -f "{t}/once" ] && exit 0\ntouch "{t}/once"; env -u GIT_DIR git -C "{mac}" push -q origin HEAD:main\n'); hook.chmod(0o755)
        change(arm, "instagram,s4", s4="finished"); run(arm, "git add -A && git commit -qm x")
        r = run(arm, "PAUSE=0 bash scripts/push.sh")
        assert not r.returncode and (Path(t) / "once").exists(), r.stderr
        assert not M.git_pull().returncode and {"m4", "s4"} <= set(queue(mac)), queue(mac)
        print("ok  two save at the same moment: both are kept")

    bare = [f.name for f in (*(R / ".github/workflows").glob("*.yml"), R / "scripts/arm_cr.sh") if "git push" in f.read_text()]
    assert not bare, f"these save with one try only, not through scripts/push.sh: {bare}"
    bare = [f.name for f in (*(R / ".github/workflows").glob("*.yml"), R / "scripts/arm_cr.sh", R / "scripts/mac_helper.py") if re.search(r'git pull|"git", "pull"|pull -q', f.read_text().split('"""', 2)[-1])]
    assert not bare, f"these still pull in their own way: {bare}"
    print("PROVEN: every machine pulls through scripts/pull.sh")


if __name__ == "__main__":
    main()
