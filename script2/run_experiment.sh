#!/usr/bin/env bash
# Run one named experiment (percobaan) and build its tables and figures with matplotlib.
# Each experiment gets its own folder, so a new trial never overwrites an earlier one and the
# folders can be compared with script2/compare_experiments.py.
#
# Usage: bash script2/run_experiment.sh <nama-percobaan> [config.json]
#   e.g. bash script2/run_experiment.sh percobaan_a
#        cp configs/default.json configs/percobaan_b.json   # edit learning_rate, level split, ...
#        bash script2/run_experiment.sh percobaan_b configs/percobaan_b.json
#
# Environment (all optional):
#   RESULTS          parent folder                         (default results)
#   SEEDS            seeds per model                       (default "1")
#   MODELS           models to train                       (default "connectome lw64 lw1024"; "" = none)
#   RANDOM_EPISODES  random-policy episodes per level/seed (default 100)
#   TRAIN_FLAGS      extra flags for train and sweep       (e.g. "-episodes 300")
#   SWEEP            1 = also run the RL parameter sweep   (default 0; takes hours in connectome mode)
#   SWEEP_SEEDS      seeds per sweep value                 (default "1")
#   SWEEP_MODE       network mode of the sweep             (default connectome)
#   SWEEP_JOBS       sweep runs in parallel, one process per value (default 1; the simulation is
#                    single-threaded and a connectome process needs ~150 MB, so match it to cores and free RAM)
#   LEARNING_RATES, GAMMAS, ENTROPY_COEFS, TEMP_STARTS     sweep values (defaults: Tabel II)
#   PLOT             0 = skip script2/make_all.py at the end (default 1)
#   FORCE            1 = reuse an existing folder that was started with another config
#
# A run whose evaluation.json already exists is skipped, so an interrupted experiment can be resumed by
# running the same command again (the sweep always starts over).
#
# Output: <RESULTS>/<nama>/{experiment.json,config.json,levels.json,connectome_stats.json}
#         <RESULTS>/<nama>/<model>/seed<k>/...  random/seed<k>.json  sweep/  figures/
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="${1:?usage: bash script2/run_experiment.sh <nama-percobaan> [config.json]}"
CONFIG="${2:-configs/default.json}"
RESULTS="${RESULTS:-results}"
ROOT="$RESULTS/$NAME"
SEEDS="${SEEDS:-1}"
MODELS="${MODELS-connectome lw64 lw1024}"   # MODELS="" = train nothing (e.g. sweep only)
RANDOM_EPISODES="${RANDOM_EPISODES:-100}"
SWEEP="${SWEEP:-0}"
SWEEP_SEEDS="${SWEEP_SEEDS:-1}"
SWEEP_MODE="${SWEEP_MODE:-connectome}"
SWEEP_JOBS="${SWEEP_JOBS:-1}"
LEARNING_RATES="${LEARNING_RATES:-0.0005,0.001,0.005,0.01,0.05}"
GAMMAS="${GAMMAS:-0.90,0.95,0.99,0.999}"
ENTROPY_COEFS="${ENTROPY_COEFS:-0.0,0.01,0.05}"
TEMP_STARTS="${TEMP_STARTS:-1.0,2.0,3.0}"
read -r -a EXTRA <<< "${TRAIN_FLAGS:-}"

[ -f "$CONFIG" ] || { echo "config $CONFIG not found" >&2; exit 1; }
if [ -f "$ROOT/config.json" ] && ! cmp -s "$CONFIG" "$ROOT/config.json" && [ "${FORCE:-0}" != "1" ]; then
	echo "$ROOT already holds an experiment with a different config; choose another name or set FORCE=1" >&2
	exit 1
