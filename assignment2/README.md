# Assignment 2 – Sudoku Solver

## Problem Description

Sudoku is a puzzle played on a 9×9 grid. The grid is divided into nine 3×3 boxes.

The goal is to fill the empty cells with numbers from 1 to 9 while following the Sudoku rules.

Some numbers are already given and cannot be changed.

## Problem Representation

**Variables:** Each empty cell in the 9×9 grid.

**Domain:** Numbers from 1 to 9.

**Constraints:**
- Each row must contain numbers from 1 to 9 without repetition.
- Each column must contain numbers from 1 to 9 without repetition.
- Each 3×3 box must contain numbers from 1 to 9 without repetition.
- The given numbers cannot be changed.

**Objective Function:** Find a complete and valid Sudoku grid that satisfies all constraints.

**Search Space (Landscape):** Each possible assignment of numbers to empty cells represents a state. If there are `k` empty cells, the initial search space can contain up to `9^k` possible assignments before applying constraints.

## Algorithm

The solution uses **Breadth-First Search (BFS) with Backtracking-style constraint checking**.

BFS explores possible Sudoku states using a queue.

The algorithm checks the Sudoku constraints and removes invalid possibilities. It also uses constraint propagation to fill cells that have only one possible value.

The MRV (Minimum Remaining Values) heuristic is used to select the empty cell with the fewest possible values.

## Results

The algorithm was tested on three Sudoku difficulty levels.

| Level | Status | Nodes | Backtracks | Time |
|---|---|---:|---:|---:|
| Easy | SOLVED | 1 | 0 | 0.0012 s |
| Medium | SOLVED | 1 | 0 | 0.0003 s |
| Hard | SOLVED | 12 | 11 | 0.0069 s |

All three Sudoku puzzles were solved successfully.

The Easy and Medium puzzles were solved using constraint propagation without additional branching. The Hard puzzle required exploring more states.

All 3 automated tests passed.

## How to Run

Solve all difficulty levels:

```bash
py sudoku_solver.py --level all
```

Display the solved Sudoku grids:

```bash
py sudoku_solver.py --level all --show-board
```

Run the tests:

```bash
py -m unittest -v test_sudoku.py
```

## Conclusion

BFS with constraint checking and propagation successfully solved Sudoku puzzles of different difficulty levels.

The MRV heuristic helps reduce the number of possible states that need to be explored.