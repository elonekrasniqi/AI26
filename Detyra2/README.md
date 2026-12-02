# AI26 – Assignment 2

**Course:** Artificial Intelligence  

## Overview

This assignment explores informed search, Boolean satisfiability (SAT), constraint satisfaction (CSP), and metaheuristic local search through four Python implementations.

## Installation

Run the following commands from the `Detyra2` directory. On Windows, use the Python launcher `py`; on other platforms, replace it with `python` if necessary.

```powershell
py -m pip install -r requirements.txt
py -m pytest -q
```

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

## 4. Torso Decompositions – Metaheuristic Local Search

[ESA SpOC3 challenge](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About) | [Dataset repository](https://github.com/esa/SpOC3)

### Problem representation

A solution consists of a permutation of all n vertices followed by a threshold t (0 <= t < n). During elimination, the remaining neighbors of each eliminated vertex are connected to form a clique (fill-in edges). The suffix starting at position t defines the torso objective. Width is the maximum elimination degree in that suffix, and torso size is n - t. Both width and threshold are minimized.

### Search approach

The implementation starts with greedy minimum-degree and minimum-fill-based orderings, then improves them through hill-climbing-style local search with adaptive and neural-guided selection. It maintains a Pareto archive of nondominated width/threshold pairs. For each ordering, suffix maxima allow the search to evaluate relevant thresholds without repeating graph elimination.

| Operator | Purpose |
|---|---|
| Swap | Exchange two vertices. |
| Insert | Move a vertex to another position. |
| Reverse | Reverse a segment of the ordering. |
| Greedy restart | Construct a new greedy ordering. |
| Bottleneck | Target expensive eliminations. |
| Perturb | Apply multiple moves to diversify the search. |
| Rebuild | Reconstruct a segment using graph-aware scoring. |

The current implementation supports uniform, adaptive, neuro and hybrid modes. Adaptive selection balances exploration with observed improvement rewards. Neural policies use small networks with mutated weights to guide operator or vertex selection; this is experimental neuroevolution rather than supervised learning. Hybrid mode combines adaptive operator selection, neural vertex scoring, bitset graph operations, cached elimination checkpoints and cooperative search trajectories sharing a Pareto archive. These trajectories are interleaved, not parallel CPU processes.

Warm starts reuse previously saved solutions. A separate target-constrained search attempts to reduce full-order width, and a minor-min-width routine estimates a lower bound.

### Experimental results – Easy graph

The following values are taken from the saved JSON results, using the local hypervolume reference point (501, 1357). Higher hypervolume is better.

| Experiment | Hypervolume | Run budget |
|---|---:|---|
| Adaptive V5 | 654,952 | 180 s |
| Hybrid V8, seed 123 | 656,622 | 180 s, independent run |
| Hybrid V8, warm start | 658,643 | 180 s additional search |

The best independent run improved hypervolume by 1,670 (approximately 0.255%) over the saved adaptive V5 run. The warm-start result is not directly comparable under a single 180-second budget because it uses previous search effort.

The best recorded full-order width is **19**, with threshold **0**. Attempts to reach width 18 were unsuccessful; optimality has not been established. The archived results are historical V5/V8 experiments, while the repository contains a later cooperative-search implementation.

### Experimental Results Across All Graph Instances

The hybrid metaheuristic algorithm was evaluated on all three official graph instances using a nominal time budget of 180 seconds, seed 123, and no warm start.

| Instance | Vertices | Hypervolume | Width at Threshold 0 |
|---|---:|---:|---:|
| Easy | 1,357 | 656,622 | 19 |
| Medium | 1,399 | 358,337 | 270 |
| Hard | 2,426 | 126,471 | 499 |

The results demonstrate that the algorithm can process all three graph instances and generate non-dominated solutions. As graph complexity increases, fewer search iterations can be performed within the allocated time budget.

The Medium instance completed 1,758 iterations, while the Hard instance completed 643 iterations. The effectiveness of individual search operators varied depending on the graph structure.

The reported hypervolume values were calculated locally and have not been independently validated using the official ESA evaluator. Actual execution times for Medium and Hard were approximately 181.01 and 184.70 seconds, respectively.

### Execution

```powershell
py 04_Torso_Decompositions/hill_climbing.py --graph 04_Torso_Decompositions/data/easy.gr --seconds 180 --mode hybrid --seed 123 --output hill_results.json
```

Warm-start example:

```powershell
py 04_Torso_Decompositions/hill_climbing.py --graph 04_Torso_Decompositions/data/easy.gr --seconds 180 --mode hybrid --warm-start 04_Torso_Decompositions/results/easy_hybrid_seed123_v8.json --output hill_results.json
```

Targeted width optimization:

```powershell
py 04_Torso_Decompositions/treewidth_search.py --graph 04_Torso_Decompositions/data/easy.gr --seconds 180 --target 18 --warm-start 04_Torso_Decompositions/results/easy_width18_v2.json --output easy_width18_new.json
```

The solver exports a JSON report and a submission-format JSON file. The `data/` directory contains easy, medium and hard graphs; the reported experiments concern the easy graph only.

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