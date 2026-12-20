package main

import (
	"encoding/csv"
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"sokoban-fruit-fly/internal/eval"
	"sokoban-fruit-fly/internal/features"
	"sokoban-fruit-fly/internal/readout"
	"sokoban-fruit-fly/internal/train"
)

// sweepRun is one value of one swept parameter; base runs keep every value
// from the configuration.
type sweepRun struct {
	Param string
	Value float64
	apply func(*train.Config)
}

// sweepRow is one (run, seed) result: the 5 evaluation indicators plus timing.
type sweepRow struct {
	Param              string  `json:"param"`
	Value              float64 `json:"value"`
	Seed               int64   `json:"seed"`
	SuccessRatePct     float64 `json:"success_rate_pct"`
	SeenPct            float64 `json:"seen_pct"`
	UnseenPct          float64 `json:"unseen_pct"`
	GapPct             float64 `json:"gap_pct"`
	AvgStepsSolved     float64 `json:"avg_steps_solved"`
	AvgStepsAll        float64 `json:"avg_steps_all"`
	EpisodesToConverge int     `json:"episodes_to_converge"`
	Converged          bool    `json:"converged"`
	DeltaSuccessPct    float64 `json:"delta_success_pct"`
	DeltaAvgReward     float64 `json:"delta_avg_reward"`
	EvalAvgReward      float64 `json:"eval_avg_reward"`
	ActiveFeatures     int     `json:"active_features"`
	TrainSeconds       float64 `json:"train_seconds"`
	RunDir             string  `json:"run_dir,omitempty"`
}

type sweepReport struct {
	NetworkMode string       `json:"network_mode"`
	TrainLevels []string     `json:"train_levels"`
	EvalLevels  []string     `json:"eval_levels"`
	Base        train.Config `json:"base"`
	Seeds       []int64      `json:"seeds"`
	Rows        []sweepRow   `json:"rows"`
}

func parseFloats(name, spec string) ([]float64, error) {
	var out []float64
	for _, part := range strings.Split(spec, ",") {
		part = strings.TrimSpace(part)
		if part == "" {
			continue
		}
		v, err := strconv.ParseFloat(part, 64)
		if err != nil {
			return nil, fmt.Errorf("-%s: %q is not a number", name, part)
		}
		out = append(out, v)
	}
	return out, nil
}

func parseSeeds(spec string, fallback int64) ([]int64, error) {
	if strings.TrimSpace(spec) == "" {
		return []int64{fallback}, nil
	}
	var out []int64
	for _, part := range strings.Split(spec, ",") {
		part = strings.TrimSpace(part)
		if part == "" {
			continue
		}
		v, err := strconv.ParseInt(part, 10, 64)
		if err != nil {
			return nil, fmt.Errorf("-seeds: %q is not an integer", part)
		}
		out = append(out, v)
	}
	return out, nil
}

// sweepRuns builds the one-factor-at-a-time run list.
func sweepRuns(includeBase bool, lrs, gammas, entropies, temps []float64) []sweepRun {
	var runs []sweepRun
	if includeBase {
		runs = append(runs, sweepRun{Param: "base", apply: func(*train.Config) {}})
	}
	add := func(param string, values []float64, set func(*train.Config, float64)) {
		for _, v := range values {
			v := v
			runs = append(runs, sweepRun{Param: param, Value: v, apply: func(c *train.Config) { set(c, v) }})
		}
	}
	add("learning_rate", lrs, func(c *train.Config, v float64) { c.LearningRate = v })
	add("gamma", gammas, func(c *train.Config, v float64) { c.Gamma = v })
	add("entropy_coef", entropies, func(c *train.Config, v float64) { c.EntropyCoef = v })
	add("temp_start", temps, func(c *train.Config, v float64) { c.TempStart = v })
	return runs
}

func sweepRunDir(root string, r sweepRun, seed int64) string {
	name := r.Param
	if r.Param != "base" {
		name += "_" + strconv.FormatFloat(r.Value, 'g', -1, 64)
	}
	return filepath.Join(root, name, fmt.Sprintf("seed%d", seed))
}

