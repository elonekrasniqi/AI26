# Assignment 4 – Search Trees

## Problem Description

This assignment focuses on building search trees for three problems:

1. **8-Puzzle**
2. **Missionaries and Cannibals**
3. **Rotating Workforce Scheduling**

The goal is to represent possible states and transitions between them using search trees.

We use **Breadth-First Search (BFS)** to explore states level by level.

## 1. 8-Puzzle

### Problem Representation

The 8-Puzzle consists of a 3×3 grid with 8 numbered tiles and one empty space.

**Variables:** The positions of the 8 tiles and the empty space.

**Domain:** The 9 positions in the grid.

**Constraints:**
- Each tile appears exactly once.
- Only the empty space can be moved by swapping it with an adjacent tile.
- Moves must stay inside the grid.

**Objective Function:** Reach the goal arrangement using the minimum number of moves.

**Search Space (Landscape):** Each valid arrangement of the tiles represents a state. The empty space can move up, down, left, or right when the move is valid.

### Algorithm

BFS explores the possible states level by level. It uses a queue and avoids visiting the same state more than once.

The search tree is generated up to a specified depth.

### Results

- Initial state: `123/456/7_8`
- Goal state: `123/456/78_`
- Explored states: **9**
- Search depth: **2**
- The goal can be reached with one move to the right.

## 2. Missionaries and Cannibals

### Problem Representation

Three missionaries and three cannibals must cross a river using a boat that can carry one or two people.

**Variables:** Number of missionaries and cannibals on the starting bank, and the boat position.

**Domain:** Missionary and cannibal counts from 0 to 3, and boat position 0 or 1.

**Constraints:**
- The boat carries one or two people.
- Cannibals cannot outnumber missionaries on either bank when missionaries are present.
- The number of people must remain valid.

**Objective Function:** Move everyone to the opposite bank using the minimum number of crossings.

**Search Space (Landscape):** Each state represents the number of people on the starting bank and the boat position. Transitions represent possible boat crossings.

### Algorithm

BFS explores valid crossings and avoids repeated states.

It also finds the shortest solution path.

### Results

- Initial state: `(3, 3, 0)`
- Goal state: `(0, 0, 1)`
- Explored states: **16**
- Shortest solution: **11 crossings**

## 3. Rotating Workforce Scheduling

### Problem Representation

The problem consists of assigning employees to work shifts over several days.

In our example, we have:

- 3 employees: A, B, C
- 3 shifts: Morning, Evening, Night
- 3 working days

**Variables:** The employee assigned to each shift on each day.

**Domain:** Employees A, B, and C.

**Constraints:**
- Each shift must have one employee.
- Each employee works one shift per day.
- An employee cannot work the same shift on two consecutive days.

**Objective Function:** Create a valid rotating schedule that satisfies all constraints.

**Search Space (Landscape):** Each state represents a partial work schedule. New states are created by assigning employees to shifts for the next day.

### Algorithm

BFS explores possible daily assignments and keeps only schedules that satisfy the constraints.

### Results

- Employees: **3**
- Days: **3**
- Shifts per day: **3**
- Generated nodes: **43**

## How to Run

Run the 8-Puzzle search tree:

```bash
py eight_puzzle.py --depth 2
```

Run Missionaries and Cannibals:

```bash
py missionaries_cannibals.py
```

Run Rotating Workforce Scheduling:

```bash
py workforce_scheduling.py --days 3
```

Run the automated tests:

```bash
py -m unittest -v test_search_trees.py
```

All **3 automated tests passed**.

## Conclusion

BFS was used to build search trees for three different problems.

The results show how BFS explores possible states while checking constraints and avoiding repeated states.

All three implementations were executed and tested successfully.