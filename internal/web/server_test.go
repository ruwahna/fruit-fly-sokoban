package web

import (
	"bufio"
	"bytes"
	"encoding/json"
	"math"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"sokoban-fruit-fly/internal/config"
	"sokoban-fruit-fly/internal/connectome"
	"sokoban-fruit-fly/internal/eval"
	"sokoban-fruit-fly/internal/features"
	"sokoban-fruit-fly/internal/games/sokoban"
	"sokoban-fruit-fly/internal/readout"
	"sokoban-fruit-fly/internal/retina"
	"sokoban-fruit-fly/internal/train"
	"strings"
	"testing"
)

func TestWebEndpoints(t *testing.T) {
	srv := NewServer(Config{
		GraphDir:  "../../data/connectome",
		OutputDir: t.TempDir(),
		Neurons:   64,
		Seed:      1,
	})
	h := srv.Handler()

	t.Run("static index.html", func(t *testing.T) {
		req := httptest.NewRequest(http.MethodGet, "/", nil)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("GET / status = %d, want 200", rec.Code)
		}
		if !strings.Contains(rec.Body.String(), "Sokoban Fruit Fly") {
			t.Fatalf("GET / body missing title")
		}
	})

	t.Run("GET /api/status", func(t *testing.T) {
		req := httptest.NewRequest(http.MethodGet, "/api/status", nil)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, want 200", rec.Code)
		}
		var out map[string]any
		if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
			t.Fatalf("invalid json: %v", err)
		}
		if out["network_mode"] != "lightweight" {
			t.Fatalf("network_mode = %v, want lightweight", out["network_mode"])
		}
		if out["feature_dimension"] != float64(64) {
			t.Fatalf("feature_dimension = %v, want 64", out["feature_dimension"])
		}
	})

	t.Run("GET /api/levels", func(t *testing.T) {
		req := httptest.NewRequest(http.MethodGet, "/api/levels", nil)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, want 200", rec.Code)
		}
		var out struct {
			Levels []LevelInfo `json:"levels"`
		}
		if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
			t.Fatalf("invalid json: %v", err)
		}
		if len(out.Levels) != 12 {
			t.Fatalf("got %d levels, want 12", len(out.Levels))
		}
	})

	t.Run("POST /api/model/predict", func(t *testing.T) {
		body := bytes.NewBufferString(`{"level":"level01","network_mode":"lightweight"}`)
		req := httptest.NewRequest(http.MethodPost, "/api/model/predict", body)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, body=%s", rec.Code, rec.Body.String())
		}
		var out map[string]any
		if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
			t.Fatalf("invalid json: %v", err)
		}
		if out["chosen_action"] == "" {
			t.Fatalf("expected non-empty chosen_action")
		}
	})

	t.Run("GET /api/train/stream", func(t *testing.T) {
		req := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level01&network_mode=lightweight&episodes=5&max_steps=20&save=false", nil)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, body=%s", rec.Code, rec.Body.String())
		}
		body := rec.Body.String()
		if !strings.Contains(body, "event: start") || !strings.Contains(body, "event: episode") || !strings.Contains(body, "event: done") {
			t.Fatalf("SSE stream missing expected events:\n%s", body)
		}
	})

	t.Run("GET /api/train/stream with shaping", func(t *testing.T) {
		req := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level02&network_mode=lightweight&episodes=10&max_steps=30&lr=0.03&shaping=true&save=false", nil)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, body=%s", rec.Code, rec.Body.String())
		}
		body := rec.Body.String()
		if !strings.Contains(body, `"shaping":true`) {
			t.Fatalf("expected shaping:true in start event:\n%s", body)
		}
		if !strings.Contains(body, "event: done") {
			t.Fatalf("SSE stream missing done event:\n%s", body)
		}
	})

	t.Run("POST /api/eval", func(t *testing.T) {
		body := bytes.NewBufferString(`{"network_mode":"lightweight","neurons":64,"levels":"level01,level02","max_steps":20,"random_episodes":3}`)
		req := httptest.NewRequest(http.MethodPost, "/api/eval", body)
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		if rec.Code != http.StatusOK {
			t.Fatalf("status = %d, body=%s", rec.Code, rec.Body.String())
		}
		var rep eval.Report
		if err := json.Unmarshal(rec.Body.Bytes(), &rep); err != nil {
			t.Fatalf("invalid eval report json: %v", err)
		}
		if rep.SuccessRate.TotalLevels != 2 || len(rep.Results) != 2 {
			t.Fatalf("unexpected eval report totals: %+v", rep.SuccessRate)
		}
		if rep.Results[0].RandomBaseline == nil || rep.Results[0].RandomBaseline.Episodes != 3 {
			t.Fatalf("expected random_baseline with 3 episodes, got %+v", rep.Results[0].RandomBaseline)
		}
	})
}

