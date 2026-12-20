package web

import (
	"context"
	"embed"
	"encoding/json"
	"fmt"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"

	"sokoban-fruit-fly/internal/config"
	"sokoban-fruit-fly/internal/connectome"
	"sokoban-fruit-fly/internal/eval"
	"sokoban-fruit-fly/internal/features"
	"sokoban-fruit-fly/internal/game"
	"sokoban-fruit-fly/internal/games/sokoban"
	"sokoban-fruit-fly/internal/readout"
	"sokoban-fruit-fly/internal/retina"
	"sokoban-fruit-fly/internal/train"
)

//go:embed static/*
var staticFiles embed.FS

// fallbackShapingScale is used when shaping is switched on from the browser but
// the loaded configuration has shaping disabled.
const fallbackShapingScale = 2.0

type Config struct {
	Addr            string
	GraphDir        string
	OutputDir       string
	Neurons         int
	Seed            int64
	ConnectomeTicks int
	// Defaults carries the CLI configuration (configs/default.json plus flag
	// overrides). Training, evaluation, and connectome encoding in the web UI
	// start from these values so they match `fly train` / `fly eval`.
	Defaults config.Config
}

// withDefaults fills every unset field of c with the values shipped in
// configs/default.json, so a Server built without a config file still trains
// with the same recipe as the CLI.
func withDefaults(c config.Config) config.Config {
	if c.NetworkMode == "" {
		c.NetworkMode = "lightweight"
	}
	if c.Episodes <= 0 {
		c.Episodes = 500
	}
	if c.MaxSteps <= 0 {
		c.MaxSteps = 200
	}
	if c.MaxStateVisits <= 0 {
		c.MaxStateVisits = 50
	}
	if c.LearningRate <= 0 {
		c.LearningRate = 0.01
	}
	if c.Gamma <= 0 {
		c.Gamma = 0.99
	}
	if c.BatchEpisodes <= 0 {
		c.BatchEpisodes = 9
	}
	if c.TempStart <= 0 && c.TempEnd <= 0 {
		c.TempStart, c.TempEnd = 2.0, 0.5
	}
	if c.ConnectomeTicks <= 0 {
		c.ConnectomeTicks = 48
	}
	if c.FeatureWindows <= 0 {
		c.FeatureWindows = 1
	}
	if c.StimulusCurrent <= 0 {
		c.StimulusCurrent = 0.5
	}
	if c.NeuronThreshold <= 0 {
		c.NeuronThreshold = 0.15
	}
	return c
}

type Server struct {
	cfg Config

	mu              sync.Mutex
	activeMode      string
	activeSeed      int64
	activeNeurons   int
	activeExtractor *features.Extractor
	activePolicy    *readout.Policy
	policyTrained   bool
	policySource    string
	trainedEpisodes int
	levelPolicies   map[string]*readout.Policy
	levelSources    map[string]string
	customLevels    map[string]sokoban.Board
	customOrder     []string
	customRaw       map[string]string
	lastMetrics     []train.Metric
	lastTrace       []train.TraceStep
	trainCancel     context.CancelFunc
	isTraining      bool

	connectomeAvailable bool
	connectomeMeta      *connectome.Meta
}

type LevelInfo struct {
	Name    string   `json:"name"`
	Width   int      `json:"width"`
	Height  int      `json:"height"`
	Boxes   int      `json:"boxes"`
	Targets int      `json:"targets"`
	Raw     string   `json:"raw"`
	Board   BoardDTO `json:"board"`
}

type BoardDTO struct {
	Width   int     `json:"width"`
	Height  int     `json:"height"`
	Walls   [][]int `json:"walls"`
	Targets [][]int `json:"targets"`
	Player  []int   `json:"player"`
	Boxes   [][]int `json:"boxes"`
}

type StateDTO struct {
	Player     []int    `json:"player"`
	Boxes      [][]int  `json:"boxes"`
	Width      int      `json:"width"`
	Height     int      `json:"height"`
	Won        bool     `json:"won"`
	Deadlocked bool     `json:"deadlocked"`
	Legal      []string `json:"legal"`
	BoxesOn    int      `json:"boxes_on_target"`
	TotalBoxes int      `json:"total_boxes"`
	Channels   struct {
		Wall   [][]int `json:"wall"`
		Target [][]int `json:"target"`
		Box    [][]int `json:"box"`
		Player [][]int `json:"player"`
	} `json:"channels"`
}

