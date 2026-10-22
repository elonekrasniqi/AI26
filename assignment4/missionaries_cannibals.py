from collections import deque

START = (3, 3, 0)  # missionaries left, cannibals left, boat: 0 left / 1 right
GOAL = (0, 0, 1)
BOAT_LOADS = ((1, 0), (2, 0), (0, 1), (0, 2), (1, 1))


def valid(state):
    m, c, _ = state
    if not (0 <= m <= 3 and 0 <= c <= 3):
        return False
    return (m == 0 or m >= c) and (3-m == 0 or 3-m >= 3-c)


def neighbors(state):
    m, c, side = state
    sign = -1 if side == 0 else 1
    for dm, dc in BOAT_LOADS:
        nxt = (m + sign*dm, c + sign*dc, 1-side)
        if valid(nxt):
            yield f'M{dm}C{dc}', nxt


def search_tree():
    queue = deque([START])
    parents = {START: None}
    edges = []
    while queue:
        state = queue.popleft()
        for move, nxt in neighbors(state):
            if nxt not in parents:
                parents[nxt] = (state, move)
                edges.append((state, move, nxt))
                queue.append(nxt)
    return edges, parents


def solution_path(parents, goal=GOAL):
    if goal not in parents:
        return None
    path = [goal]
    while parents[path[-1]] is not None:
        path.append(parents[path[-1]][0])
    return list(reversed(path))


if __name__ == '__main__':
    edges, parents = search_tree()
    print('Missionaries and Cannibals Search Tree (BFS)')
    for src, move, dst in edges:
        print(f'{src} --{move}--> {dst}')
    print('States:', len(parents))
    print('Shortest solution path:', solution_path(parents))