func TestTrainingConvergesLevel01AndLogsLevel02(t *testing.T) {
	for _, tc := range []struct {
		level string
		eps   int
		lr    string
	}{
		{"level01", 150, "0.08"},
		{"level02", 300, "0.08"},
	} {
		t.Run(tc.level, func(t *testing.T) {
			srv := NewServer(Config{
				GraphDir:  "../../data/connectome",
				OutputDir: t.TempDir(),
				Neurons:   64,
				Seed:      1,
			})
			h := srv.Handler()
			req := httptest.NewRequest(http.MethodGet, "/api/train/stream?level="+tc.level+"&network_mode=lightweight&episodes="+itoa(tc.eps)+"&max_steps=50&lr="+tc.lr+"&shaping=true&save=false", nil)
			rec := httptest.NewRecorder()
			h.ServeHTTP(rec, req)
			if rec.Code != http.StatusOK {
				t.Fatalf("status = %d", rec.Code)
			}
			b, err := sokoban.Load(tc.level)
			if err != nil {
				t.Fatal(err)
			}
			res, err := eval.Run(b, srv.activePolicy, srv.activeExtractor, 50)
			if err != nil {
				t.Fatal(err)
			}
			t.Logf("%s greedy eval after %d eps: success=%v steps=%d reward=%.1f", tc.level, tc.eps, res.Success, res.Steps, res.Reward)
			if tc.level == "level01" && !res.Success {
				t.Fatalf("expected level01 to be solved by greedy eval, got steps=%d reward=%.1f", res.Steps, res.Reward)
			}
		})
	}
}

func itoa(n int) string {
	b, _ := json.Marshal(n)
	return string(b)
}

