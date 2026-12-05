#!/bin/bash
# Oracle ARM (cron, inside 16:30-04:30 IST): Content Rewards browser steps with the saved login cookies (~/cr_state.json).
# Needs ~/clipping-autopilot (git clone with a deploy key) and gh. Exit 2 from cr_helper = logged out: cr_status.json says so, health.py opens the needs-you issue,
# and the Mac helper exports fresh cookies when it is next open (scripts/export_cr_session.py).
set -u
export PATH=/usr/bin:/usr/local/bin:$PATH
cd ~/clipping-autopilot || exit 1
exec 9>/tmp/arm_cr.lock; flock -n 9 || exit 0
H=$(TZ=Asia/Kolkata date +%H%M); { [ "$H" -ge 1630 ] || [ "$H" -lt 430 ]; } || exit 0     # window gate
git pull -q --rebase --autostash
export CR_STATE=$HOME/cr_state.json
PY=$HOME/pw/bin/python
$PY scripts/cr_helper.py drafts --headless
$PY scripts/post_next.py            # dispatches the cloud post workflow (IG+FB) when a clip is due and inside the US posting window
$PY scripts/cr_helper.py submit --headless
git add state/ && { git diff --cached --quiet || { git -c user.name=arm-cr -c user.email=arm-cr@users.noreply.github.com commit -qm "ARM: Content Rewards state" && git pull -q --rebase --autostash && git push -q; }; }
