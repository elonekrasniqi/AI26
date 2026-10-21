"""Sudoku solver using breadth-first search and constraint-based backtracking."""
import argparse
from collections import deque
from time import perf_counter

PUZZLES = {
    'easy': '530070000600195000098000060800060003400803001700020006060000280000419005000080079',
    'medium': '000260701680070090190004500820100040004602900050003028009300074040050036703018000',
    'hard': '000000907000420180000705026100904000050000040000507009920108000034059000507000000',
}


def candidates(board, pos):
    row, col = divmod(pos, 9)
    used = set(board[row * 9:row * 9 + 9])
    used.update(board[col::9])
    start_r, start_c = row // 3 * 3, col // 3 * 3
    used.update(board[r * 9 + c] for r in range(start_r, start_r + 3)
                for c in range(start_c, start_c + 3))
    return set(range(1, 10)) - used


def valid_board(board):
    if len(board) != 81 or any(not isinstance(v, int) or v < 0 or v > 9 for v in board):
        return False
    units = []
    units.extend(board[i * 9:(i + 1) * 9] for i in range(9))
    units.extend(board[i::9] for i in range(9))
    units.extend([board[r * 9 + c] for r in range(br, br + 3)
                  for c in range(bc, bc + 3)] for br in (0, 3, 6) for bc in (0, 3, 6))
    return all(len([v for v in unit if v]) == len(set(v for v in unit if v)) for unit in units)


def propagate(board):
    """Fill forced cells; return None on contradiction."""
    board = list(board)
    while True:
        changed = False
        for pos, value in enumerate(board):
            if value == 0:
                opts = candidates(board, pos)
                if not opts:
                    return None
                if len(opts) == 1:
                    board[pos] = next(iter(opts))
                    changed = True
        if not changed:
            return tuple(board)


def solve(puzzle, max_nodes=100000):
    """BFS over partial boards; rejected branches are backtracked by trying siblings."""
    if isinstance(puzzle, str):
        if len(puzzle) != 81 or any(c not in '0123456789.' for c in puzzle):
            raise ValueError('Puzzle must contain 81 digits/dots')
        board = tuple(0 if c == '.' else int(c) for c in puzzle)
    else:
        board = tuple(puzzle)
    if not valid_board(board):
        raise ValueError('Invalid Sudoku input')
    initial = propagate(board)
    if initial is None:
        return None, 0, 0
    queue = deque([initial])
    nodes = backtracks = 0
    while queue:
        if nodes >= max_nodes:
            raise RuntimeError('Node limit reached; solution status unknown')
        state = queue.popleft()
        nodes += 1
        if 0 not in state:
            return list(state), nodes, backtracks
        choices = [(len(opts := candidates(state, pos)), pos, opts)
                   for pos, value in enumerate(state) if value == 0]
        _, pos, opts = min(choices, key=lambda x: (x[0], x[1]))
        for value in sorted(opts):
            next_board = list(state)
            next_board[pos] = value
            child = propagate(next_board)
            if child is None:
                backtracks += 1
            else:
                queue.append(child)
    return None, nodes, backtracks


def display(board):
    for r in range(9):
        print(' '.join(str(v) for v in board[r * 9:r * 9 + 9]))


def main():
    parser = argparse.ArgumentParser(description='Sudoku BFS with backtracking')
    parser.add_argument('--level', choices=['easy', 'medium', 'hard', 'all'], default='all')
    parser.add_argument('--max-nodes', type=int, default=100000)
    parser.add_argument('--show-board', action='store_true')
    args = parser.parse_args()
    levels = PUZZLES if args.level == 'all' else [args.level]
    for level in levels:
        start = perf_counter()
        try:
            solution, nodes, backtracks = solve(PUZZLES[level], args.max_nodes)
            status = 'SOLVED' if solution else 'NO SOLUTION'
        except RuntimeError:
            solution, nodes, backtracks, status = None, args.max_nodes, '-', 'NODE LIMIT'
        print(f'{level.upper():6} | {status:11} | nodes: {nodes} | backtracks: {backtracks} | {perf_counter()-start:.4f}s')
        if solution and args.show_board:
            display(solution)
            print()


if __name__ == '__main__':
    main()
