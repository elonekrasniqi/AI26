"""A* baseline for blocked N-Queens (one queen per row, unit move cost).

Blocked squares are forbidden placements; this implementation assumes they do
not obstruct attacks. Confirm benchmark-specific semantics with the professor.
"""
import argparse
import heapq
from itertools import count
from math import isinf
from time import perf_counter
from heuristics import HEURISTICS


def solve(n, blocked=(), heuristic='remaining'):
    if n < 1:
        raise ValueError('n must be positive')
    blocked = set(map(tuple, blocked))
    if any(not (0 <= r < n and 0 <= c < n) for r, c in blocked):
        raise ValueError('Blocked square out of range')
    h = HEURISTICS[heuristic]
    tie = count()
    start = ()
    initial = h(start, n, blocked)
    if isinf(initial):
        return None, 0
    heap = [(initial, 0, next(tie), start)]
    explored = 0
    while heap:
        _, g, _, state = heapq.heappop(heap)
        explored += 1
        row = len(state)
        if row == n:
            return state, explored
        for col in range(n):
            if (row, col) in blocked:
                continue
            if any(col == prev or abs(row - r) == abs(col - prev)
                   for r, prev in enumerate(state)):
                continue
            nxt = state + (col,)
            ng = g + 1
            estimate = h(nxt, n, blocked)
            if not isinf(estimate):
                heapq.heappush(heap, (ng + estimate, ng, next(tie), nxt))
    return None, explored


def display(n, solution, blocked):
    for r in range(n):
        print(' '.join('Q' if solution is not None and solution[r] == c
                       else '#' if (r, c) in blocked else '.' for c in range(n)))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=4)
    p.add_argument('--heuristic', choices=HEURISTICS, default='remaining')
    p.add_argument('--blocked', nargs='*', default=[], help='r,c (zero-based)')
    args = p.parse_args()
    blocked = {tuple(map(int, x.split(','))) for x in args.blocked}
    started = perf_counter()
    solution, explored = solve(args.n, blocked, args.heuristic)
    print(f'Elapsed: {perf_counter()-started:.6f} s')
    print('Solution:', solution, '| Explored:', explored)
    if solution is not None:
        display(args.n, solution, blocked)
