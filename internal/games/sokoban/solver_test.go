package sokoban

import (
	"testing"

	"sokoban-fruit-fly/internal/game"
)

func replay(t *testing.T, b Board, actions []game.Action) State {
	t.Helper()
	s := b.Start()
	for i, a := range actions {
		next, moved, err := b.Step(s, a)
		if err != nil || !moved {
			t.Fatalf("action %d (%v) did not move: err=%v", i, a, err)
		}
		s = next
	}
	return s
}

func TestSolveShortestPath(t *testing.T) {
	cases := []struct {
		text string
		want int
	}{
		{"#####\n# @ #\n# $ #\n# . #\n#####", 1},
		{"######\n#    #\n# .$@#\n#    #\n######", 1},
		// One walking step before the push.
		{"#######\n#     #\n# .$ @#\n#     #\n#######", 2},
	}
	for _, c := range cases {
		b, err := Parse(c.text)
		if err != nil {
			t.Fatal(err)
		}
		sol := b.Solve(0)
		if !sol.Solved || len(sol.Actions) != c.want {
			t.Fatalf("Solve(%q) = solved=%v steps=%d, want %d", c.text, sol.Solved, len(sol.Actions), c.want)
		}
		if !b.Won(replay(t, b, sol.Actions)) {
			t.Fatalf("solution for %q does not solve the level", c.text)
		}
	}
}

func TestSolveBundledLevels(t *testing.T) {
	want := map[string]int{"level01": 1, "level02": 13, "level04": 3, "level09": 9}
	for name, steps := range want {
		b, err := Load(name)
		if err != nil {
			t.Fatal(err)
		}
		sol := b.Solve(0)
		if !sol.Solved || len(sol.Actions) != steps {
			t.Fatalf("%s: solved=%v steps=%d, want %d", name, sol.Solved, len(sol.Actions), steps)
		}
		if !b.Won(replay(t, b, sol.Actions)) {
			t.Fatalf("%s: solution does not solve the level", name)
		}
	}
}

func TestSolveUnsolvable(t *testing.T) {
	// The box starts in a corner away from the target.
	b, err := Parse("#####\n#$  #\n#  .#\n# @ #\n#####")
	if err != nil {
		t.Fatal(err)
	}
	sol := b.Solve(0)
	if sol.Solved || !sol.Exhausted {
		t.Fatalf("expected an exhausted unsolved search, got %+v", sol)
	}
}

func TestPlayableCells(t *testing.T) {
	b, err := Load("level01")
	if err != nil {
		t.Fatal(err)
	}
	if got := b.PlayableCells(); got != 9 {
		t.Fatalf("PlayableCells = %d, want 9", got)
	}
}