func TestPerLevelCheckpointsDoNotOverwrite(t *testing.T) {
	outDir := t.TempDir()
	srv := NewServer(Config{
		GraphDir:  "../../data/connectome",
		OutputDir: outDir,
		Neurons:   64,
		Seed:      1,
	})
	h := srv.Handler()

	// Train level01 (100 eps with shaping) and save.
	req1 := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level01&network_mode=lightweight&episodes=100&max_steps=50&lr=0.08&shaping=true&save=true", nil)
	rec1 := httptest.NewRecorder()
	h.ServeHTTP(rec1, req1)
	if rec1.Code != http.StatusOK {
		t.Fatalf("train level01 status = %d", rec1.Code)
	}

	// Train level02 and save (must NOT overwrite level01 checkpoint).
	req2 := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level02&network_mode=lightweight&episodes=20&max_steps=30&lr=0.08&shaping=true&save=true", nil)
	rec2 := httptest.NewRecorder()
	h.ServeHTTP(rec2, req2)
	if rec2.Code != http.StatusOK {
		t.Fatalf("train level02 status = %d", rec2.Code)
	}

	// Check /api/checkpoints lists both.
	reqC := httptest.NewRequest(http.MethodGet, "/api/checkpoints?network_mode=lightweight", nil)
	recC := httptest.NewRecorder()
	h.ServeHTTP(recC, reqC)
	if recC.Code != http.StatusOK {
		t.Fatalf("checkpoints status = %d", recC.Code)
	}
	var ckpts struct {
		Checkpoints []map[string]any `json:"checkpoints"`
	}
	if err := json.Unmarshal(recC.Body.Bytes(), &ckpts); err != nil {
		t.Fatalf("invalid json: %v", err)
	}
	if len(ckpts.Checkpoints) != 2 {
		t.Fatalf("expected 2 per-level checkpoints, got %d: %s", len(ckpts.Checkpoints), recC.Body.String())
	}

	// Fresh server instance should auto-load level01's saved checkpoint from disk and still solve it in 1 step!
	srv2 := NewServer(Config{
		GraphDir:  "../../data/connectome",
		OutputDir: outDir,
		Neurons:   64,
		Seed:      1,
	})
	h2 := srv2.Handler()
	reqP := httptest.NewRequest(http.MethodPost, "/api/model/predict", bytes.NewBufferString(`{"level":"level01","network_mode":"lightweight"}`))
	recP := httptest.NewRecorder()
	h2.ServeHTTP(recP, reqP)
	if recP.Code != http.StatusOK {
		t.Fatalf("predict level01 status = %d", recP.Code)
	}
	var pred map[string]any
	if err := json.Unmarshal(recP.Body.Bytes(), &pred); err != nil {
		t.Fatalf("invalid json: %v", err)
	}
	if pred["chosen_action"] != "DOWN" {
		t.Fatalf("expected level01 restored model to pick DOWN, got %v (source=%v)", pred["chosen_action"], pred["policy_source"])
	}

	// Resume training on level01 and verify SSE reports resumed:true and best_wins >= 1.
	reqR := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level01&network_mode=lightweight&episodes=15&max_steps=30&lr=0.05&shaping=true&resume=true&save=false", nil)
	recR := httptest.NewRecorder()
	h2.ServeHTTP(recR, reqR)
	if recR.Code != http.StatusOK {
		t.Fatalf("resume train status = %d", recR.Code)
	}
	rb := recR.Body.String()
	if !strings.Contains(rb, `"resumed":true`) {
		t.Fatalf("expected resumed:true in stream:\n%s", rb)
	}
	if !strings.Contains(rb, `"final_wins":1`) {
		t.Fatalf("expected final_wins:1 in done event:\n%s", rb)
	}
}

func TestGenerateRandomLevelWithWalls(t *testing.T) {
	srv := NewServer(Config{
		GraphDir:  "../../data/connectome",
		OutputDir: t.TempDir(),
		Neurons:   64,
		Seed:      1,
	})
	h := srv.Handler()

	req := httptest.NewRequest(http.MethodPost, "/api/levels/generate", bytes.NewBufferString(`{"width":8,"height":6,"boxes":1,"walls":5,"seed":42}`))
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	if rec.Code != http.StatusOK {
		t.Fatalf("generate status = %d, body=%s", rec.Code, rec.Body.String())
	}
	var out map[string]any
	if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
		t.Fatalf("invalid json: %v", err)
	}
	name, _ := out["name"].(string)
	if name != "random01" {
		t.Fatalf("expected name random01, got %q", name)
	}
	raw, _ := out["raw"].(string)
	if !strings.Contains(raw, "#") || !strings.Contains(raw, "$") || !strings.Contains(raw, ".") || !strings.Contains(raw, "@") {
		t.Fatalf("invalid generated board:\n%s", raw)
	}
	minSteps, _ := out["min_steps"].(float64)
	if minSteps < 2 {
		t.Fatalf("expected min_steps >= 2, got %v", minSteps)
	}
	t.Logf("generated %s (min_steps=%v):\n%s", name, minSteps, raw)

	// Verify it appears in /api/levels and works in /api/model/predict.
	reqL := httptest.NewRequest(http.MethodGet, "/api/levels", nil)
	recL := httptest.NewRecorder()
	h.ServeHTTP(recL, reqL)
	if !strings.Contains(recL.Body.String(), `"name":"random01"`) {
		t.Fatalf("random01 missing from /api/levels")
	}

	reqP := httptest.NewRequest(http.MethodPost, "/api/model/predict", bytes.NewBufferString(`{"level":"random01","network_mode":"lightweight"}`))
	recP := httptest.NewRecorder()
	h.ServeHTTP(recP, reqP)
	if recP.Code != http.StatusOK {
		t.Fatalf("predict random01 status = %d, body=%s", recP.Code, recP.Body.String())
	}
}

