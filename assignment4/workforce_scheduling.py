from collections import deque

EMPLOYEES = ('A', 'B', 'C')
SHIFTS = ('Morning', 'Evening', 'Night')


def next_days(schedule):
    # Every day all three shifts are covered by different employees.
    # The same employee must not have the same shift on consecutive days.
    from itertools import permutations
    for assignment in permutations(EMPLOYEES):
        if schedule and any(assignment[i] == schedule[-1][i] for i in range(3)):
            continue
        yield assignment


def search_tree(days=3):
    if days < 0:
        raise ValueError('Days must be nonnegative')
    root = ()
    queue = deque([root])
    edges = []
    while queue:
        schedule = queue.popleft()
        if len(schedule) == days:
            continue
        for assignment in next_days(schedule):
            nxt = schedule + (assignment,)
            edges.append((schedule, assignment, nxt))
            queue.append(nxt)
    return edges


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--days', type=int, default=3)
    args = parser.parse_args()
    edges = search_tree(args.days)
    print('Rotating Workforce Scheduling Search Tree (BFS)')
    print('Each tuple lists employees for:', ', '.join(SHIFTS))
    for src, assignment, dst in edges:
        print(f'{src} --{assignment}--> {dst}')
    print('Nodes:', len(edges) + 1)
