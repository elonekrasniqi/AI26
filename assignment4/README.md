# Assignment 4 – Search Trees

## Problem Description

This assignment focuses on constructing search trees for three problems:

1. **8-Puzzle**
2. **Missionaries and Cannibals**
3. **Rotating Workforce Scheduling**

The main objective is to represent the initial state, possible transitions, and goal states using search trees.

Breadth-First Search (BFS) is used as the search approach. It explores states level by level and avoids repeatedly expanding previously discovered states.

The following sections explain the problem representations and the manually constructed search tree diagrams.

---

## 1. 8-Puzzle

### Problem Description

The 8-Puzzle consists of a 3×3 grid containing eight numbered tiles and one empty space.

The objective is to rearrange the tiles into the goal configuration by moving the empty space up, down, left, or right.

### Problem Representation

- **Variables:** Positions of the eight numbered tiles and the empty space.
- **Domain:** Nine positions in the 3×3 grid.
- **Constraints:**
  - Each numbered tile appears exactly once.
  - Only adjacent tiles can swap positions with the empty space.
  - Movements must remain inside the grid.
- **Objective Function:** Reach the goal configuration using the minimum number of moves.
- **Search Space (Landscape):** All reachable configurations of the puzzle, where each valid movement produces another state.

### Initial State

```text
1 2 3
4 _ 6
7 5 8
```

### Goal State

```text
1 2 3
4 5 6
7 8 _
```

### Search Tree Visualization

The search tree starts with the initial configuration, where the empty space is located in the center of the grid.

Since the empty space is in the center, four movements are possible: Up, Down, Left, and Right.

Each movement creates a new child node representing a different puzzle configuration.

The diagram illustrates the first level of possible movements and continues along the branch that leads toward the goal configuration.

Moving the empty space down produces the state:

```text
1 2 3
4 5 6
7 _ 8
```

Moving it right from this state reaches the goal:

```text
1 2 3
4 5 6
7 8 _
```

[View 8-Puzzle Search Tree](1.pdf)

### Results

- Initial state: `123/4_6/758`
- Goal state: `123/456/78_`
- Shortest solution: **2 moves**
- Solution path: **Down → Right**
- Goal depth: **2**

The diagram demonstrates how valid movements generate new puzzle states and how the goal can be reached through a sequence of transitions.

---

## 2. Missionaries and Cannibals

### Problem Description

Three missionaries and three cannibals must cross a river using a boat that can carry one or two people at a time.

The objective is to transport everyone safely from the left bank to the right bank.

The main restriction is that cannibals cannot outnumber missionaries on either bank when missionaries are present.

### Problem Representation

- **Variables:** Number of missionaries and cannibals on the left bank and the boat position.
- **Domain:** Missionary and cannibal counts from 0 to 3, with the boat positioned on the left or right bank.
- **Constraints:**
  - The boat carries one or two people.
  - The boat cannot cross the river empty.
  - Cannibals cannot outnumber missionaries on either bank when missionaries are present.
  - Only people on the same bank as the boat can board it.
- **Objective Function:** Transport everyone safely using the minimum number of crossings.
- **Search Space (Landscape):** Valid combinations of missionaries, cannibals, and boat positions, connected by possible crossings.

### State Representation

Each state is represented as:

`(M, C, B)`

Where:

- `M` = Number of missionaries on the left bank.
- `C` = Number of cannibals on the left bank.
- `B` = Boat position (`L` = Left, `R` = Right).

### Initial State

`(3, 3, L)`

All three missionaries, three cannibals, and the boat are on the left bank.

### Goal State

`(0, 0, R)`

All missionaries and cannibals have crossed to the right bank.

### Search Tree Visualization

The search tree begins with the initial state `(3, 3, L)`.

From this state, three valid first crossings are possible:

- One cannibal crosses: `(3, 2, R)`
- Two cannibals cross: `(3, 1, R)`
- One missionary and one cannibal cross: `(2, 2, R)`

The diagram then follows a valid solution path through the middle branch, starting with two cannibals crossing the river.

At each step, the boat changes sides and the number of missionaries and cannibals on the left bank is updated.

The solution requires some people to return with the boat so that the remaining people can cross safely.

The diagram also shows an alternative state near the end of the solution.

[View Missionaries and Cannibals Search Tree](2.pdf)

### Solution Path