// streamedEpisodes parses the "episode" SSE events of a training stream.
func streamedEpisodes(t *testing.T, body string) []train.Metric {
	t.Helper()
	var out []train.Metric
	sc := bufio.NewScanner(strings.NewReader(body))
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	event := ""
	for sc.Scan() {
		line := sc.Text()
		switch {
		case strings.HasPrefix(line, "event: "):
			event = strings.TrimPrefix(line, "event: ")
		case strings.HasPrefix(line, "data: ") && event == "episode":
			var m train.Metric
			if err := json.Unmarshal([]byte(strings.TrimPrefix(line, "data: ")), &m); err != nil {
				t.Fatalf("bad episode event: %v", err)
			}
			out = append(out, m)
		}
	}
	return out
}

// The browser must train exactly like `fly train`: same trainer, same
// defaults, same seed => identical per-episode metrics.
func TestWebTrainingMatchesCLITrainer(t *testing.T) {
	defaults := config.Config{
		NetworkMode: "lightweight", Episodes: 40, MaxSteps: 60, MaxStateVisits: 20,
		LearningRate: 0.02, Gamma: 0.99, ShapingScale: 2.0, NormalizeFeatures: true,
		NormalizeAdvantage: true, BatchEpisodes: 4, EntropyCoef: 0.01,
		TempStart: 2.0, TempEnd: 0.5, Seed: 7, Neurons: 64, ConnectomeTicks: 48,
	}
	srv := NewServer(Config{GraphDir: "../../data/connectome", OutputDir: t.TempDir(), Neurons: 64, Seed: 7, Defaults: defaults})
	req := httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level01,level02&network_mode=lightweight&save=false", nil)
	rec := httptest.NewRecorder()
	srv.Handler().ServeHTTP(rec, req)
	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d", rec.Code)
	}
	web := streamedEpisodes(t, rec.Body.String())

	var levels []train.Level
	for _, n := range []string{"level01", "level02"} {
		b, err := sokoban.Load(n)
		if err != nil {
			t.Fatal(err)
		}
		levels = append(levels, train.Level{Name: n, Board: b})
	}
	ex := features.New(7, 64)
	cli, err := (&train.Trainer{
		Levels: levels, Extractor: ex.Extract, Policy: readout.NewMLP(ex.Dimension(), 0, 7),
		Config: train.Config{
			Episodes: 40, MaxSteps: 60, MaxStateVisits: 20, LearningRate: 0.02, Gamma: 0.99, Seed: 7,
			Neurons: 64, ShapingScale: 2.0, NormalizeFeatures: true, NormalizeAdvantage: true,
			BatchEpisodes: 4, EntropyCoef: 0.01, TempStart: 2.0, TempEnd: 0.5,
		},
	}).Fit()
	if err != nil {
		t.Fatal(err)
	}
	if len(web) != len(cli) || len(cli) != 40 {
		t.Fatalf("episode count web=%d cli=%d, want 40", len(web), len(cli))
	}
	for i := range cli {
		w, c := web[i], cli[i]
		if w.Level != c.Level || w.Steps != c.Steps || w.Success != c.Success || w.Loop != c.Loop ||
			w.Deadlock != c.Deadlock || math.Abs(w.Reward-c.Reward) > 1e-9 {
			t.Fatalf("episode %d differs: web=%+v cli=%+v", i+1, w, c)
		}
	}
}

func TestStatusExposesCLIDefaults(t *testing.T) {
	srv := NewServer(Config{OutputDir: t.TempDir(), Neurons: 64, Seed: 1, Defaults: config.Config{
		Episodes: 123, LearningRate: 0.05, BatchEpisodes: 3, ShapingScale: 1.5,
	}})
	rec := httptest.NewRecorder()
	srv.Handler().ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/status", nil))
	var out struct {
		Defaults map[string]any `json:"defaults"`
	}
	if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
		t.Fatal(err)
	}
	if out.Defaults["episodes"] != float64(123) || out.Defaults["learning_rate"] != 0.05 ||
		out.Defaults["batch_episodes"] != float64(3) || out.Defaults["shaping_scale"] != 1.5 {
		t.Fatalf("defaults not exposed: %v", out.Defaults)
	}
	if out.Defaults["max_state_visits"] != float64(50) {
		t.Fatalf("unset fields should fall back to default.json values: %v", out.Defaults)
	}
}