func NewServer(cfg Config) *Server {
	if cfg.Addr == "" {
		cfg.Addr = ":8080"
	}
	if cfg.GraphDir == "" {
		cfg.GraphDir = "data/connectome"
	}
	if cfg.OutputDir == "" {
		cfg.OutputDir = "results"
	}
	if cfg.Neurons <= 0 {
		cfg.Neurons = 64
	}
	if cfg.Seed == 0 {
		cfg.Seed = 1
	}
	if cfg.ConnectomeTicks <= 0 {
		cfg.ConnectomeTicks = 48
	}
	zeroDefaults := cfg.Defaults == (config.Config{})
	cfg.Defaults = withDefaults(cfg.Defaults)
	if zeroDefaults {
		// No CLI config supplied: use the built-in recipe, which is the
		// shipped default.json (shaping + feature normalization on).
		cfg.Defaults.ShapingScale = fallbackShapingScale
		cfg.Defaults.NormalizeFeatures = true
		cfg.Defaults.NormalizeAdvantage = true
		cfg.Defaults.EntropyCoef = 0.01
	}
	cfg.Defaults.ConnectomeTicks = cfg.ConnectomeTicks
	cfg.Defaults.Neurons = cfg.Neurons
	cfg.Defaults.Seed = cfg.Seed

	s := &Server{
		cfg:           cfg,
		activeMode:    "lightweight",
		activeSeed:    cfg.Seed,
		activeNeurons: cfg.Neurons,
		policySource:  "Belum dilatih (inisialisasi acak/nol)",
		levelPolicies: map[string]*readout.Policy{},
		levelSources:  map[string]string{},
		customLevels:  map[string]sokoban.Board{},
		customRaw:     map[string]string{},
	}

	// Detect connectome availability without forcing heavy load at startup.
	graphPath := filepath.Join(cfg.GraphDir, "graph.bin")
	metaPath := filepath.Join(cfg.GraphDir, "meta.json")
	if _, err := os.Stat(graphPath); err == nil {
		if b, err := os.ReadFile(metaPath); err == nil {
			var meta connectome.Meta
			if json.Unmarshal(b, &meta) == nil {
				s.connectomeAvailable = true
				s.connectomeMeta = &meta
			}
		}
	}

	// Initialize default lightweight extractor + policy.
	s.activeExtractor = features.New(cfg.Seed, cfg.Neurons)
	s.activePolicy = readout.New(s.activeExtractor.Dimension())

	// Auto-load checkpoint if present and dimension matches.
	ckptPath := filepath.Join(cfg.OutputDir, "checkpoint.json")
	if p, err := readout.Load(ckptPath); err == nil {
		if p.Dimension == s.activeExtractor.Dimension() {
			s.activePolicy = p
			s.policyTrained = true
			s.policySource = ckptPath
		}
	}

	return s
}

func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("/api/status", s.handleStatus)
	mux.HandleFunc("/api/levels", s.handleLevels)
	mux.HandleFunc("/api/levels/generate", s.handleGenerateLevel)
	mux.HandleFunc("/api/checkpoints", s.handleCheckpoints)
	mux.HandleFunc("/api/model/predict", s.handlePredict)
	mux.HandleFunc("/api/model/load-checkpoint", s.handleLoadCheckpoint)
	mux.HandleFunc("/api/model/reset", s.handleResetPolicy)
	mux.HandleFunc("/api/eval", s.handleEval)
	mux.HandleFunc("/api/train/stream", s.handleTrainStream)
	mux.HandleFunc("/api/train/stop", s.handleTrainStop)
	mux.HandleFunc("/api/train/last", s.handleTrainLast)

	sub, err := fs.Sub(staticFiles, "static")
	if err != nil {
		panic(err)
	}
	fileServer := http.FileServer(http.FS(sub))
	mux.Handle("/", fileServer)
	return mux
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func writeErr(w http.ResponseWriter, status int, msg string) {
	writeJSON(w, status, map[string]string{"error": msg})
}

func (s *Server) getExtractorLocked(mode string, seed int64, neurons int) (*features.Extractor, error) {
	if mode == "" {
		mode = s.activeMode
	}
	if neurons <= 0 {
		neurons = s.cfg.Neurons
	}
	if seed == 0 {
		seed = s.cfg.Seed
	}
	if s.activeExtractor != nil && s.activeMode == mode && s.activeSeed == seed && s.activeNeurons == neurons {
		return s.activeExtractor, nil
	}
	var ex *features.Extractor
	var err error
	if mode == "connectome" {
		g, _, loadErr := connectome.Load(s.cfg.GraphDir)
		if loadErr != nil {
			return nil, fmt.Errorf("gagal memuat connectome dari %s: %w", s.cfg.GraphDir, loadErr)
		}
		d := s.cfg.Defaults
		ex, err = features.NewConnectomeWithOptions(g, retina.ConnectomeOptions{
			Ticks:           s.cfg.ConnectomeTicks,
			Windows:         d.FeatureWindows,
			StimulusCurrent: float32(d.StimulusCurrent),
			Threshold:       float32(d.NeuronThreshold),
		})
		if err != nil {
			return nil, err
		}
	} else if mode == "lightweight" {
		ex = features.New(seed, neurons)
	} else {
		return nil, fmt.Errorf("mode jaringan tidak dikenal: %q", mode)
	}

	s.activeMode = mode
	s.activeSeed = seed
	s.activeNeurons = neurons
	s.activeExtractor = ex

	if s.activePolicy == nil || s.activePolicy.Dimension != ex.Dimension() {
		s.activePolicy = readout.New(ex.Dimension())
		s.policyTrained = false
		s.trainedEpisodes = 0
		s.policySource = "Belum dilatih (dimensi berubah)"
	}
	return ex, nil
}

func (s *Server) checkpointPath(mode, level string) string {
	return filepath.Join(s.cfg.OutputDir, "checkpoints", mode, level+".json")
}

func policyKey(mode, level string) string {
	return mode + ":" + level
}