| Step | Boat Movement | State |
|---|---|---|
| 0 | Initial State | (3,3,L) |
| 1 | 2C → | (3,1,R) |
| 2 | 1C ← | (3,2,L) |
| 3 | 2C → | (3,0,R) |
| 4 | 1C ← | (3,1,L) |
| 5 | 2M → | (1,1,R) |
| 6 | 1M + 1C ← | (2,2,L) |
| 7 | 2M → | (0,2,R) |
| 8 | 1C ← | (0,3,L) |
| 9 | 2C → | (0,1,R) |
| 10 | 1M ← | (1,1,L) |
| 11 | 1M + 1C → | (0,0,R) |

### Results

- Initial state: `(3,3,L)`
- Goal state: `(0,0,R)`
- Shortest solution: **11 crossings**
- All crossings in the selected solution satisfy the safety constraints.

The diagram illustrates one shortest solution path, together with selected alternative states. It is a simplified representation rather than the complete BFS search tree.

---

## 3. Rotating Workforce Scheduling

### Problem Description

Rotating Workforce Scheduling involves assigning employees to work on different days while respecting scheduling constraints.

For this example, we use:

- **3 employees:** A, B, C
- **3 working days**
- **1 employee assigned per day**

The objective is to create a schedule where each employee is assigned exactly once during the three-day period.

### Problem Representation

- **Variables:** Employee assigned to each working day.
- **Domain:** Employees A, B, and C.
- **Constraints:**
  - Each day must have exactly one assigned employee.
  - Each employee must be assigned exactly once.
  - An employee cannot be assigned to multiple days.
- **Objective Function:** Construct a complete schedule that satisfies all assignment constraints.
- **Search Space (Landscape):** All possible partial schedules created by assigning available employees to the next day.

### Initial State

`[_, _, _]`

All three days are initially unassigned.

### Goal State

A complete schedule containing each employee exactly once, such as:

`[A, B, C]`

### Search Tree Visualization

The search tree begins with an empty schedule.

**Level 0 – Initial State**

No employees have been assigned.

`[_, _, _]`

**Level 1 – First Assignment**

The first day can be assigned to employee A, B, or C.

- `[A, _, _]`
- `[B, _, _]`
- `[C, _, _]`

**Level 2 – Second Assignment**

For the second day, only employees who have not yet been assigned can be selected.

For example, if employee A is assigned to the first day, the second day can be assigned to either B or C.

This produces:

- `[A, B, _]`
- `[A, C, _]`

The same process is repeated for the other branches.

**Level 3 – Final Assignment**

The remaining employee is assigned to the third day.

At this level, all schedules are complete and satisfy the constraints.

[View Workforce Scheduling Search Tree](3.pdf)

### Results

The search tree produces six valid schedules:

| Schedule | Day 1 | Day 2 | Day 3 |
|---|---|---|---|
| 1 | A | B | C |
| 2 | A | C | B |
| 3 | B | A | C |
| 4 | B | C | A |
| 5 | C | A | B |
| 6 | C | B | A |

The number of possible schedules is:

`3 × 2 × 1 = 6`

The complete search tree contains:

- Level 0: **1 initial state**
- Level 1: **3 states**
- Level 2: **6 states**
- Level 3: **6 goal states**
- Total: **16 nodes**

The diagram demonstrates how each assignment reduces the number of available employees until a complete schedule is created.

---

## 4. Search Tree Construction

For all three problems, the search process follows the same general principles:

1. Define the initial state.
2. Identify the possible actions.
3. Generate successor states.
4. Check whether the generated states satisfy the problem constraints.
5. Avoid unnecessary repeated exploration.
6. Continue until a goal state is reached.

The diagrams illustrate these principles using three different types of problems: tile movement, river crossing, and employee assignment.

---

## 5. Conclusion

In this assignment, search trees were constructed for the 8-Puzzle, Missionaries and Cannibals, and Rotating Workforce Scheduling problems.

The 8-Puzzle demonstrates how moving an empty space creates new puzzle configurations and how the goal can be reached in two moves.

Missionaries and Cannibals demonstrates how constraints affect the available actions and how a safe solution can be achieved in 11 crossings.

Rotating Workforce Scheduling demonstrates how a schedule can be constructed through a sequence of assignments, producing six valid schedules for three employees and three working days.

These examples show how search trees represent states, decisions, and transitions, and how systematic exploration can be used to find valid solutions.