// Command connectome_stats prints the structural statistics of the compiled
// FLYGRAPH2 graph used in Table I and Figure 4(b) of the paper.
//
//	go run ./scripts/connectome_stats -graph-dir data/connectome > results/paper/connectome_stats.json
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"

	"sokoban-fruit-fly/internal/connectome"
)

type regionCount struct {
	Region  string  `json:"region"`
	Neurons int     `json:"neurons"`
	Percent float64 `json:"percent"`
}

type stats struct {
	Neurons            int           `json:"neurons"`
	Connections        int           `json:"connections"`
	AvgOutDegree       float64       `json:"avg_out_degree"`
	Regions            []regionCount `json:"regions"`
	SensorPoolSizes    []int         `json:"sensor_pool_sizes"`
	InterleavedSplits  [][2]int      `json:"interleaved_splits"`
	ReadoutNeurons     int           `json:"readout_neurons"`
	ReadoutClassCounts map[string]int `json:"readout_class_counts"`
}

func main() {
	dir := flag.String("graph-dir", "data/connectome", "directory containing graph.bin and meta.json")
	flag.Parse()
	g, meta, err := connectome.Load(*dir)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	// Region codes as assigned by regionCode in internal/connectome/build.go.
	names := []string{"other", "optic_lobe", "central_brain", "neck_descending_ascending", "ventral_nerve_cord"}
	counts := make([]int, len(names))
	for _, r := range g.Region {
		if int(r) < len(counts) {
			counts[r]++
		} else {
			counts[0]++
		}
	}
	s := stats{
		Neurons:            g.N,
		Connections:        len(g.Target),
		AvgOutDegree:       float64(len(g.Target)) / float64(g.N),
		ReadoutNeurons:     len(g.Readout),
		ReadoutClassCounts: map[string]int{},
	}
	for _, i := range []int{1, 2, 4, 3, 0} {
		s.Regions = append(s.Regions, regionCount{names[i], counts[i], 100 * float64(counts[i]) / float64(g.N)})
	}
	for _, p := range g.SensorPools {
		n := len(p)
		s.SensorPoolSizes = append(s.SensorPoolSizes, n)
		s.InterleavedSplits = append(s.InterleavedSplits, [2]int{(n + 1) / 2, n / 2})
	}
	for _, c := range meta.ReadoutClasses {
		s.ReadoutClassCounts[c]++
	}
	out, _ := json.MarshalIndent(s, "", "  ")
	fmt.Println(string(out))
}