// resolvePolicyLocked returns the best policy for (mode, level) with dimension dim:
// 1) In-memory per-level policy, 2) On-disk per-level checkpoint, 3) activePolicy if matching dim, 4) fresh policy.
func (s *Server) resolvePolicyLocked(mode, level string, dim int) (*readout.Policy, bool, string) {
	key := policyKey(mode, level)
	if p, ok := s.levelPolicies[key]; ok && p.Dimension == dim {
		return p, true, s.levelSources[key]
	}
	diskPath := s.checkpointPath(mode, level)
	if p, err := readout.Load(diskPath); err == nil && p.Dimension == dim {
		s.levelPolicies[key] = p
		src := fmt.Sprintf("Checkpoint tersimpan: %s", diskPath)
		s.levelSources[key] = src
		return p, true, src
	}
	if s.activePolicy != nil && s.policyTrained && s.activePolicy.Dimension == dim {
		return s.activePolicy, true, s.policySource
	}
	return readout.New(dim), false, fmt.Sprintf("Belum ada model tersimpan untuk %s (%s)", level, mode)
}

func (s *Server) listSavedCheckpoints(mode string) []map[string]any {
	out := []map[string]any{}
	dir := filepath.Join(s.cfg.OutputDir, "checkpoints", mode)
	entries, err := os.ReadDir(dir)
	if err != nil {
		return out
	}
	for _, e := range entries {
		if e.IsDir() || filepath.Ext(e.Name()) != ".json" {
			continue
		}
		lvl := e.Name()[:len(e.Name())-len(".json")]
		info, _ := e.Info()
		modTime := ""
		if info != nil {
			modTime = info.ModTime().Format("2006-01-02 15:04:05")
		}
		out = append(out, map[string]any{
			"level":    lvl,
			"mode":     mode,
			"path":     filepath.Join(dir, e.Name()),
			"modified": modTime,
		})
	}
	return out
}

func (s *Server) handleCheckpoints(w http.ResponseWriter, r *http.Request) {
	mode := r.URL.Query().Get("network_mode")
	if mode == "" {
		s.mu.Lock()
		mode = s.activeMode
		s.mu.Unlock()
	}
	writeJSON(w, http.StatusOK, map[string]any{
		"network_mode": mode,
		"checkpoints":  s.listSavedCheckpoints(mode),
	})
}

func (s *Server) handleStatus(w http.ResponseWriter, r *http.Request) {
	s.mu.Lock()
	defer s.mu.Unlock()
	ckptPath := filepath.Join(s.cfg.OutputDir, "checkpoint.json")
	_, ckptErr := os.Stat(ckptPath)
	resp := map[string]any{
		"network_mode":         s.activeMode,
		"neurons":              s.activeNeurons,
		"seed":                 s.activeSeed,
		"feature_dimension":    s.activeExtractor.Dimension(),
		"policy_trained":       s.policyTrained,
		"policy_source":        s.policySource,
		"trained_episodes":     s.trainedEpisodes,
		"is_training":          s.isTraining,
		"checkpoint_exists":    ckptErr == nil,
		"checkpoint_path":      ckptPath,
		"saved_checkpoints":    s.listSavedCheckpoints(s.activeMode),
		"connectome_available": s.connectomeAvailable,
		"output_dir":           s.cfg.OutputDir,
		"defaults":             s.defaultsDTO(),
	}
	if s.connectomeMeta != nil {
		resp["connectome_meta"] = map[string]any{
			"neurons":     s.connectomeMeta.Neurons,
			"connections": s.connectomeMeta.Connections,
		}
	}
	writeJSON(w, http.StatusOK, resp)
}

// defaultsDTO exposes the CLI defaults so the browser forms start from the
// same values as `fly train` / `fly eval`.
func (s *Server) defaultsDTO() map[string]any {
	d := s.cfg.Defaults
	return map[string]any{
		"network_mode":        d.NetworkMode,
		"neurons":             d.Neurons,
		"seed":                d.Seed,
		"episodes":            d.Episodes,
		"max_steps":           d.MaxSteps,
		"max_state_visits":    d.MaxStateVisits,
		"learning_rate":       d.LearningRate,
		"gamma":               d.Gamma,
		"shaping_scale":       d.ShapingScale,
		"normalize_features":  d.NormalizeFeatures,
		"top_k_features":      d.TopKFeatures,
		"normalize_advantage": d.NormalizeAdvantage,
		"batch_episodes":      d.BatchEpisodes,
		"entropy_coef":        d.EntropyCoef,
		"temp_start":          d.TempStart,
		"temp_end":            d.TempEnd,
		"hidden_dim":          d.HiddenDim,
		"connectome_ticks":    d.ConnectomeTicks,
		"feature_windows":     d.FeatureWindows,
		"stimulus_current":    d.StimulusCurrent,
		"neuron_threshold":    d.NeuronThreshold,
	}
}

func boardToDTO(b sokoban.Board) BoardDTO {
	st := b.Start()
	dto := BoardDTO{
		Width:   b.Width,
		Height:  b.Height,
		Walls:   make([][]int, 0, len(b.Walls)),
		Targets: make([][]int, 0, len(b.Targets)),
		Player:  []int{st.Player.Row, st.Player.Col},
		Boxes:   make([][]int, 0, len(st.Boxes)),
	}
	for p := range b.Walls {
		dto.Walls = append(dto.Walls, []int{p.Row, p.Col})
	}
	for p := range b.Targets {
		dto.Targets = append(dto.Targets, []int{p.Row, p.Col})
	}
	for _, p := range st.Boxes {
		dto.Boxes = append(dto.Boxes, []int{p.Row, p.Col})
	}
	return dto
}

