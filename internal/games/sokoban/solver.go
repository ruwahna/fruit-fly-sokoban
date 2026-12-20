package sokoban

import "sokoban-fruit-fly/internal/game"

// DefaultSolveLimit caps the number of states Solve explores.
const DefaultSolveLimit = 2_000_000

// Solution is the result of a breadth-first search over (player, boxes) states.
type Solution struct {
	// Solved reports whether a solution was found within the state limit.
	Solved bool
	// Actions is a shortest action sequence (each action is one step) when Solved.
	Actions []game.Action
	// Explored is the number of distinct states visited.
	Explored int
	// Exhausted reports that the reachable state space was searched completely
	// (so an unsolved result means the level is unsolvable rather than too large).
	Exhausted bool
}

// Solve finds a shortest solution in steps (moves and pushes count the same,
// matching the step counter of training and evaluation). States with a corner
// deadlock are pruned because they can never reach a solved state. limit <= 0
// uses DefaultSolveLimit.
func (b Board) Solve(limit int) Solution {
	if limit <= 0 {
		limit = DefaultSolveLimit
	}
	start := b.Start()
	if b.Won(start) {
		return Solution{Solved: true, Explored: 1, Exhausted: false}
	}
	type node struct {
		state  State
		parent int
		action game.Action
	}
	nodes := []node{{state: start, parent: -1}}
	seen := map[string]bool{b.Key(start): true}
	for head := 0; head < len(nodes); head++ {
		cur := nodes[head].state
		for _, a := range game.Actions() {
			next, moved, err := b.Step(cur, a)
			if err != nil || !moved {
				continue
			}
			key := b.Key(next)
			if seen[key] {
				continue
			}
			seen[key] = true
			nodes = append(nodes, node{state: next, parent: head, action: a})
			if b.Won(next) {
				var path []game.Action
				for i := len(nodes) - 1; nodes[i].parent >= 0; i = nodes[i].parent {
					path = append(path, nodes[i].action)
				}
				for l, r := 0, len(path)-1; l < r; l, r = l+1, r-1 {
					path[l], path[r] = path[r], path[l]
				}
				return Solution{Solved: true, Actions: path, Explored: len(seen)}
			}
			if b.Deadlocked(next) {
				continue
			}
			if len(seen) >= limit {
				return Solution{Explored: len(seen)}
			}
		}
	}
	return Solution{Explored: len(seen), Exhausted: true}
}

// PlayableCells counts the non-wall cells the player can reach when boxes are
// ignored (the interior floor of the level).
func (b Board) PlayableCells() int {
	seen := map[game.Position]bool{b.InitialPlayer: true}
	queue := []game.Position{b.InitialPlayer}
	for len(queue) > 0 {
		p := queue[0]
		queue = queue[1:]
		for _, a := range game.Actions() {
			d := delta(a)
			n := position(p.Row+d.Row, p.Col+d.Col)
			if b.blocked(n) || seen[n] {
				continue
			}
			seen[n] = true
			queue = append(queue, n)
		}
	}
	return len(seen)
}
