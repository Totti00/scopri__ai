#!/bin/bash
# full.sh <framesDir> [range]: 2 workers, resumable (existing frames are skipped), one render at a time (lock)
H="$(cd "$(dirname "$0")" && pwd)"; export NODE_PATH=${NODE_PATH:-/opt/node22/lib/node_modules}; O="$1"; R="${2:-0-511}"
for w in 0 1; do node "$H/render.cjs" "$O" --frames $R --workers 2 --worker $w --skip > "$O.w$w.log" 2>&1 & done; wait
