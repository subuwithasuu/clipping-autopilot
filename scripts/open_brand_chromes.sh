#!/bin/zsh
# Launch persistent real Chrome profiles per Parrot clipping brand with CDP ports (9331-9337).
# Real Chrome keeps macOS Keychain cookies intact; agents connect via CDP without touching cookies.
# Usage: ./scripts/open_brand_chromes.sh [brand|all]

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
BASE_DIR="$HOME/Library/Application Support/ClippingAutopilot/chrome-brands"
mkdir -p "$BASE_DIR"

open_brand() {
  local name="$1"
  local port="$2"
  local yt_url="$3"
  "$CHROME" \
    --user-data-dir="$BASE_DIR/$name" \
    --remote-debugging-port="$port" \
    --no-first-run \
    --no-default-browser-check \
    "$yt_url" \
    "https://www.instagram.com/accounts/edit/" \
    "https://www.facebook.com/" >/dev/null 2>&1 &
}

TARGET="${1:-all}"
case "$TARGET" in
  boardroom)    open_brand boardroom    9331 "https://studio.youtube.com/channel/UC6YkWpki6DvFlesfb4fsqzA/editing/profile" ;;
  startupstage) open_brand startupstage 9332 "https://studio.youtube.com/channel/UC2YF3ha-eCOzEtJXvoqjj_Q/editing/profile" ;;
  capitalbrief) open_brand capitalbrief 9333 "https://studio.youtube.com/channel/UCZSg1a7HnBEV5_LRgD0KFYA/editing/profile" ;;
  founderpitch) open_brand founderpitch 9334 "https://studio.youtube.com/channel/UCrIOZjJNXkVh_yjOPidkS4g/editing/profile" ;;
  ventureclip)  open_brand ventureclip  9335 "https://studio.youtube.com/channel/UCaMi_LJGOjSvSB3q4a-Y1kw/editing/profile" ;;
  pitchroom)    open_brand pitchroom    9336 "https://studio.youtube.com" ;;
  dealdesk)     open_brand dealdesk     9337 "https://studio.youtube.com/channel/UCr51fSwzrNXeGyMwM26VVzg/editing/profile" ;;
  all)
    open_brand boardroom    9331 "https://studio.youtube.com/channel/UC6YkWpki6DvFlesfb4fsqzA/editing/profile"
    open_brand startupstage 9332 "https://studio.youtube.com/channel/UC2YF3ha-eCOzEtJXvoqjj_Q/editing/profile"
    open_brand capitalbrief 9333 "https://studio.youtube.com/channel/UCZSg1a7HnBEV5_LRgD0KFYA/editing/profile"
    open_brand founderpitch 9334 "https://studio.youtube.com/channel/UCrIOZjJNXkVh_yjOPidkS4g/editing/profile"
    open_brand ventureclip  9335 "https://studio.youtube.com/channel/UCaMi_LJGOjSvSB3q4a-Y1kw/editing/profile"
    open_brand pitchroom    9336 "https://studio.youtube.com"
    open_brand dealdesk     9337 "https://studio.youtube.com/channel/UCr51fSwzrNXeGyMwM26VVzg/editing/profile"
    ;;
  *) echo "Unknown brand: $TARGET"; exit 1 ;;
esac