// sweepCommand retrains from scratch while changing one RL parameter per run
// and evaluates every run with the same 5 indicators as `fly eval`.
func sweepCommand(args []string) {
	cfgPath, appCfg, err := loadCommandConfig(args)
	if err != nil {
		fatal(err)
	}
	fs := flag.NewFlagSet("sweep", flag.ExitOnError)
	cf := common(fs, cfgPath, appCfg)
	tf := registerTrainFlags(fs, appCfg)
	lrSpec := fs.String("learning-rates", "", "comma-separated learning rates to test")
	gammaSpec := fs.String("gammas", "", "comma-separated discount factors to test")
	entropySpec := fs.String("entropy-coefs", "", "comma-separated entropy coefficients to test")
	tempSpec := fs.String("temp-starts", "", "comma-separated initial softmax temperatures to test (temp-end stays fixed)")
	seedSpec := fs.String("seeds", "", "comma-separated seeds; every run is repeated per seed (default: -seed)")
	evalSpec := fs.String("eval-levels", "all", "levels used for evaluation; levels not trained on measure generalization")
	includeBase := fs.Bool("include-base", false, "also run the unchanged base configuration (param=base)")
	saveRuns := fs.Bool("save-runs", true, "write training.json, checkpoint.json and evaluation.json per run under <output-dir>/<param>_<value>/seed<k>")
	convWindow := fs.Int("convergence-window", 20, "rolling window size for convergence detection (0=auto)")
	convTolerance := fs.Float64("convergence-tolerance", 5.0, "stability tolerance in percentage points for convergence")
	fs.Parse(args)

	lrs, err := parseFloats("learning-rates", *lrSpec)
	if err != nil {
		fatal(err)
	}
	gammas, err := parseFloats("gammas", *gammaSpec)
	if err != nil {
		fatal(err)
	}
	entropies, err := parseFloats("entropy-coefs", *entropySpec)
	if err != nil {
		fatal(err)
	}
	temps, err := parseFloats("temp-starts", *tempSpec)
	if err != nil {
		fatal(err)
	}
	seeds, err := parseSeeds(*seedSpec, *cf.seed)
	if err != nil {
		fatal(err)
	}
	runs := sweepRuns(*includeBase, lrs, gammas, entropies, temps)
	if len(runs) == 0 {
		fatal(fmt.Errorf("nothing to sweep: pass -learning-rates, -gammas, -entropy-coefs, -temp-starts or -include-base"))
	}
	trainLevels, err := loadLevels(*cf.levelsDir, *cf.level, *cf.levels)
	if err != nil {
		fatal(err)
	}
	evalLevels, err := loadLevels(*cf.levelsDir, *evalSpec, "")
	if err != nil {
		fatal(err)
	}
	trainNames := make([]string, len(trainLevels))
	for i, l := range trainLevels {
		trainNames[i] = l.Name
	}
	evalNames := make([]string, len(evalLevels))
	for i, l := range evalLevels {
		evalNames[i] = l.Name
	}
	if err := os.MkdirAll(*cf.out, 0755); err != nil {
		fatal(err)
	}

	// The connectome extractor is deterministic and expensive to load, so it is
	// shared by every run; the random lightweight network depends on the seed.
	extractors := map[int64]*features.Extractor{}
	extractorFor := func(seed int64) (*features.Extractor, error) {
		key := seed
		if *cf.mode != "lightweight" {
			key = 0
		}
		if f, ok := extractors[key]; ok {
			return f, nil
		}
		f, err := extractorForSeed(cf, seed)
		if err != nil {
			return nil, err
		}
		extractors[key] = f
		return f, nil
	}

	report := sweepReport{
		NetworkMode: *cf.mode,
		TrainLevels: trainNames,
		EvalLevels:  evalNames,
		Base:        tf.config(cf, *cf.seed),
		Seeds:       seeds,
	}
	total := len(runs) * len(seeds)
	n := 0
	for _, r := range runs {
		for _, seed := range seeds {
			n++
			cfg := tf.config(cf, seed)
			r.apply(&cfg)
			f, err := extractorFor(seed)
			if err != nil {
				fatal(err)
			}
			p := readout.NewMLP(f.Dimension(), *tf.hiddenDim, seed)
			start := time.Now()
			metrics, err := (&train.Trainer{Levels: trainLevels, Extractor: f.Extract, Policy: p, Config: cfg}).Fit()
			if err != nil {
				fatal(err)
			}
			trainSeconds := time.Since(start).Seconds()
			ev, err := eval.RunSuite(evalLevels, p, f, eval.SuiteOptions{
				Mode:                 *cf.mode,
				MaxSteps:             cfg.MaxSteps,
				TrainingMetrics:      metrics,
				TrainedLevels:        trainNames,
				ConvergenceWindow:    *convWindow,
				ConvergenceTolerance: *convTolerance,
				Seed:                 seed,
				MaxStateVisits:       cfg.MaxStateVisits,
			})
			if err != nil {
				fatal(err)
			}
			row := sweepRow{
				Param:              r.Param,
				Value:              r.Value,
				Seed:               seed,
				SuccessRatePct:     ev.SuccessRate.RatePct,
				SeenPct:            ev.Generalization.SeenSuccessRatePct,
				UnseenPct:          ev.Generalization.UnseenSuccessRatePct,
				GapPct:             ev.Generalization.GeneralizationGapPct,
				AvgStepsSolved:     ev.StepEfficiency.AvgStepsSolved,
				AvgStepsAll:        ev.StepEfficiency.AvgStepsAll,
				EpisodesToConverge: ev.Convergence.EpisodesToConverge,
				Converged:          ev.Convergence.Converged,
				DeltaSuccessPct:    ev.TrainingEffectiveness.DeltaSuccessPct,
				DeltaAvgReward:     ev.TrainingEffectiveness.DeltaAvgReward,
				EvalAvgReward:      ev.AvgReward,
				TrainSeconds:       trainSeconds,
			}
			if p.Normalizer != nil {
				row.ActiveFeatures = p.Normalizer.ActiveCount()
			}
			if *saveRuns {
				dir := sweepRunDir(*cf.out, r, seed)
				if err := train.WriteMetrics(dir, metrics); err != nil {
					fatal(err)
				}
				if err := p.Save(filepath.Join(dir, "checkpoint.json")); err != nil {
					fatal(err)
				}
				if err := eval.SaveReport(filepath.Join(dir, "evaluation.json"), ev); err != nil {
					fatal(err)
				}
				row.RunDir, _ = filepath.Rel(*cf.out, dir)
				row.RunDir = filepath.ToSlash(row.RunDir)
			}
			report.Rows = append(report.Rows, row)
			// Rewrite the outputs after every run so a long sweep keeps its results if interrupted.
			if err := writeSweep(*cf.out, report); err != nil {
				fatal(err)
			}
			fmt.Fprintf(os.Stderr, "[%d/%d] %s=%g seed=%d SR=%.1f%% seen=%.1f%% unseen=%.1f%% conv=%d (%.1fs)\n",
				n, total, r.Param, r.Value, seed, row.SuccessRatePct, row.SeenPct, row.UnseenPct,
				row.EpisodesToConverge, trainSeconds)
		}
	}
	fmt.Printf("sweep: %d runs written to %s\n", len(report.Rows),
		filepath.Join(*cf.out, "sweep.csv"))
}

