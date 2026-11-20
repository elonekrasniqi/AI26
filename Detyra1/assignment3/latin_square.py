"""Latin Square solver using IDDFS and backtracking (standard library only)."""
import argparse
import time


def valid(board):
    n = len(board)
    if not n or any(len(row) != n for row in board):
        return False
    for row in board:
        values = [v for v in row if v != 0]
        if any(not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= n for v in values):
            return False
        if len(values) != len(set(values)):
            return False
    for col in range(n):
        values = [board[row][col] for row in range(n) if board[row][col] != 0]
        if len(values) != len(set(values)):
            return False
    return True


def solve(board):
    """Return (solution or None, stats). 0 means an empty cell."""
    if not valid(board):
        raise ValueError('Invalid starting Latin Square')
    grid = [row[:] for row in board]
    n = len(grid)
    empty = [(r, c) for r in range(n) for c in range(n) if grid[r][c] == 0]
    stats = {'nodes': 0, 'backtracks': 0, 'depth_limit': None}

    def dfs(depth, limit):
        stats['nodes'] += 1
        if depth == len(empty):
            return True
        if depth == limit:
            return False
        # Choose the empty cell with the fewest available values (MRV).
        best = None
        best_options = None
        for k in range(depth, len(empty)):
            r, c = empty[k]
            used = set(grid[r]) | {grid[i][c] for i in range(n)}
            options = [v for v in range(1, n + 1) if v not in used]
            if not options:
                return False
            if best_options is None or len(options) < len(best_options):
                best, best_options = k, options
        empty[depth], empty[best] = empty[best], empty[depth]
        r, c = empty[depth]
        for value in best_options:
            grid[r][c] = value
            if dfs(depth + 1, limit):
                return True
            grid[r][c] = 0
            stats['backtracks'] += 1
        empty[depth], empty[best] = empty[best], empty[depth]
        return False

    # IDDFS: restart depth-limited DFS with increasing depth limits.
    for limit in range(len(empty) + 1):
        stats['depth_limit'] = limit
        if dfs(0, limit):
            return grid, stats
    return None, stats


def main():
    parser = argparse.ArgumentParser(description='Latin Square using IDDFS + Backtracking')
    parser.add_argument('--size', type=int, default=4)
    parser.add_argument('--show-board', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.size <= 7:
        parser.error('size must be between 1 and 7 for this demo')
    n = args.size
    # Fixing first row and first column breaks label symmetries and
    # leaves a meaningful search for the remaining cells.
    board = [[0] * n for _ in range(n)]
    board[0] = list(range(1, n + 1))
    for r in range(n):
        board[r][0] = r + 1
    start = time.perf_counter()
    result, stats = solve(board)
    elapsed = time.perf_counter() - start
    print(f'Size: {n}x{n} | Status: {"SOLVED" if result else "NO_SOLUTION"} | '
          f'Nodes: {stats["nodes"]} | Backtracks: {stats["backtracks"]} | '
          f'Time: {elapsed:.4f}s')
    if result and args.show_board:
        for row in result:
            print(' '.join(map(str, row)))


if __name__ == '__main__':
    main()
