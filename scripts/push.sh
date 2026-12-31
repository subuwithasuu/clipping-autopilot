#!/bin/bash
# Save what was committed, also when somebody else saves in the same second: four tries, each one joins the other side's work first (scripts/pull.sh).
for i in 1 2 3 4; do bash "$(dirname "$0")/pull.sh" && git push -q && exit 0; sleep "${PAUSE:-7}"; done
exit 1
