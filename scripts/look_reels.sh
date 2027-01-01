#!/bin/bash
# look_reels.sh OUT ID...   One picture with a strip of every film (two films per row, 14 per picture: OUT_1.jpg ...), and size, length and loudness of each (OUT.txt). Look at every film before it goes into the line.
out=$1; shift; cd "$(dirname "$0")/.." || exit 1; s=$(mktemp -d); rm -f "$out"_[0-9]*.jpg "$out.txt"
one() { f="work/recipes/$1.mp4"; [ -s "$f" ] || { echo "$1 MISSING" >> "$3"; exit; }; d=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$f"); ffmpeg -nostdin -y -v error -i "$f" -vf "fps=8/$d:start_time=0,scale=120:-2,tile=8x1" -frames:v 1 -q:v 4 "$2/$1.jpg"
  echo "$1 $d $(ffmpeg -nostdin -hide_banner -i "$f" -af ebur128=peak=true -vn -f null - 2>&1 | grep -E '^ *(I|Peak):' | tail -2 | tr -s ' \n' ' ')" >> "$3"; }
export -f one; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'one "{}" "$0" "$1"' "$s" "$out.txt"
ids=("$@"); n=0
for ((i = 0; i < ${#ids[@]}; i += 14)); do n=$((n + 1)); in=(); for x in "${ids[@]:i:14}"; do [ -s "$s/$x.jpg" ] && in+=(-i "$s/$x.jpg"); done; c=$((${#in[@]} / 2)); [ $c -eq 0 ] && continue; [ $c -eq 1 ] && { cp "${in[1]}" "${out}_$n.jpg"; continue; }
  ffmpeg -nostdin -y -v error "${in[@]}" -filter_complex "$(for ((k = 0; k < c; k++)); do printf '[%d]scale=960:214[v%d];' $k $k; done)$(for ((k = 0; k < c; k++)); do printf '[v%d]' $k; done)xstack=inputs=$c:fill=black:layout=$(for ((k = 0; k < c; k++)); do [ $k -gt 0 ] && printf '|'; printf '%d_%d' $((k % 2 * 960)) $((k / 2 * 214)); done)" -q:v 4 "${out}_$n.jpg"; done
rm -rf "$s"; sort "$out.txt"
