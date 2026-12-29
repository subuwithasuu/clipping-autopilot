#!/bin/bash
# Oracle ARM (cron, inside 16:30-04:30 IST): Content Rewards browser steps with the saved login cookies (~/cr_state.json).
# Needs ~/clipping-autopilot (git clone with a deploy key) and gh. Exit 2 from cr_helper = logged out: cr_status.json says so, health.py opens the needs-you issue,
# and the Mac helper exports fresh cookies when it is next open (scripts/export_cr_session.py).
set -u
export PATH=/usr/bin:/usr/local/bin:$PATH
cd ~/clipping-autopilot || exit 1
exec 9>/tmp/arm_cr.lock; flock -n 9 || exit 0
# Runs 24/7 for 4.8h posting cadence & <30 min Content Rewards link submission
git rebase --abort 2>/dev/null; git checkout -q main 2>/dev/null; git checkout -q -- state/ campaigns/ 2>/dev/null; bash scripts/pull.sh || exit 1   # clean tree: ARM only commits its own results at the end of each run
export CR_STATE=$HOME/cr_state.json
PY=$HOME/pw/bin/python
[ -f ~/yt_api.env ] && { set -a; . ~/yt_api.env; set +a; }
$PY scripts/oracle_4h8_runner.py || true
git add state/ campaigns/ && { git diff --cached --quiet || { git -c user.name=arm-cr -c user.email=arm-cr@users.noreply.github.com commit -qm "ARM: Content Rewards state" && bash scripts/pull.sh && git push -q; }; }