// Connectome encoding in the browser must use the same stimulus/threshold/window
// options as the CLI, not only the tick count.
func TestWebConnectomeUsesConfiguredOptions(t *testing.T) {
	graphDir := "../../data/connectome"
	if _, err := os.Stat(filepath.Join(graphDir, "graph.bin")); err != nil {
		t.Skip("connectome graph not built")
	}
	d := config.Config{NetworkMode: "connectome", StimulusCurrent: 0.9, NeuronThreshold: 0.2, FeatureWindows: 2, ConnectomeTicks: 8}
	srv := NewServer(Config{GraphDir: graphDir, OutputDir: t.TempDir(), Neurons: 64, Seed: 1, ConnectomeTicks: 8, Defaults: d})
	srv.mu.Lock()
	webEx, err := srv.getExtractorLocked("connectome", 1, 64)
	srv.mu.Unlock()
	if err != nil {
		t.Fatal(err)
	}
	g, _, err := connectome.Load(graphDir)
	if err != nil {
		t.Fatal(err)
	}
	cliEx, err := features.NewConnectomeWithOptions(g, retina.ConnectomeOptions{Ticks: 8, Windows: 2, StimulusCurrent: 0.9, Threshold: 0.2})
	if err != nil {
		t.Fatal(err)
	}
	if webEx.Dimension() != cliEx.Dimension() || webEx.Dimension() != 2048 {
		t.Fatalf("dimension web=%d cli=%d, want 2048 (2 windows x 1024)", webEx.Dimension(), cliEx.Dimension())
	}
	b, _ := sokoban.Load("level01")
	xw, err := webEx.Extract(b, b.Start())
	if err != nil {
		t.Fatal(err)
	}
	xc, _ := cliEx.Extract(b, b.Start())
	for i := range xc {
		if xw[i] != xc[i] {
			t.Fatalf("feature %d differs: web=%v cli=%v", i, xw[i], xc[i])
		}
	}
}

func TestEvalReportCarriesAllFiveIndicators(t *testing.T) {
	srv := NewServer(Config{GraphDir: "../../data/connectome", OutputDir: t.TempDir(), Neurons: 64, Seed: 1})
	h := srv.Handler()
	train := httptest.NewRecorder()
	h.ServeHTTP(train, httptest.NewRequest(http.MethodGet, "/api/train/stream?level=level01&network_mode=lightweight&episodes=30&max_steps=30&save=false", nil))
	if train.Code != http.StatusOK {
		t.Fatalf("train status = %d", train.Code)
	}
	// level01 was trained; level02 is unseen => all five indicators are computable.
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/api/eval", bytes.NewBufferString(`{"network_mode":"lightweight","levels":"level01,level02","max_steps":30}`)))
	if rec.Code != http.StatusOK {
		t.Fatalf("eval status = %d body=%s", rec.Code, rec.Body.String())
	}
	var rep eval.Report
	if err := json.Unmarshal(rec.Body.Bytes(), &rep); err != nil {
		t.Fatal(err)
	}
	if rep.SuccessRate.TotalLevels != 2 {
		t.Fatalf("success_rate = %+v", rep.SuccessRate)
	}
	if !rep.Convergence.Available || rep.Convergence.TotalEpisodes != 30 {
		t.Fatalf("convergence missing: %+v", rep.Convergence)
	}
	if !rep.TrainingEffectiveness.Available {
		t.Fatalf("training_effectiveness missing: %+v", rep.TrainingEffectiveness)
	}
	if !rep.Generalization.Available || rep.Generalization.UnseenTotal != 1 || rep.Generalization.SeenTotal != 1 {
		t.Fatalf("generalization missing: %+v", rep.Generalization)
	}
	text := eval.FormatSummary(rep)
	for _, want := range []string{"1. Tingkat keberhasilan", "2. Efisiensi langkah", "3. Konvergensi", "4. Efektivitas pelatihan", "5. Generalisasi"} {
		if !strings.Contains(text, want) {
			t.Fatalf("summary missing %q:\n%s", want, text)
		}
	}
}