func (s *Server) loadBoard(name string) (sokoban.Board, error) {
	s.mu.Lock()
	if b, ok := s.customLevels[name]; ok {
		s.mu.Unlock()
		return b, nil
	}
	s.mu.Unlock()
	return sokoban.Load(name)
}

func (s *Server) handleGenerateLevel(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	var req GenerateLevelRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeErr(w, http.StatusBadRequest, "invalid json: "+err.Error())
		return
	}
	if req.Width == 0 {
		req.Width = 7
	}
	if req.Height == 0 {
		req.Height = 6
	}
	if req.Boxes == 0 {
		req.Boxes = 1
	}
	if req.WallCount == 0 {
		req.WallCount = 4
	}
	if req.Seed == 0 {
		req.Seed = time.Now().UnixNano()
	}

	b, raw, minSteps, err := generateSolvableLevel(req)
	if err != nil {
		writeErr(w, http.StatusUnprocessableEntity, err.Error())
		return
	}

	s.mu.Lock()
	name := fmt.Sprintf("random%02d", len(s.customOrder)+1)
	s.customLevels[name] = b
	s.customRaw[name] = raw
	s.customOrder = append(s.customOrder, name)
	s.mu.Unlock()

	writeJSON(w, http.StatusOK, map[string]any{
		"name":      name,
		"width":     b.Width,
		"height":    b.Height,
		"boxes":     len(b.InitialBoxes),
		"targets":   len(b.Targets),
		"walls":     req.WallCount,
		"min_steps": minSteps,
		"seed":      req.Seed,
		"raw":       raw,
		"board":     boardToDTO(b),
	})
}

func (s *Server) handleLevels(w http.ResponseWriter, r *http.Request) {
	names := sokoban.LevelNames()
	out := make([]LevelInfo, 0, len(names)+len(s.customOrder))
	for _, name := range names {
		b, err := sokoban.Load(name)
		if err != nil {
			continue
		}
		out = append(out, LevelInfo{
			Name:    name,
			Width:   b.Width,
			Height:  b.Height,
			Boxes:   len(b.InitialBoxes),
			Targets: len(b.Targets),
			Raw:     b.Render(b.Start()),
			Board:   boardToDTO(b),
		})
	}
	s.mu.Lock()
	for _, name := range s.customOrder {
		b := s.customLevels[name]
		out = append(out, LevelInfo{
			Name:    name,
			Width:   b.Width,
			Height:  b.Height,
			Boxes:   len(b.InitialBoxes),
			Targets: len(b.Targets),
			Raw:     s.customRaw[name],
			Board:   boardToDTO(b),
		})
	}
	s.mu.Unlock()
	writeJSON(w, http.StatusOK, map[string]any{"levels": out})
}

type PredictRequest struct {
	Level       string  `json:"level"`
	Player      []int   `json:"player"`
	Boxes       [][]int `json:"boxes"`
	NetworkMode string  `json:"network_mode"`
	Neurons     int     `json:"neurons"`
	Seed        int64   `json:"seed"`
}

func (s *Server) handlePredict(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	var req PredictRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeErr(w, http.StatusBadRequest, "invalid json: "+err.Error())
		return
	}
	b, err := s.loadBoard(req.Level)
	if err != nil {
		writeErr(w, http.StatusBadRequest, err.Error())
		return
	}
	st := b.Start()
	if len(req.Player) == 2 {
		st.Player = game.Position{Row: req.Player[0], Col: req.Player[1]}
	}
	if len(req.Boxes) > 0 {
		boxes := make([]game.Position, len(req.Boxes))
		for i, bp := range req.Boxes {
			if len(bp) == 2 {
				boxes[i] = game.Position{Row: bp[0], Col: bp[1]}
			}
		}
		st.Boxes = boxes
	}

	s.mu.Lock()
	ex, err := s.getExtractorLocked(req.NetworkMode, req.Seed, req.Neurons)
	if err != nil {
		s.mu.Unlock()
		writeErr(w, http.StatusBadRequest, err.Error())
		return
	}
	mode := s.activeMode
	pol, trained, source := s.resolvePolicyLocked(mode, req.Level, ex.Dimension())
	s.mu.Unlock()

	x, err := ex.Extract(b, st)
	if err != nil {
		writeErr(w, http.StatusInternalServerError, err.Error())
		return
	}

	legal := train.Legal(b, st)
	legalNames := make([]string, len(legal))
	for i, a := range legal {
		legalNames[i] = a.String()
	}

	resp := map[string]any{
		"level":          req.Level,
		"network_mode":   mode,
		"policy_trained": trained,
		"policy_source":  source,
		"won":            b.Won(st),
		"deadlocked":     b.Deadlocked(st),
		"legal":          legalNames,
		"feature_dim":    len(x),
		"value":          pol.Value(x),
	}

	// Send a compact sample of the feature vector for visualization (max 64 values).
	sample := x
	if len(sample) > 64 {
		// Downsample evenly into 64 buckets.
		bucket := make([]float64, 64)
		stride := float64(len(x)) / 64.0
		for i := 0; i < 64; i++ {
			start := int(float64(i) * stride)
			end := int(float64(i+1) * stride)
			if end <= start {
				end = start + 1
			}
			if end > len(x) {
				end = len(x)
			}
			sum := 0.0
			for j := start; j < end; j++ {
				sum += x[j]
			}
			bucket[i] = sum / float64(end-start)
		}
		sample = bucket
	}
	resp["features_sample"] = sample

	if len(legal) > 0 {
		probs, err := pol.Probs(x, legal)
		if err != nil {
			writeErr(w, http.StatusInternalServerError, err.Error())
			return
		}
		best := legal[0]
		for _, a := range legal {
			if probs[a] > probs[best] {
				best = a
			}
		}
		resp["probs"] = map[string]float64{
			"UP":    probs[game.Up],
			"DOWN":  probs[game.Down],
			"LEFT":  probs[game.Left],
			"RIGHT": probs[game.Right],
		}
		resp["chosen_action"] = best.String()
	} else {
		resp["probs"] = map[string]float64{"UP": 0, "DOWN": 0, "LEFT": 0, "RIGHT": 0}
		resp["chosen_action"] = ""
	}

	writeJSON(w, http.StatusOK, resp)
}

