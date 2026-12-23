#!/bin/bash
# Splits a render across W workers. Usage: render-parallel.sh <scene.html> <outDir> <workers> [render-frames options...]
# (pass --fps/--dur/--sub/--ss/--query as for render-frames.cjs; --from/--to/--step are set here)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; SCENE="$1"; OUT="$2"; W="$3"; shift 3
FPS=30; DUR=15; SUB=1
args=("$@"); for ((i=0;i<${#args[@]};i++)); do case "${args[$i]}" in --fps) FPS=${args[$((i+1))]};; --dur) DUR=${args[$((i+1))]};; --sub) SUB=${args[$((i+1))]};; esac; done
TOTAL=$(python3 -c "print(round($DUR*$FPS*$SUB))")
CH=$(( (TOTAL + W - 1) / W )); pids=()
for ((k=0;k<W;k++)); do
  F=$((k*CH)); T=$(( (k+1)*CH - 1 )); [ $T -ge $TOTAL ] && T=$((TOTAL-1)); [ $F -ge $TOTAL ] && break
  node "$HERE/render-frames.cjs" "$SCENE" "$OUT" "$@" --from $F --to $T > "$OUT.w$k.log" 2>&1 & pids+=($!)
done
fail=0; for p in "${pids[@]}"; do wait $p || fail=1; done
tail -n 1 "$OUT".w*.log; [ $fail = 0 ] || { echo "a worker failed: see $OUT.w*.log"; exit 1; }