fi
TRAIN_LEVELS=$(sed -n 's/^[[:space:]]*"level"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$CONFIG" | head -n 1)
[ -n "$TRAIN_LEVELS" ] || { echo "no \"level\" value found in $CONFIG" >&2; exit 1; }
echo "experiment: $NAME | config: $CONFIG | train levels: $TRAIN_LEVELS | seeds: $SEEDS | models: $MODELS"
mkdir -p "$ROOT"
cp "$CONFIG" "$ROOT/config.json"

# Metadata so the experiment can be repeated exactly.
NAME="$NAME" CONFIG="$CONFIG" SEEDS="$SEEDS" MODELS="$MODELS" TRAIN_FLAGS="${TRAIN_FLAGS:-}" SWEEP="$SWEEP" \
SWEEP_SEEDS="$SWEEP_SEEDS" SWEEP_MODE="$SWEEP_MODE" LEARNING_RATES="$LEARNING_RATES" GAMMAS="$GAMMAS" \
ENTROPY_COEFS="$ENTROPY_COEFS" TEMP_STARTS="$TEMP_STARTS" RANDOM_EPISODES="$RANDOM_EPISODES" \
python - "$ROOT/experiment.json" <<'EOF'
import datetime, json, os, subprocess, sys
def git(*a):
    try:
        return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None
keys = ["NAME", "CONFIG", "SEEDS", "MODELS", "TRAIN_FLAGS", "SWEEP", "SWEEP_SEEDS", "SWEEP_MODE",
        "LEARNING_RATES", "GAMMAS", "ENTROPY_COEFS", "TEMP_STARTS", "RANDOM_EPISODES"]
meta = {k.lower(): os.environ.get(k, "") for k in keys}
meta.update(started_at=datetime.datetime.now().isoformat(timespec="seconds"),
            git_commit=git("rev-parse", "HEAD"), git_dirty=bool(git("status", "--porcelain")))
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
EOF

go vet ./...
go test ./... > "$ROOT/go_test.log"
go build -o fly.exe ./cmd/fly
FLY=./fly.exe

$FLY levels -config "$CONFIG" -levels all > "$ROOT/levels.json"
if [ -f data/connectome/graph.bin ]; then
	go run ./scripts/connectome_stats -graph-dir data/connectome > "$ROOT/connectome_stats.json"
else
	echo "warning: data/connectome/graph.bin not found; skipping connectome_stats.json" >&2
fi

model_flags() {
	case "$1" in
	connectome) echo "-network-mode connectome" ;;
	lw64) echo "-network-mode lightweight -neurons 64" ;;
	lw1024) echo "-network-mode lightweight -neurons 1024" ;;
	*) echo "unknown model $1" >&2; exit 1 ;;
	esac
}

for model in $MODELS; do
	read -r -a FLAGS <<< "$(model_flags "$model")"
	for seed in $SEEDS; do
		out="$ROOT/$model/seed$seed"
		if [ -f "$out/evaluation.json" ]; then
			echo "=== skip $model seed $seed (done)"
			continue
		fi
		mkdir -p "$out"
		echo "=== train $model seed $seed"
		t0=$(date +%s%N)
		$FLY train -config "$CONFIG" "${FLAGS[@]}" "${EXTRA[@]}" -seed "$seed" -levels "$TRAIN_LEVELS" \
			-output-dir "$out" | tee "$out/train_stdout.txt"
		t1=$(date +%s%N)
		echo "{\"train_wall_ms\": $(( (t1 - t0) / 1000000 ))}" > "$out/timing.json"
		echo "=== eval $model seed $seed"
		$FLY eval -config "$CONFIG" "${FLAGS[@]}" -seed "$seed" -levels all -train-levels "$TRAIN_LEVELS" \
			-convergence-window 20 -output-dir "$out" > "$out/eval_stdout.json" 2> "$out/eval_summary.txt"
		cat "$out/eval_summary.txt"
	done
done

echo "=== random baseline"
mkdir -p "$ROOT/random"
for seed in $SEEDS; do
	if [ -s "$ROOT/random/seed$seed.json" ] || [ -s "$ROOT/random/random_baseline.json" ]; then
		echo "=== skip random baseline seed $seed (done)"
		continue
	fi
	$FLY eval -config "$CONFIG" -random-only -random-episodes "$RANDOM_EPISODES" -seed "$seed" -levels all \
		-output-dir "$ROOT/random" > "$ROOT/random/seed$seed.json"