func (s *Server) handleLoadCheckpoint(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	ckptPath := filepath.Join(s.cfg.OutputDir, "checkpoint.json")
	p, err := readout.Load(ckptPath)
	if err != nil {
		writeErr(w, http.StatusNotFound, "checkpoint tidak ditemukan di "+ckptPath+": "+err.Error())
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.activeExtractor.Dimension() != p.Dimension {
		writeErr(w, http.StatusBadRequest, fmt.Sprintf("dimensi checkpoint (%d) tidak cocok dengan mode jaringan aktif (%s, dimensi %d)", p.Dimension, s.activeMode, s.activeExtractor.Dimension()))
		return
	}
	s.activePolicy = p
	s.policyTrained = true
	s.policySource = ckptPath
	writeJSON(w, http.StatusOK, map[string]any{
		"ok":        true,
		"source":    ckptPath,
		"dimension": p.Dimension,
	})
}

func (s *Server) handleResetPolicy(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	s.activePolicy = readout.New(s.activeExtractor.Dimension())
	s.policyTrained = false
	s.trainedEpisodes = 0
	s.policySource = "Direset (belum dilatih)"
	writeJSON(w, http.StatusOK, map[string]any{"ok": true})
}

func (s *Server) handleTrainStop(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	s.mu.Lock()
	cancel := s.trainCancel
	s.mu.Unlock()
	if cancel != nil {
		cancel()
	}
	writeJSON(w, http.StatusOK, map[string]any{"ok": true})
}

func (s *Server) handleTrainLast(w http.ResponseWriter, r *http.Request) {
	s.mu.Lock()
	defer s.mu.Unlock()
	writeJSON(w, http.StatusOK, map[string]any{
		"metrics": s.lastMetrics,
		"trace":   s.lastTrace,
	})
}

type EvalRequest struct {
	NetworkMode          string  `json:"network_mode"`
	Neurons              int     `json:"neurons"`
	Seed                 int64   `json:"seed"`
	MaxSteps             int     `json:"max_steps"`
	Levels               string  `json:"levels"`
	TrainedLevels        string  `json:"trained_levels"`
	ConvergenceWindow    int     `json:"convergence_window"`
	ConvergenceTolerance float64 `json:"convergence_tolerance"`
	RandomEpisodes       int     `json:"random_episodes"`
	SaveReport           bool    `json:"save_report"`
}

func (s *Server) handleEval(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost && r.Method != http.MethodGet {
		writeErr(w, http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	req := EvalRequest{
		MaxSteps:             s.cfg.Defaults.MaxSteps,
		Levels:               "all",
		ConvergenceTolerance: 5.0,
	}
	if r.Method == http.MethodPost && r.Body != nil {
		_ = json.NewDecoder(r.Body).Decode(&req)
	} else {
		req.NetworkMode = r.URL.Query().Get("network_mode")
		req.Neurons = parseIntParam(r, "neurons", s.cfg.Neurons)
		req.Seed = parseInt64Param(r, "seed", s.cfg.Seed)
		req.MaxSteps = parseIntParam(r, "max_steps", s.cfg.Defaults.MaxSteps)
		if lvls := r.URL.Query().Get("levels"); lvls != "" {
			req.Levels = lvls
		}
		req.TrainedLevels = r.URL.Query().Get("trained_levels")
		req.ConvergenceWindow = parseIntParam(r, "convergence_window", 0)
		req.ConvergenceTolerance = parseFloatParam(r, "convergence_tolerance", 5.0)
		req.RandomEpisodes = parseIntParam(r, "random_episodes", 0)
		req.SaveReport = r.URL.Query().Get("save_report") == "true"
	}
	if req.MaxSteps <= 0 {
		req.MaxSteps = s.cfg.Defaults.MaxSteps
	}
	if strings.TrimSpace(req.Levels) == "" {
		req.Levels = "all"
	}

	var evalLevels []train.Level
	if strings.EqualFold(strings.TrimSpace(req.Levels), "all") {
		for _, name := range sokoban.LevelNames() {
			if b, err := sokoban.Load(name); err == nil {
				evalLevels = append(evalLevels, train.Level{Name: name, Board: b})
			}
		}
	} else {
		for _, raw := range strings.Split(req.Levels, ",") {
			name := strings.TrimSpace(raw)
			if name == "" {
				continue
			}
			b, err := s.loadBoard(name)
			if err != nil {
				writeErr(w, http.StatusBadRequest, err.Error())
				return
			}
			evalLevels = append(evalLevels, train.Level{Name: name, Board: b})
		}
	}
	if len(evalLevels) == 0 {
		writeErr(w, http.StatusBadRequest, "tidak ada level evaluasi yang valid")
		return
	}

	s.mu.Lock()
	ex, err := s.getExtractorLocked(req.NetworkMode, req.Seed, req.Neurons)
	if err != nil {
		s.mu.Unlock()
		writeErr(w, http.StatusBadRequest, err.Error())
		return
	}
	mode := s.activeMode
	var pol *readout.Policy
	ckptSource := s.policySource
	if s.activePolicy != nil && s.policyTrained && s.activePolicy.Dimension == ex.Dimension() {
		pol = clonePolicy(s.activePolicy)
	} else {
		diskCkpt := filepath.Join(s.cfg.OutputDir, "checkpoint.json")
		if loaded, lerr := readout.Load(diskCkpt); lerr == nil && loaded.Dimension == ex.Dimension() {
			pol = loaded
			ckptSource = diskCkpt
		} else {
			pol = readout.New(ex.Dimension())
			ckptSource = "belum dilatih"
		}
	}
	var trainingMetrics []train.Metric
	if len(s.lastMetrics) > 0 {
		trainingMetrics = append([]train.Metric(nil), s.lastMetrics...)
	}
	s.mu.Unlock()

	if len(trainingMetrics) == 0 {
		if loaded, lerr := eval.LoadTrainingMetrics(filepath.Join(s.cfg.OutputDir, "training.json")); lerr == nil {
			trainingMetrics = loaded
		}
	}

	var trainedLevels []string
	for _, raw := range strings.Split(req.TrainedLevels, ",") {
		if name := strings.TrimSpace(raw); name != "" {
			trainedLevels = append(trainedLevels, name)
		}
	}

	seed := req.Seed
	if seed == 0 {
		seed = s.cfg.Seed
	}
	report, err := eval.RunSuite(evalLevels, pol, ex, eval.SuiteOptions{
		Mode:                 mode,
		Checkpoint:           ckptSource,
		MaxSteps:             req.MaxSteps,
		TrainingMetrics:      trainingMetrics,
		TrainedLevels:        trainedLevels,
		ConvergenceWindow:    req.ConvergenceWindow,
		ConvergenceTolerance: req.ConvergenceTolerance,
		RandomEpisodes:       req.RandomEpisodes,
		Seed:                 seed,
		MaxStateVisits:       s.cfg.Defaults.MaxStateVisits,
	})
	if err != nil {
		writeErr(w, http.StatusInternalServerError, err.Error())
		return
	}
	if req.SaveReport {
		if err := os.MkdirAll(s.cfg.OutputDir, 0755); err == nil {
			_ = eval.SaveReport(filepath.Join(s.cfg.OutputDir, "evaluation.json"), report)
		}
	}
	writeJSON(w, http.StatusOK, report)
}

func parseIntParam(r *http.Request, key string, def int) int {
	v := r.URL.Query().Get(key)
	if v == "" {
		return def
	}
	n, err := strconv.Atoi(v)
	if err != nil {
		return def
	}
	return n
}

func parseFloatParam(r *http.Request, key string, def float64) float64 {
	v := r.URL.Query().Get(key)
	if v == "" {
		return def
	}
	f, err := strconv.ParseFloat(v, 64)
	if err != nil {
		return def
	}
	return f
}

func parseInt64Param(r *http.Request, key string, def int64) int64 {
	v := r.URL.Query().Get(key)
	if v == "" {
		return def
	}
	n, err := strconv.ParseInt(v, 10, 64)
	if err != nil {
		return def
	}
	return n
}

// trainParams are the knobs of one training run. They default to the same
// values the CLI reads from configs/default.json, so a run started from the
// browser matches `fly train` unless the user changes a field.
type trainParams struct {
	Episodes int
	MaxSteps int
	Seed     int64
	Neurons  int
	Cfg      train.Config
	Hidden   int
}

func parseBoolParam(r *http.Request, key string, def bool) bool {
	v := strings.ToLower(strings.TrimSpace(r.URL.Query().Get(key)))
	switch v {
	case "true", "1", "on", "yes":
		return true
	case "false", "0", "off", "no":
		return false
	}
	return def
}

func (s *Server) parseTrainParams(r *http.Request) trainParams {
	d := s.cfg.Defaults
	episodes := parseIntParam(r, "episodes", d.Episodes)
	if episodes < 1 {
		episodes = 1
	}
	if episodes > 100000 {
		episodes = 100000
	}
	maxSteps := parseIntParam(r, "max_steps", d.MaxSteps)
	if maxSteps < 5 {
		maxSteps = 5
	}
	seed := parseInt64Param(r, "seed", s.cfg.Seed)
	neurons := parseIntParam(r, "neurons", s.cfg.Neurons)

	shapingScale := d.ShapingScale
	if q := r.URL.Query().Get("shaping"); q != "" {
		if parseBoolParam(r, "shaping", shapingScale > 0) {
			if shapingScale <= 0 {
				shapingScale = fallbackShapingScale
			}
		} else {
			shapingScale = 0
		}
	}
	shapingScale = parseFloatParam(r, "shaping_scale", shapingScale)

	return trainParams{
		Episodes: episodes,
		MaxSteps: maxSteps,
		Seed:     seed,
		Neurons:  neurons,
		Hidden:   parseIntParam(r, "hidden_dim", d.HiddenDim),
		Cfg: train.Config{
			Episodes:           episodes,
			MaxSteps:           maxSteps,
			MaxStateVisits:     parseIntParam(r, "max_state_visits", d.MaxStateVisits),
			LearningRate:       parseFloatParam(r, "lr", d.LearningRate),
			Gamma:              parseFloatParam(r, "gamma", d.Gamma),
			Seed:               seed,
			Neurons:            neurons,
			ShapingScale:       shapingScale,
			NormalizeFeatures:  parseBoolParam(r, "normalize_features", d.NormalizeFeatures),
			TopKFeatures:       parseIntParam(r, "top_k_features", d.TopKFeatures),
			NormalizeAdvantage: parseBoolParam(r, "normalize_advantage", d.NormalizeAdvantage),
			BatchEpisodes:      parseIntParam(r, "batch_episodes", d.BatchEpisodes),
			EntropyCoef:        parseFloatParam(r, "entropy_coef", d.EntropyCoef),
			TempStart:          parseFloatParam(r, "temp_start", d.TempStart),
			TempEnd:            parseFloatParam(r, "temp_end", d.TempEnd),
		},
	}
}

// resolveTrainLevels accepts a level name, a comma-separated list, or "all"
// (built-in levels plus generated random levels).
func (s *Server) resolveTrainLevels(spec string) ([]train.Level, error) {
	var levels []train.Level
	seen := map[string]bool{}
	add := func(name string, b sokoban.Board) {
		if !seen[name] {
			seen[name] = true
			levels = append(levels, train.Level{Name: name, Board: b})
		}
	}
	for _, raw := range strings.Split(spec, ",") {
		name := strings.TrimSpace(raw)
		if name == "" {
			continue
		}
		if strings.EqualFold(name, "all") {
			for _, n := range sokoban.LevelNames() {
				if b, err := sokoban.Load(n); err == nil {
					add(n, b)
				}
			}
			s.mu.Lock()
			for _, n := range s.customOrder {
				add(n, s.customLevels[n])
			}
			s.mu.Unlock()
			continue
		}
		b, err := s.loadBoard(name)
		if err != nil {
			return nil, err
		}
		add(name, b)
	}
	if len(levels) == 0 {
		return nil, fmt.Errorf("at least one level must be specified")
	}
	return levels, nil
}

// handleTrainStream trains with train.Trainer, the exact code path used by
// `fly train`, and streams every episode to the browser over SSE.
func (s *Server) handleTrainStream(w http.ResponseWriter, r *http.Request) {
	flusher, ok := w.(http.Flusher)
	if !ok {
		writeErr(w, http.StatusInternalServerError, "streaming not supported")
		return
	}

	levelName := strings.TrimSpace(r.URL.Query().Get("level"))
	if levelName == "" {
		levelName = "level01"
	}
	mode := r.URL.Query().Get("network_mode")
	if mode == "" {
		mode = s.cfg.Defaults.NetworkMode
	}
	if mode == "" {
		mode = "lightweight"
	}
	params := s.parseTrainParams(r)
	save := parseBoolParam(r, "save", false)
	resume := parseBoolParam(r, "resume", false)

	levels, err := s.resolveTrainLevels(levelName)
	if err != nil {
		writeErr(w, http.StatusBadRequest, err.Error())
		return
	}
	multi := len(levels) > 1

	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")

	sendEvent := func(event string, data any) {
		b, err := json.Marshal(data)
		if err != nil {
			return
		}
		fmt.Fprintf(w, "event: %s\ndata: %s\n\n", event, string(b))
		flusher.Flush()
	}

	s.mu.Lock()
	if s.trainCancel != nil {
		s.trainCancel()
	}
	ctx, cancel := context.WithCancel(r.Context())
	s.trainCancel = cancel
	s.isTraining = true
	ex, err := s.getExtractorLocked(mode, params.Seed, params.Neurons)
	if err != nil {
		s.isTraining = false
		s.trainCancel = nil
		s.mu.Unlock()
		cancel()
		sendEvent("error", map[string]string{"error": err.Error()})
		return
	}
	// Resume from a saved per-level policy when requested; otherwise start
	// fresh exactly like `fly train` (readout.NewMLP).
	var pol *readout.Policy
	resumed := false
	if resume && !multi {
		existing, trained, _ := s.resolvePolicyLocked(mode, levels[0].Name, ex.Dimension())
		if trained {
			pol = clonePolicy(existing)
			resumed = true
		}
	}
	if pol == nil {
		pol = readout.NewMLP(ex.Dimension(), params.Hidden, params.Seed)
	}
	s.mu.Unlock()

	defer func() {
		s.mu.Lock()
		s.isTraining = false
		s.trainCancel = nil
		s.mu.Unlock()
		cancel()
	}()

	sendEvent("start", map[string]any{
		"level":          levelName,
		"network_mode":   mode,
		"episodes":       params.Episodes,
		"feature_dim":    ex.Dimension(),
		"shaping":        params.Cfg.ShapingScale > 0,
		"shaping_scale":  params.Cfg.ShapingScale,
		"batch_episodes": params.Cfg.BatchEpisodes,
		"resumed":        resumed,
	})

	var lastTrace []train.TraceStep
	trainStart := time.Now()
	trainer := &train.Trainer{
		Levels:    levels,
		Extractor: ex.Extract,
		Policy:    pol,
		Config:    params.Cfg,
		Context:   ctx,
		OnEpisode: func(m train.Metric, trace []train.TraceStep) {
			lastTrace = trace
			sendEvent("episode", m)
		},
	}
	metrics, err := trainer.Fit()
	if err != nil {
		sendEvent("error", map[string]string{"error": err.Error()})
		return
	}
	stopped := trainer.Stopped

	// Greedy check of the trained policy with the same evaluator as `fly eval`.
	finalWins, finalAvgSteps := 0, 0.0
	if len(metrics) > 0 {
		if rep, e := eval.RunSuite(levels, pol, ex, eval.SuiteOptions{
			MaxSteps:       params.MaxSteps,
			MaxStateVisits: params.Cfg.MaxStateVisits,
			Seed:           params.Seed,
		}); e == nil {
			finalWins = rep.SuccessRate.SolvedLevels
			finalAvgSteps = rep.StepEfficiency.AvgStepsSolved
		}
	}

	srcLabel := fmt.Sprintf("Model tersimpan: %s (%s, %d episode)", levelName, mode, len(metrics))
	if len(metrics) > 0 {
		srcLabel = fmt.Sprintf("Model: %s (%s, %d episode, menang greedy %d/%d)", levelName, mode, len(metrics), finalWins, len(levels))
		s.mu.Lock()
		s.activePolicy = pol
		s.policyTrained = true
		s.trainedEpisodes = len(metrics)
		s.lastMetrics = metrics
		s.lastTrace = lastTrace
		s.policySource = srcLabel
		for _, lvl := range levels {
			key := policyKey(mode, lvl.Name)
			s.levelPolicies[key] = pol
			s.levelSources[key] = srcLabel
		}
		s.mu.Unlock()
	}

	savedPath := ""
	if save && len(metrics) > 0 {
		if err := os.MkdirAll(s.cfg.OutputDir, 0755); err == nil {
			ckpt := filepath.Join(s.cfg.OutputDir, "checkpoint.json")
			_ = pol.Save(ckpt)
			_ = train.WriteMetrics(s.cfg.OutputDir, metrics)
			savedPath = ckpt
		}
		perLvlDir := filepath.Join(s.cfg.OutputDir, "checkpoints", mode)
		if err := os.MkdirAll(perLvlDir, 0755); err == nil {
			for _, lvl := range levels {
				pPath := s.checkpointPath(mode, lvl.Name)
				if err := pol.Save(pPath); err == nil && !multi {
					savedPath = pPath
					s.mu.Lock()
					s.levelSources[policyKey(mode, lvl.Name)] = fmt.Sprintf("Checkpoint tersimpan: %s", pPath)
					s.mu.Unlock()
				}
			}
			if multi {
				savedPath = perLvlDir
			}
		}
	}

	// Limit trace sent over SSE so payload stays snappy.
	traceOut := lastTrace
	if len(traceOut) > 40 {
		traceOut = traceOut[len(traceOut)-40:]
	}

	sendEvent("done", map[string]any{
		"stopped":         stopped,
		"episodes":        len(metrics),
		"elapsed_ms":      time.Since(trainStart).Milliseconds(),
		"saved_path":      savedPath,
		"trace":           traceOut,
		"policy_info":     srcLabel,
		"resumed":         resumed,
		"final_wins":      finalWins,
		"final_total":     len(levels),
		"final_avg_steps": finalAvgSteps,
		"active_features": pol.Normalizer.ActiveCount(),
		"feature_dim":     ex.Dimension(),
	})
}

func clonePolicy(p *readout.Policy) *readout.Policy {
	cp := &readout.Policy{
		Dimension:    p.Dimension,
		HiddenDim:    p.HiddenDim,
		Weights:      make([][]float64, len(p.Weights)),
		Bias:         append([]float64(nil), p.Bias...),
		ValueWeights: append([]float64(nil), p.ValueWeights...),
		ValueBias:    p.ValueBias,
	}
	for i := range p.Weights {
		cp.Weights[i] = append([]float64(nil), p.Weights[i]...)
	}
	if len(p.HiddenW) > 0 {
		cp.HiddenW = make([][]float64, len(p.HiddenW))
		for i := range p.HiddenW {
			cp.HiddenW[i] = append([]float64(nil), p.HiddenW[i]...)
		}
	}
	if len(p.HiddenB) > 0 {
		cp.HiddenB = append([]float64(nil), p.HiddenB...)
	}
	if p.Normalizer != nil {
		cp.Normalizer = &readout.Normalizer{
			Dimension: p.Normalizer.Dimension,
			Count:     p.Normalizer.Count,
			Mean:      append([]float64(nil), p.Normalizer.Mean...),
			M2:        append([]float64(nil), p.Normalizer.M2...),
			TopK:      p.Normalizer.TopK,
			Active:    append([]bool(nil), p.Normalizer.Active...),
		}
	}
	return cp
}
