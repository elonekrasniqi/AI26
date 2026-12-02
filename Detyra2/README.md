# AI26 – Assignment 2

**Course:** Artificial Intelligence  

## 1. Blocked N-Queens – A* Search

[Problem and benchmark description](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)

The objective is to place N queens on an N × N board without sharing a row, column or diagonal, and without placing a queen on a blocked square. The implementation treats blocked squares as forbidden placements, not as obstacles to attacks.

A state is a tuple of queen column positions, with one queen per assigned row. The initial state is empty, the goal contains N valid placements, and each action places one queen in the next row with unit cost. A* uses `f(s) = g(s) + h(s)`, where `g(s)` is the number of placed queens.

### Heuristics

| Heuristic | Definition |
|---|---|
| Remaining queens | `h(s) = N - k`, where k queens have been placed. |
| Forward checking | Returns infinity if any remaining row has an empty legal domain; otherwise returns `N - k`. |
| Matching | Uses bipartite matching between remaining rows and legal columns. Returns infinity if no complete matching exists; otherwise returns `N - k`. |

### Experimental comparison

Number of explored states from `benchmark.py`:

| Instance | Remaining | Forward checking | Matching |
|---|---:|---:|---:|
| N=4, blocked (0,0), (2,2) | 11 | 9 | 9 |
| N=8, blocked (0,0), (1,2), (3,4) | 1381 | 767 | 661 |
| N=8, first row entirely blocked (UNSAT) | 1 | 0 | 0 |

Matching explored approximately 52.1% fewer states than the baseline in the solvable N=8 example. However, matching has additional computational overhead, so fewer explored states do not necessarily mean lower runtime.

### Proposed admissible heuristic

Based on these experiments, the proposed heuristic is **matching**. Every feasible completion requires exactly `N - k` additional unit-cost placements. A complete matching is a necessary condition for a valid completion because every remaining queen must occupy a distinct legal column. If no matching exists, the state cannot reach a goal, so pruning it is safe. Otherwise, `h(s) = N - k` does not overestimate the remaining cost. Therefore, the heuristic is admissible. It does not guarantee feasibility because conflicts between future queens may still occur.

### Execution

```powershell
py 01_Blocked_N_Queens/astar.py --n 8 --heuristic matching --blocked 0,0 1,2 3,4
py 01_Blocked_N_Queens/benchmark.py
py 01_Blocked_N_Queens/benchmark_instance.py 01_Blocked_N_Queens/example.lp
```

The instance parser accepts explicit `num(...)` and `block(...)` facts. The included experiments use small examples; they are not a comprehensive evaluation of the external benchmark suite.

## 2. SAT Problem – Guest Seating

The objective is to assign 100 guests to 10 tables of 10 seats while satisfying incompatibility, mandatory co-seating and gender-balance constraints.

### SAT formulation

Let `x(i,t)` be true if guest i is assigned to table t, for i = 1,...,100 and t = 1,...,10. There are 1000 primary Boolean variables.

The formula is the conjunction of the following constraints:

1. **Exactly one table per guest:** for every i, `sum_t x(i,t) = 1`. In CNF this can be expressed as `(x(i,1) OR ... OR x(i,10))` and `(!x(i,t) OR !x(i,u))` for every pair t < u.
2. **Table capacity:** for every t, `sum_i x(i,t) = 10`.
3. **Incompatible guests:** for every incompatible pair (a,b) and table t, `(!x(a,t) OR !x(b,t))`.
4. **Mandatory co-seating:** for every required pair (a,b) and table t, `(!x(a,t) OR x(b,t)) AND (x(a,t) OR !x(b,t))`.
5. **Gender balance:** assuming the two categories F and M used by the implementation, let F(t) be the number of female guests at table t. Since M(t) = 10 - F(t), the condition `|F(t) - M(t)| <= 3` is equivalent, for integer counts, to `4 <= F(t) <= 6`.

### CNF encoding

The implementation encodes cardinality constraints using sequential counters with unique auxiliary variables. An at-least-k constraint over n literals is encoded as an at-most-(n-k) constraint over their negations. Exactly-k combines both bounds. For an at-most-k constraint, auxiliary variables s(i,j) represent counter states for at least j true literals among the first i literals. The encoding propagates counts and prevents a new true literal when the previous count has already reached k.