func writeSweep(dir string, report sweepReport) error {
	b, err := json.MarshalIndent(report, "", "  ")
	if err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(dir, "sweep.json"), b, 0644); err != nil {
		return err
	}
	f, err := os.Create(filepath.Join(dir, "sweep.csv"))
	if err != nil {
		return err
	}
	defer f.Close()
	w := csv.NewWriter(f)
	_ = w.Write([]string{"param", "value", "seed", "success_rate_pct", "seen_pct", "unseen_pct", "gap_pct",
		"avg_steps_solved", "avg_steps_all", "episodes_to_converge", "converged", "delta_success_pct",
		"delta_avg_reward", "eval_avg_reward", "active_features", "train_seconds", "run_dir"})
	g := func(v float64) string { return strconv.FormatFloat(v, 'g', -1, 64) }
	for _, r := range report.Rows {
		_ = w.Write([]string{r.Param, g(r.Value), fmt.Sprint(r.Seed), g(r.SuccessRatePct), g(r.SeenPct),
			g(r.UnseenPct), g(r.GapPct), g(r.AvgStepsSolved), g(r.AvgStepsAll), fmt.Sprint(r.EpisodesToConverge),
			fmt.Sprint(r.Converged), g(r.DeltaSuccessPct), g(r.DeltaAvgReward), g(r.EvalAvgReward),
			fmt.Sprint(r.ActiveFeatures), g(r.TrainSeconds), r.RunDir})
	}
	w.Flush()
	return w.Error()
}
