# Assignment 3 – Latin Square Problem

## Problem Description

The Latin Square Problem consists of filling an `n × n` grid with numbers from 1 to `n`.

Each number must appear exactly once in every row and every column.

The goal is to complete the grid without repeating any number in the same row or column.

## Problem Representation

**Variables:** Each cell in the `n × n` grid.

**Domain:** Numbers from 1 to `n`.

**Constraints:**
- Each row must contain every number from 1 to `n` exactly once.
- Each column must contain every number from 1 to `n` exactly once.
- Any given values must remain unchanged.

**Objective Function:** Find a complete Latin Square that satisfies all constraints.

**Search Space (Landscape):** Each possible assignment of numbers to the grid represents a state. Before applying constraints, there are up to `n^(n²)` possible complete grids.

## Algorithm

The solution uses **Iterative Deepening Depth-First Search (IDDFS) with Backtracking**.

IDDFS performs Depth-First Search with a depth limit. If a solution is not found, the depth limit is increased and the search starts again.

Backtracking allows the algorithm to return to previous decisions when a value leads to an invalid arrangement.

The MRV (Minimum Remaining Values) heuristic is also used to select the cell with the fewest possible values.

## Results

The algorithm was tested with three different grid sizes.

| Size | Status | Nodes | Backtracks | Time |
|---|---|---:|---:|---:|
| 3×3 | SOLVED | 15 | 6 | 0.0001 s |
| 4×4 | SOLVED | 125 | 106 | 0.0008 s |
| 5×5 | SOLVED | 2890 | 2857 | 0.0258 s |

All three Latin Squares were solved successfully.

As the grid size increases, the algorithm explores more nodes and performs more backtracking.

All 3 automated tests passed.

## How to Run

Solve a 4×4 Latin Square:

```bash
py latin_square.py --size 4 --show-board
```

Try different grid sizes:

```bash
py latin_square.py --size 3 --show-board
py latin_square.py --size 5 --show-board
```

Run the tests:

```bash
py -m unittest -v test_latin_square.py
```

## Conclusion

IDDFS with Backtracking successfully solved Latin Squares of sizes 3×3, 4×4, and 5×5.

Constraint checking and the MRV heuristic help reduce unnecessary searching.