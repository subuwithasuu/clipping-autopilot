#!/bin/zsh
# Saves a key into .env without showing it on screen or in shell history, then tests it.
# Usage: zsh scripts/set_key.sh GEMINI_API_KEY
name="${1:-GEMINI_API_KEY}"
cd "${0:A:h}/.." || exit 1
[ -f .env ] || cp .env.example .env
print "Paste your $name ONCE (Cmd+V), then press Enter."
print -n "(Nothing shows while you paste. That's normal.) > "
read -rs key
print
key="${key//[[:space:]]/}"
# If it was pasted several times in a row, keep one copy.
for n in 2 3 4 5 6; do
  (( ${#key} % n == 0 )) || continue
  part="${key[1,$(( ${#key} / n ))]}"
  rep=""; for i in {1..$n}; do rep+="$part"; done
  [[ "$rep" == "$key" ]] && { key="$part"; break; }
done
if [ -z "$key" ]; then print "Nothing pasted. Run it again."; exit 1; fi
tmp=$(mktemp)
grep -v "^$name=" .env > "$tmp"
print -r -- "$name=$key" >> "$tmp"
mv "$tmp" .env && chmod 600 .env
print "Saved $name in .env (${#key} characters, value hidden)."
if [[ "$name" == GEMINI_API_KEY ]]; then
  code=$(curl -s -o /dev/null -w '%{http_code}' -H "x-goog-api-key: $key" \
    "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1")
  if [[ "$code" == 200 ]]; then print "TEST: Gemini accepted the key. All good, you can close this tab."
  else print "TEST: Gemini rejected this key (HTTP $code). Make a new one at aistudio.google.com/apikey and run this again."; fi
fi
unset key part rep