done

if [ "$SWEEP" = "1" ]; then
	SWEEP_COMMON=(-config "$CONFIG" -network-mode "$SWEEP_MODE" "${EXTRA[@]}" -levels "$TRAIN_LEVELS" -eval-levels all
		-seeds "$(echo "$SWEEP_SEEDS" | tr ' ' ',')")
	if [ "$SWEEP_JOBS" -le 1 ]; then
		echo "=== parameter sweep ($SWEEP_MODE, seeds: $SWEEP_SEEDS)"
		$FLY sweep "${SWEEP_COMMON[@]}" \
			-learning-rates "$LEARNING_RATES" -gammas "$GAMMAS" \
			-entropy-coefs "$ENTROPY_COEFS" -temp-starts "$TEMP_STARTS" \
			-output-dir "$ROOT/sweep"
	else
		# One `fly sweep` process per (parameter, value) in $ROOT/sweep/parts/<flag>_<value>/, at most
		# SWEEP_JOBS at a time; a part whose sweep.csv exists is skipped, then all parts are merged.
		echo "=== parameter sweep ($SWEEP_MODE, seeds: $SWEEP_SEEDS, $SWEEP_JOBS parallel jobs)"
		mkdir -p "$ROOT/sweep/parts"
		JOBS=()
		for v in ${LEARNING_RATES//,/ }; do JOBS+=("learning-rates $v"); done
		for v in ${GAMMAS//,/ }; do JOBS+=("gammas $v"); done
		for v in ${ENTROPY_COEFS//,/ }; do JOBS+=("entropy-coefs $v"); done
		for v in ${TEMP_STARTS//,/ }; do JOBS+=("temp-starts $v"); done
		for job in "${JOBS[@]}"; do
			read -r flag value <<< "$job"
			part="$ROOT/sweep/parts/${flag}_${value}"
			if [ -s "$part/sweep.csv" ] && [ "$(wc -l < "$part/sweep.csv")" -gt 1 ]; then
				echo "    skip $flag=$value (done)"
				continue
			fi
			while [ "$(jobs -rp | wc -l)" -ge "$SWEEP_JOBS" ]; do wait -n || true; done
			echo "    start $flag=$value"
			mkdir -p "$part"
			$FLY sweep "${SWEEP_COMMON[@]}" "-$flag" "$value" -output-dir "$part" > "$part/sweep.log" 2>&1 &
		done
		wait
		python - "$ROOT/sweep" <<'EOF2'
import csv, glob, json, os, sys
out = sys.argv[1]
header, rows, report = None, [], None
for part in sorted(glob.glob(os.path.join(out, "parts", "*", "sweep.csv"))):
    prefix = os.path.relpath(os.path.dirname(part), out).replace(os.sep, "/")
    with open(part, newline="", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
        fields = f.seek(0) or next(csv.reader(f))
    if not r:
        print("warning: empty sweep part", part, file=sys.stderr)
        continue
    header = header or fields
    for row in r:
        if row.get("run_dir"):
            row["run_dir"] = f"{prefix}/{row['run_dir']}"
    rows += r
    js = os.path.join(os.path.dirname(part), "sweep.json")
    if os.path.exists(js):
        data = json.load(open(js, encoding="utf-8"))
        for row in data.get("rows", []):
            if row.get("run_dir"):
                row["run_dir"] = f"{prefix}/{row['run_dir']}"
        if report is None:
            report = data
        else:
            report["rows"] += data.get("rows", [])
if header:
    with open(os.path.join(out, "sweep.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    if report is not None:
        with open(os.path.join(out, "sweep.json"), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
print(f"sweep: merged {len(rows)} runs into {out}/sweep.csv")
EOF2
	fi
fi

if [ "${PLOT:-1}" = "1" ]; then
	python script2/make_all.py "$ROOT"
fi
echo "done: $ROOT"