The resulting formula is exported in DIMACS CNF format. PySAT (Glucose3) solves the formula and the decoded assignment is checked against the original constraints. The program reports SAT or UNSAT.

### Execution

```powershell
py 02_SAT_Problem/sat_solver.py --output seating.cnf
```

An optional `--input` JSON file accepts a `genders` list of 100 F/M values, and `apart` and `together` lists of zero-based guest pairs. Without an input file, the program uses a synthetic example with 50 guests in each gender category.

## 3. Killer Sudoku – Constraint Satisfaction Problem

[Problem reference](https://sudoku.com/killer)

Killer Sudoku combines standard Sudoku constraints with cages whose cells must sum to a specified value.

### CSP model

- Variables: 81 cells of a 9 × 9 grid.
- Domains: integers 1 through 9.
- Constraints: all-different values in every row, column and 3 × 3 box; all-different values within each cage; cage values sum to the target; cages partition the grid.

The solver uses constraint propagation, filtering of possible cage combinations, Minimum Remaining Values (MRV), and recursive backtracking. MRV selects the unassigned cell with the smallest remaining domain. Propagation removes inconsistent values before further branching. The final grid is independently checked by the validation function.

```powershell
py 03_Killer_Sudoku/killer_sudoku.py --input 03_Killer_Sudoku/example.json
```

The included example was solved successfully and returned `Valid: True`.

## 4. Torso Decompositions

Artificial Intelligence 2026 | Python implementation of multi-objective metaheuristic search

## 1. Problem description

This project addresses the [ESA SpOC 3 Torso Decompositions challenge](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About). The goal is to find elimination orders that retain a large torso while minimizing its width. The combinatorial search space is large, and the problem includes treewidth minimization as a special case at threshold zero. Consequently, heuristic methods are used rather than exhaustive enumeration.

### Input and decision vector

The input is an undirected graph represented by a zero-based edge list. Each line contains two vertex identifiers. Adjacency sets represent neighbors, and integer bitsets accelerate elimination operations.

For a graph with `n` vertices, a decision vector contains `n + 1` integers:

```text
[v0, v1, ..., v(n-1), t]
```

The first `n` entries form a permutation of all vertices. The final entry is the threshold `t`, where `0 <= t < n`. The first `t` vertices form the eliminated prefix, and the remaining `n - t` vertices form the torso.

When eliminating a vertex, all its remaining neighbors are connected to each other before the vertex is removed. These additional edges are called fill-in edges. For example, eliminating a vertex connected to A, B and C makes A, B and C a clique. Different elimination orders produce different fill-in patterns and widths.

### Objectives

- Maximize torso size: `size = n - t` (equivalently, minimize `t`).
- Minimize width: `width = max(d[t:])`, where `d[i]` is the remaining degree of the vertex eliminated at position `i`.

The local evaluator rejects orders whose elimination degree exceeds 500. This cutoff follows the challenge interpretation used by the implementation; official evaluator equivalence has not yet been established.

The two objectives conflict: retaining more vertices may require accepting a larger width. A solution dominates another if it is no worse in both objectives and strictly better in at least one. Nondominated solutions form a Pareto front.

## 2. Initial solution and search operators

The initial solution is constructed using Greedy Minimum Degree. At each step, a remaining vertex with minimum current degree is eliminated, its neighbors are connected, and the degrees are updated using a priority queue. The resulting permutation is evaluated at every threshold through suffix maxima; only nondominated breakpoints are retained.

Three basic permutation operators are used:

| Operator | Description |
|---|---|
| Swap | Exchange two vertices in the elimination order. |
| Insert | Remove a vertex and insert it at another position. |
| Reverse | Reverse a contiguous segment of the permutation. |

Additional operators in the advanced search include randomized greedy restarts, bottleneck relocation, multiple insertion perturbations and graph-aware segment rebuilding. All preserve the permutation structure. Thresholds are evaluated from the elimination profile rather than mutated independently.

## 3. Optimization methods

The implementation progresses from simple local search to more advanced methods.

| Method | Implementation |
|---|---|
| Hill Climbing (`hill`) | Accepts a candidate as the current order when its single-order hypervolume improves. |
| Hill Climbing with Random Restarts (`restarts`) | Restarts from a randomized greedy order after 80 unsuccessful iterations. |
| Variable Neighborhood Search (`vns`) | Cycles through swap, insert and reverse neighborhoods and applies stronger perturbations during stagnation. |
| GRASP-style search (`grasp`) | Combines randomized greedy construction with local improvement, restarting after 40 unsuccessful iterations. |
| Evolutionary Algorithm (`evolutionary`) | Maintains up to 12 orders, uses tournament-style parent selection, permutation-preserving crossover, mutation and elitist survivor selection. |
| Neuroevolution (`neuro`) | Evolves small neural policies that guide operator selection and vertex-position priorities. |
| Hybrid (`hybrid`) | Combines adaptive operator selection, evolved node priorities, graph-aware operators and cooperative search trajectories sharing an archive. |

GRASP and VNS are simplified implementations of their respective metaheuristic principles. The internal Pareto archive can retain useful candidates even when they are not accepted as the current search state.

### Search landscape and neuroevolution

The search landscape consists of elimination permutations and their objective values. Local operators explore neighboring permutations. Restarts and larger perturbations help escape local optima. Evolutionary search explores combinations of multiple candidate orders.

Neuroevolution evolves neural network weights through mutation and reward-based selection instead of backpropagation. The operator policy uses stagnation and target-width information; a second policy uses graph and elimination features such as original degree, current elimination degree, position and target-width status. Hidden units use `tanh`. The reward is based on improvement of the Pareto archive hypervolume. The hybrid method additionally uses adaptive operator rewards and sequential cooperative trajectories. No external machine-learning framework is required.

## 4. Evaluation

### Hypervolume and score

The objective pair is `(width, t)`, with both coordinates minimized. The local reference point is `(501, n)`. Hypervolume is the union of rectangles between nondominated objective points and this reference point, not an average of decision vectors.

For nondominated points sorted by increasing width, with decreasing thresholds, the area is calculated as:

```text
HV = sum((501 - width_i) * (previous_threshold - threshold_i))
```

The initial previous threshold is `n`.

```text
Normalized score = HV / (501 * n)
```

Higher scores are better. The internal archive may contain hundreds of points, but the final report and submission select at most 20 points by repeatedly removing the point with the smallest exclusive hypervolume contribution. This is a greedy selection procedure, not a proof of optimal subset selection.

### Graph-specific upper bound

The verification script computes graph degeneracy `k`, a lower bound on treewidth. For any threshold `t`, treewidth is at most `t + width`, so `width >= max(0, k - t)`. For a connected graph, a torso with more than one vertex also has width at least one.

The verifier constructs an optimistic objective envelope using these bounds and computes its normalized hypervolume. This is a conservative upper bound, potentially much larger than the best achievable score with 20 vectors.

```text
Delta = graph-specific upper bound - normalized score
```

A smaller delta indicates a smaller gap to this bound, but does not prove proximity to the true optimum.

## 5. Experimental setup

- Instances: `easy.gr` (1,357 vertices), `medium.gr` (1,399 vertices), `hard.gr` (2,426 vertices).
- Random seed: 123.
- Nominal time budget: 180 seconds per individual method and instance.
- Each method starts independently; no warm start from another method is used.
- Implementation: Python standard library only.
- A preliminary 10-second Easy experiment was also performed.
- Combined merges the selected fronts of the seven methods and selects up to 20 solutions. Its total search budget is approximately 21 minutes per instance, not three minutes.

## 6. Experimental results

### Hypervolume (180 seconds per method)

| Method | Easy | Medium | Hard |
|---|---:|---:|---:|
| Hill Climbing | 653,154 | 341,708 | 144,202 |
| Random Restarts | 653,166 | 362,528 | 144,238 |
| VNS | 653,423 | 342,908 | **156,758** |
| GRASP | 654,531 | **367,877** | 135,036 |
| Evolutionary | 654,737 | 363,171 | 142,043 |
| Neuroevolution | **655,467** | 360,217 | 130,182 |
| Hybrid | 654,961 | 364,153 | 129,459 |
| Combined | 655,471 | 368,289 | 159,672 |

### Normalized hypervolume

| Method | Easy | Medium | Hard |
|---|---:|---:|---:|
| Greedy baseline | 0.960387 | 0.486427 | 0.101196 |
| Hill Climbing | 0.960723 | 0.487528 | 0.118643 |
| Random Restarts | 0.960740 | 0.517233 | 0.118673 |
| VNS | 0.961118 | 0.489240 | **0.128974** |
| GRASP | 0.962748 | **0.524864** | 0.111102 |
| Evolutionary | 0.963051 | 0.518150 | 0.116867 |
| Neuroevolution | **0.964125** | 0.513936 | 0.107108 |
| Hybrid | 0.963381 | 0.519551 | 0.106513 |
| Combined | 0.964131 | 0.525452 | 0.131371 |

### Best individual methods versus Hill Climbing

| Instance | Best method | HV gain | Relative improvement |
|---|---|---:|---:|
| Easy | Neuroevolution | 2,313 | 0.35% |
| Medium | GRASP | 26,169 | 7.66% |
| Hard | VNS | 12,556 | 8.71% |

### Upper bound and delta (combined solutions)

| Metric | Easy | Medium | Hard |
|---|---:|---:|---:|
| Hypervolume | 655,471 | 368,289 | 159,672 |
| Normalized score | 0.964131 | 0.525452 | 0.131371 |
| Graph-specific upper bound | 0.998004 | 0.997002 | 0.895776 |
| Delta | 0.033873 | 0.471550 | 0.764405 |
| Selected decision vectors | 20 | 20 | 20 |

The results show that the best search strategy depends on the graph. Neuroevolution performs best on Easy, GRASP on Medium and VNS on Hard under the tested conditions. On Hard, GRASP, evolutionary, neuroevolution and hybrid search perform worse than basic Hill Climbing, despite improving on the greedy baseline. More complex methods are therefore not automatically better.

`experiment.py` runs the comparisons; `hill_climbing.py` contains the optimized elimination evaluator and advanced search; `local_search.py` contains graph loading and baseline utilities; `recheck_results.py` validates saved results without rerunning optimization.

## 7. Running the experiments

Run the following commands from the Task 4 directory. No additional Python packages are required. On systems without the Windows `py` launcher, use `python` instead.

```powershell
py experiment.py --graph data/easy.gr --problem small-graph --seconds 10 --output results/easy_test
py experiment.py --graph data/easy.gr --problem small-graph --seconds 180 --output results/easy_comparison
py experiment.py --graph data/medium.gr --problem medium-graph --seconds 180 --output results/medium_comparison
py experiment.py --graph data/hard.gr --problem large-graph --seconds 180 --output results/hard_comparison
```

To run only one method, for example VNS:

```powershell
py experiment.py --graph data/hard.gr --problem large-graph --seconds 180 --mode vns --output results/hard_vns
```

Each full comparison writes individual method JSON files, `combined.json`, `summary.json` and `submission.json`. The submission contains the selected decision vectors and challenge/problem identifiers.

## 8. Result verification

```powershell
py recheck_results.py --graph data/easy.gr --results results/easy_comparison
py recheck_results.py --graph data/medium.gr --results results/medium_comparison
py recheck_results.py --graph data/hard.gr --results results/hard_comparison
```

The verifier checks permutations, threshold ranges, recomputed objective values, hypervolume, the maximum of 20 selected vectors and consistency between the combined front and submission. It produces `verified_summary.json` in each comparison directory.

All three full comparison runs passed the local verification, with 20 selected vectors for every individual method and combined result. The reported hypervolumes were reproduced.

## Repository structure

```text
Detyra2/
  01_Blocked_N_Queens/
  02_SAT_Problem/
  03_Killer_Sudoku/
  04_Torso_Decompositions/
    data/
    results/
    hill_climbing.py
    local_search.py
    treewidth_bound.py
    treewidth_search.py
  tests/
  requirements.txt
  README.md
```