from collections import deque

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
START = (1, 2, 3, 4, 5, 6, 7, 0, 8)


def neighbors(state):
    zero = state.index(0)
    r, c = divmod(zero, 3)
    for move, nr, nc in [('UP', r-1, c), ('DOWN', r+1, c), ('LEFT', r, c-1), ('RIGHT', r, c+1)]:
        if 0 <= nr < 3 and 0 <= nc < 3:
            other = nr * 3 + nc
            nxt = list(state)
            nxt[zero], nxt[other] = nxt[other], nxt[zero]
            yield move, tuple(nxt)


def search_tree(start=START, max_depth=3):
    if sorted(start) != list(range(9)):
        raise ValueError('Board must contain numbers 0 through 8 exactly once')
    queue = deque([(start, 0)])
    visited = {start}
    edges = []
    parent = {start: None}
    while queue:
        state, depth = queue.popleft()
        if depth >= max_depth:
            continue
        for move, nxt in neighbors(state):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = (state, move)
                edges.append((state, move, nxt))
                queue.append((nxt, depth + 1))
    return edges, parent


def format_board(state):
    return '/'.join(''.join(str(x) if x else '_' for x in state[i:i+3]) for i in (0, 3, 6))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--depth', type=int, default=2)
    args = parser.parse_args()
    edges, _ = search_tree(max_depth=args.depth)
    print('8-Puzzle Search Tree (BFS)')
    print('Start:', format_board(START))
    print('Goal: ', format_board(GOAL))
    for src, move, dst in edges:
        print(f'{format_board(src)} --{move}--> {format_board(dst)}')
    print('States:', len(edges) + 1)
