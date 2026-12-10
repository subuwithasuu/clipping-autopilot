#!/bin/bash
# Independent watchdog (meant for the ARM cron, every 30 min; NO Claude, does not need Actions to work): if the last 6 runs all failed before running any step
# ("job was not started": billing/spend limit) or no run started in >3 h, alert ONCE per 12 h. Channels in order: ntfy topic in ~/.watchdog_ntfy,
# SMTP file ~/.watchdog_smtp (SMTP_URL SMTP_USER SMTP_PASS MAIL_TO; mode 600), always ~/watchdog_alert.txt + a needs-you issue (an issue by the owner's own login does not mail).
set -u
REPO=subuwithasuu/clipping-autopilot; STAMP=$HOME/.watchdog_last; now=$(date +%s)
[ -f "$STAMP" ] && [ $((now - $(cat "$STAMP"))) -lt 43200 ] && exit 0
runs=$(gh run list -R $REPO --limit 6 --json databaseId,conclusion,createdAt 2>/dev/null) || runs=""
[ -z "$runs" ] && exit 0                                         # GitHub unreachable from here: not our alarm
why=$(python3 - "$runs" "$now" <<'P'
import json,sys,subprocess,datetime
r=json.loads(sys.argv[1]); now=int(sys.argv[2])
if not r: print("no workflow runs at all"); sys.exit()
last=max(datetime.datetime.fromisoformat(x["createdAt"].replace("Z","+00:00")).timestamp() for x in r)
if now-last>3*3600: print(f"no workflow run started for {int((now-last)/3600)} h"); sys.exit()
if all(x["conclusion"]=="failure" for x in r):
    n=0
    for x in r:
        j=json.loads(subprocess.run(["gh","run","view",str(x["databaseId"]),"-R","subuwithasuu/clipping-autopilot","--json","jobs"],capture_output=True,text=True).stdout or "{}").get("jobs",[])
        n+= all(not y.get("steps") for y in j)
    print("last 6 runs failed" + (" before running any step (Actions minutes/billing limit?)" if n>=4 else ""))
P
)
[ -z "$why" ] && exit 0
msg="Clipping autopilot watchdog: $why. Check https://github.com/$REPO/actions"
echo "$now" > "$STAMP"; echo "$(date -u +%FT%TZ) $msg" >> "$HOME/watchdog_alert.txt"
if [ -s "$HOME/.watchdog_ntfy" ]; then curl -s -d "$msg" "https://ntfy.sh/$(cat "$HOME/.watchdog_ntfy")" >/dev/null
elif [ -s "$HOME/.watchdog_smtp" ]; then
  . "$HOME/.watchdog_smtp"
  printf "From: %s\nTo: %s\nSubject: Clipping autopilot stalled\n\n%s\n" "$SMTP_USER" "$MAIL_TO" "$msg" | curl -s --ssl-reqd --url "$SMTP_URL" --user "$SMTP_USER:$SMTP_PASS" --mail-from "$SMTP_USER" --mail-rcpt "$MAIL_TO" -T - >/dev/null
fi
gh issue create -R $REPO --title "[Clipping] Watchdog: autopilot stalled" --body "$msg" --label needs-you >/dev/null 2>&1
