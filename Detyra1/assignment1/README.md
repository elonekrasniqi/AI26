# Social Golfers Problem

## 1. Problem Description

The Social Golfers Problem consists of dividing players into groups over several weeks so that no two players play together more than once.

In this task, we have:
- 32 players
- 8 groups
- 4 players per group
- A variable number of weeks

The goal is to find a valid schedule for as many weeks as possible.

## 2. Problem Representation

We represent the problem using:

- **Variables:** `X[w][p]` represents the group assigned to player `p` in week `w`.
- **Domain:** Each variable can take a value from 0 to 7 (group numbers).
- **Constraints:**
  - Each player belongs to exactly one group per week.
  - Each group contains exactly 4 players.
  - Two players cannot be in the same group more than once.


## 3. Objective Function

The objective is to maximize the number of valid weeks:

$$
\max w
$$

For a fixed number of weeks, the goal is to find a schedule that satisfies all constraints.

## 4. Search Space (Landscape)

The number of ways to divide 32 players into 8 unordered groups of 4 is:

$$
S = \frac{32!}{(4!)^8 \cdot 8!}
$$

For `w` weeks, the initial search space is:

$$
S^w
$$

Each player meets 3 other players per week. Since there are 31 other players:

$$
w \leq \left\lfloor \frac{31}{3} \right\rfloor = 10
$$

Therefore, 10 weeks is the theoretical upper bound.


## 5. Implementation

The problem is solved using **Depth-First Search (DFS) with Backtracking**.

The algorithm:
1. Creates groups of 4 players.
2. Checks whether any pair of players has already played together.
3. Continues searching if the group is valid.
4. Uses backtracking when a combination cannot lead to a valid schedule.

Symmetry Breaking and Forward Checking are used to reduce unnecessary searches.

## 6. Experimental Results

The algorithm was tested with 32 players, 8 groups and 4 players per group.

| Weeks | Status | Nodes | Backtracks | Time |
|---|---|---:|---:|---:|
| 2 | VALID | 9 | 0 | 0.002 s |
| 3 | VALID | 18 | 0 | 0.005 s |
| 4 | VALID | 27 | 0 | 0.008 s |
| 5 | VALID | 36 | 0 | 0.011 s |
| 6 | VALID | 571 | 1,240 | 0.114 s |
| 7 | VALID | 14,413 | 20,893 | 6.497 s |
| 8 | TIMEOUT | 23,938 | 36,902 | 10.000 s |
| 9 | TIMEOUT | 23,807 | 36,745 | 10.000 s |
| 10 | TIMEOUT | 23,196 | 36,025 | 10.001 s |

`TIMEOUT` means the algorithm did not find a solution within the given time limit. It does not mean that a solution is impossible.

## 7. How to Run

Run the program:

```bash
py social_golfers.py --weeks 7 --seed 42 --max-seconds 30 --show-schedule
```

Run the tests:

```bash
py -m unittest -v test_social_golfers.py
```

## 8. Conclusion

DFS with Backtracking successfully generated a valid schedule for **7 weeks**.

The algorithm explored 14,413 nodes and performed 20,893 backtracks in 6.497 seconds.

The theoretical upper bound is 10 weeks, but the exact maximum was not determined by our experiments.