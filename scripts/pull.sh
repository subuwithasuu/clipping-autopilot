#!/bin/bash
# This Mac, the server and GitHub all pull through this line, because all three write state/. state/*.json is joined entry by entry (scripts/merge_state.py),
# tables row by row (.gitattributes). In other files the machine that pulls wins.
exec git -c merge.state.driver='python3 scripts/merge_state.py %O %A %B' pull -q --rebase -X theirs --autostash
