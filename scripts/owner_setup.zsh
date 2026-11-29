#!/bin/zsh
# One place for the owner-only setup steps. It opens each page for you, tells you what to click, takes the pasted
# value HIDDEN, saves it to GitHub Secrets (+ .env), and tests it. Nothing secret is printed or written to history.
#   zsh scripts/owner_setup.zsh          (menu)
#   zsh scripts/owner_setup.zsh youtube  (one step: meta | youtube | gemini | tick | wake)
cd "${0:A:h}/.." || exit 1
REPO=subuwithasuu/clipping-autopilot

hidden() {   # $1 = prompt; result in $REPLY_VALUE
  print -n "$1 (paste once, nothing shows, then Enter) > "
  read -rs REPLY_VALUE; print
  REPLY_VALUE="${REPLY_VALUE//[[:space:]]/}"
}
save_env() {  # name value
  [ -f .env ] || cp .env.example .env
  tmp=$(mktemp); grep -v "^$1=" .env > "$tmp"; print -r -- "$1=$2" >> "$tmp"; mv "$tmp" .env; chmod 600 .env
}
pause() { print -n "\n$1  Press Enter when done. "; read -r _; }

step_meta() {
  print "\n== 1. Let the autopilot read views (Instagram + Facebook) =="
  print "In the page that opens: app 'SMD Clip Poster' > User Token. Keep the ticked permissions and ADD:"
  print "  pages_read_engagement, read_insights, instagram_manage_insights, pages_show_list,"
  print "  instagram_manage_comments, pages_manage_engagement   (the last two let it reply to comments)"
  print "Click 'Generate Access Token', pick Scale Mindset Daily (Page + Instagram), click Allow."
  open "https://developers.facebook.com/tools/explorer/"
  pause "Then copy the token shown in the Access Token box."
  .venv/bin/python scripts/set_meta_secrets.py || return 1
  gh workflow run metrics.yml -R $REPO && print "Started a views run; the health check reports the result."
}

step_youtube() {
  print "\n== 2. YouTube views key (free) =="
  print "In the page that opens: pick or create a project (no billing needed), click ENABLE."
  open "https://console.cloud.google.com/apis/library/youtube.googleapis.com"
  pause "After it's enabled, the Credentials page opens next."
  print "Click '+ Create credentials' > 'API key'. Then 'Edit API key' > API restrictions > YouTube Data API v3 > Save."
  open "https://console.cloud.google.com/apis/credentials"
  hidden "Paste the API key"
  [ -z "$REPLY_VALUE" ] && { print "Nothing pasted."; return 1; }
  code=$(curl -s -o /dev/null -w '%{http_code}' \
    "https://www.googleapis.com/youtube/v3/videos?part=statistics&id=1fneEDp1Mlk&key=$REPLY_VALUE")
  if [[ $code != 200 ]]; then print "YouTube rejected it (HTTP $code). Wait 1 min after enabling and try again."; return 1; fi
  print -rn -- "$REPLY_VALUE" | gh secret set YOUTUBE_API_KEY -R $REPO && save_env YOUTUBE_API_KEY "$REPLY_VALUE"
  print "Saved YOUTUBE_API_KEY (tested OK)."; unset REPLY_VALUE
}

step_gemini() {
  print "\n== 3. A Gemini key just for clipping (so Pinterest and clipping don't share one free quota) =="
  print "In the page that opens: 'Create API key' > choose 'Create in new project' (call it clipping) > copy it."
  open "https://aistudio.google.com/apikey"
  hidden "Paste the NEW Gemini key"
  [ -z "$REPLY_VALUE" ] && { print "Nothing pasted."; return 1; }
  code=$(curl -s -o /dev/null -w '%{http_code}' -H "x-goog-api-key: $REPLY_VALUE" \
    "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1")
  if [[ $code != 200 ]]; then print "Gemini rejected it (HTTP $code)."; return 1; fi
  print -rn -- "$REPLY_VALUE" | gh secret set GEMINI_API_KEY -R $REPO && save_env GEMINI_API_KEY "$REPLY_VALUE"
  print "Saved GEMINI_API_KEY for clipping only (tested OK). Pinterest keeps its own key."; unset REPLY_VALUE
}

step_tick() {
  print "\n== 4. (Optional) Hourly outside timer =="
  print "a) In the GitHub page: name clip-tick, Repository access 'Only select' > clipping-autopilot,"
  print "   Permissions > Actions: Read and write. Generate, copy it."
  open "https://github.com/settings/personal-access-tokens/new"
  pause "Copied?"
  print "b) cron-job.org > Create cronjob:"
  print "   URL     https://api.github.com/repos/$REPO/actions/workflows/tick.yml/dispatches"
  print "   Every hour at minute 13. Advanced: method POST, body {\"ref\":\"main\"}, headers:"
  print "   Authorization: Bearer <paste token>   and   Accept: application/vnd.github+json"
  print "   Save, then 'Test run' (expect 204)."
  open "https://console.cron-job.org/jobs/create"
  pause "Saved and tested?"
}

step_wake() {
  print "\n== 5. Wake the Mac before posting time (fixes 'waiting: no connection' overnight) =="
  print "The posting task runs 04:35-08:35 IST (US evening). This makes the Mac wake at 04:20 every day."
  print "macOS asks for YOUR Mac password (typed by you, not stored anywhere)."
  sudo pmset repeat wakeorpoweron MTWRFSU 04:20:00 && pmset -g sched
  print "Also: System Settings > Battery/Energy > 'Wake for network access' ON, and keep the Claude app open (it"
  print "opens at login). Leave the Mac on the charger with the lid open, or plugged into a display."
}

case "$1" in
  meta) step_meta ;; youtube) step_youtube ;; gemini) step_gemini ;; tick) step_tick ;; wake) step_wake ;;
  *) print "Clipping autopilot: owner setup (about 10 min). Each step can be skipped with Ctrl+C and rerun later."
     step_meta; step_youtube; step_gemini; step_tick; step_wake
     print "\nAll done. Tell Claude 'done' and it will check everything." ;;
esac
