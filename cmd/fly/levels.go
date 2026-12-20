package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"strings"
)

// levelInfo is one row of the dataset table (Tabel I): fixed properties of a
// level, independent of any training run.
type levelInfo struct {
	Name          string   `json:"name"`
	Width         int      `json:"width"`
	Height        int      `json:"height"`
	PlayableCells int      `json:"playable_cells"`
	Boxes         int      `json:"boxes"`
	Solved        bool     `json:"solved"`
	OptimalSteps  int      `json:"optimal_steps"`
	Solution      []string `json:"solution,omitempty"`
	Explored      int      `json:"explored_states"`
	Rows          []string `json:"rows"`
}

// levelsCommand prints level statistics, including the shortest solution
// length from breadth-first search, as JSON:
//
//	fly levels -levels all > results/paper/levels.json
func levelsCommand(args []string) {
	cfgPath, appCfg, err := loadCommandConfig(args)
	if err != nil {
		fatal(err)
	}
	fs := flag.NewFlagSet("levels", flag.ExitOnError)
	_ = fs.String("config", cfgPath, "path to JSON configuration file")
	levelsDir := fs.String("levels-dir", appCfg.LevelsDir, "directory containing Sokoban .txt level files")
	spec := fs.String("levels", "all", "comma-separated level names, .txt paths, or all")
	limit := fs.Int("solve-limit", 0, "maximum states explored per level by the BFS solver (0 = default)")
	fs.Parse(args)
	levels, err := loadLevels(*levelsDir, *spec, "")
	if err != nil {
		fatal(err)
	}
	out := make([]levelInfo, 0, len(levels))
	for _, l := range levels {
		b := l.Board
		sol := b.Solve(*limit)
		info := levelInfo{
			Name:          l.Name,
			Width:         b.Width,
			Height:        b.Height,
			PlayableCells: b.PlayableCells(),
			Boxes:         len(b.InitialBoxes),
			Solved:        sol.Solved,
			OptimalSteps:  -1,
			Explored:      sol.Explored,
			Rows:          strings.Split(b.Render(b.Start()), "\n"),
		}
		if sol.Solved {
			info.OptimalSteps = len(sol.Actions)
			for _, a := range sol.Actions {
				info.Solution = append(info.Solution, a.String())
			}
		}
		out = append(out, info)
	}
	v, _ := json.MarshalIndent(out, "", "  ")
	fmt.Println(string(v))
}
