#!/usr/bin/env bash
# Reproduce every experiment reported in the paper (seed 1, configs/default.json).
# Runs are sequential so that training/inference timings do not interfere.
# Usage: bash scripts/reproduce.sh [results-root]
#   CONFIG=path/to.json bash scripts/reproduce.sh ...   # use another config (default configs/default.json)
# The training split is the config's "level" value; every other parameter also comes from the config.
set -euo pipefail
cd "$(dirname "$0")/.."

ROOT="${1:-results/paper}"
CONFIG="${CONFIG:-configs/default.json}"
TRAIN_LEVELS=$(sed -n 's/^[[:space:]]*"level"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$CONFIG" | head -n 1)
if [ -z "$TRAIN_LEVELS" ]; then
	echo "reproduce.sh: no \"level\" value found in $CONFIG" >&2
	exit 1
fi
echo "config: $CONFIG | train levels: $TRAIN_LEVELS"
mkdir -p "$ROOT"
cp "$CONFIG" "$ROOT/config.json"

go vet ./...
go test ./... | tee "$ROOT/go_test.log"
go build -o fly.exe ./cmd/fly
FLY=./fly.exe

run() { # name, extra flags...
	local name="$1"; shift
	local out="$ROOT/$name"
	mkdir -p "$out"
	echo "=== train $name"
	local t0=$(date +%s%N)
	$FLY train -config "$CONFIG" "$@" -levels "$TRAIN_LEVELS" -output-dir "$out" | tee "$out/train_stdout.txt"
	local t1=$(date +%s%N)
	echo "{\"train_wall_ms\": $(( (t1 - t0) / 1000000 ))}" > "$out/timing.json"
	echo "=== eval $name"
	$FLY eval -config "$CONFIG" "$@" -levels all -train-levels "$TRAIN_LEVELS" -convergence-window 20 \
		-output-dir "$out" > "$out/eval_stdout.json" 2> "$out/eval_summary.txt"
	cat "$out/eval_summary.txt"
}

run connectome -network-mode connectome
run lw64 -network-mode lightweight -neurons 64
run lw1024 -network-mode lightweight -neurons 1024

echo "=== random baseline"
mkdir -p "$ROOT/random"
$FLY eval -config "$CONFIG" -random-only -random-episodes 100 -levels all -output-dir "$ROOT/random" \
	> "$ROOT/random/random_baseline.json"

echo "done: $ROOT"
