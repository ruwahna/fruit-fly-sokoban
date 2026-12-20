#!/usr/bin/env bash
# Re-run the greedy evaluation of already-trained checkpoints to record the action sequence per
# level (needed for Gambar 8) for results made before evaluation.json stored "actions".
# Nothing is retrained and the original files are not touched: each run gets <run>/replay/ with a
# copy of checkpoint.json and a new evaluation.json. The script then checks that the replayed
# success/steps per level equal the original evaluation (the greedy evaluation is deterministic).
#
# Usage: bash script2/replay_actions.sh <experiment-root> [models...]   (default models: connectome)
set -euo pipefail
cd "$(dirname "$0")/.."

ROOT="${1:?usage: bash script2/replay_actions.sh <experiment-root> [models...]}"
shift || true
MODELS=("${@:-connectome}")
CONFIG="$ROOT/config.json"
if [ ! -f "$CONFIG" ]; then
	echo "warning: $CONFIG not found; using configs/default.json (results only match if it is the same config)" >&2
	CONFIG=configs/default.json
fi
TRAIN_LEVELS=$(sed -n 's/^[[:space:]]*"level"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$CONFIG" | head -n 1)
go build -o fly.exe ./cmd/fly

for model in "${MODELS[@]}"; do
	case "$model" in
	connectome) FLAGS=(-network-mode connectome) ;;
	lw64) FLAGS=(-network-mode lightweight -neurons 64) ;;
	lw1024) FLAGS=(-network-mode lightweight -neurons 1024) ;;
	*) echo "unknown model $model" >&2; exit 1 ;;
	esac
	for run in "$ROOT/$model" "$ROOT/$model"/seed*; do
		[ -f "$run/checkpoint.json" ] || continue
		seed_flag=()
		case "$(basename "$run")" in seed*) seed_flag=(-seed "${run##*/seed}") ;; esac
		mkdir -p "$run/replay"
		cp "$run/checkpoint.json" "$run/replay/checkpoint.json"
		echo "=== replay $run"
		./fly.exe eval -config "$CONFIG" "${FLAGS[@]}" "${seed_flag[@]}" -levels all -train-levels "$TRAIN_LEVELS" \
			-output-dir "$run/replay" > "$run/replay/eval_stdout.json" 2> "$run/replay/eval_summary.txt"
		python - "$run/evaluation.json" "$run/replay/evaluation.json" <<'EOF'
import json, sys
a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
key = lambda r: (r["level"], r["success"], r["steps"], r.get("deadlock"), r.get("loop", False), r.get("timeout"))
same = sorted(map(key, a["results"])) == sorted(map(key, b["results"]))
print("  replay matches original evaluation:", "yes" if same else "NO - check config/seed")
sys.exit(0 if same else 1)
EOF
	done
done
