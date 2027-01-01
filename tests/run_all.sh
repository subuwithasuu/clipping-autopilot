#!/bin/bash
# Every test at once, four at a time. The last line says how many passed. Push only when it ends with ", 0 failed".
cd "$(dirname "$0")/.." || exit 1; d=$(mktemp -d); PY=.venv/bin/python; [ -x $PY ] || PY=python3
one() { b=$(basename "$2" .py); if "$1" "$2" > "$3/$b.log" 2>&1; then echo ok > "$3/$b.ok"; else echo "FAILED $b"; tail -n 6 "$3/$b.log" | cut -c1-400; fi; }
export -f one; ls tests/test_*.py | xargs -P 4 -I{} bash -c 'one "$0" "{}" "$1"' "$PY" "$d"
all=$(ls tests/test_*.py | wc -l | tr -d ' '); good=$(ls "$d" | grep -c '\.ok$'); rm -rf "$d"; echo "$good passed, $((all - good)) failed"; [ "$all" = "$good" ]
