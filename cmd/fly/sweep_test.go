package main

import (
	"path/filepath"
	"testing"

	"sokoban-fruit-fly/internal/train"
)

func TestSweepRunsOneFactorAtATime(t *testing.T) {
	runs := sweepRuns(true, []float64{0.01, 0.05}, []float64{0.9}, nil, []float64{3})
	if len(runs) != 5 {
		t.Fatalf("got %d runs, want 5 (base + 2 lr + 1 gamma + 1 temp)", len(runs))
	}
	base := train.Config{LearningRate: 0.001, Gamma: 0.999, EntropyCoef: 0.01, TempStart: 2}
	want := []train.Config{
		base,
		{LearningRate: 0.01, Gamma: 0.999, EntropyCoef: 0.01, TempStart: 2},
		{LearningRate: 0.05, Gamma: 0.999, EntropyCoef: 0.01, TempStart: 2},
		{LearningRate: 0.001, Gamma: 0.9, EntropyCoef: 0.01, TempStart: 2},
		{LearningRate: 0.001, Gamma: 0.999, EntropyCoef: 0.01, TempStart: 3},
	}
	for i, r := range runs {
		cfg := base
		r.apply(&cfg)
		if cfg != want[i] {
			t.Fatalf("run %d (%s=%g): got %+v, want %+v", i, r.Param, r.Value, cfg, want[i])
		}
	}
}

func TestSweepParsingAndDirs(t *testing.T) {
	vals, err := parseFloats("gammas", " 0.9, 0.99 ,")
	if err != nil || len(vals) != 2 || vals[1] != 0.99 {
		t.Fatalf("parseFloats = %v, %v", vals, err)
	}
	if _, err := parseFloats("gammas", "0.9,x"); err == nil {
		t.Fatal("expected an error for a non-number")
	}
	seeds, err := parseSeeds("", 7)
	if err != nil || len(seeds) != 1 || seeds[0] != 7 {
		t.Fatalf("parseSeeds fallback = %v, %v", seeds, err)
	}
	dir := sweepRunDir("out", sweepRun{Param: "learning_rate", Value: 0.001}, 3)
	if dir != filepath.Join("out", "learning_rate_0.001", "seed3") {
		t.Fatalf("sweepRunDir = %q", dir)
	}
}
