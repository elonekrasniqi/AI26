"""Social Golfers Problem: DFS with backtracking, standard-library only."""
from itertools import combinations
from time import perf_counter
import argparse
import random


def solve(g=8, p=4, w=2, max_nodes=200_000, max_seconds=None, stats=None, seed=None, forward_check=True):
    """Return (schedule, explored_nodes), or (None, explored_nodes).

    Raises RuntimeError if the node budget is exhausted (not a proof of impossibility).
    Groups are unordered; each new group contains the smallest unassigned player.
    """
    if min(g, p, w) < 1:
        raise ValueError("g, p and w must be positive")
    if max_nodes < 1 or (max_seconds is not None and max_seconds <= 0):
        raise ValueError("Limits must be positive")
    rng = random.Random(seed) if seed is not None else None
    started = perf_counter()
    if stats is not None:
        stats.update(nodes=0, backtracks=0, elapsed=0.0)
    n = g * p
    if w * (p - 1) > n - 1:
        return None, 0  # Necessary counting bound, not sufficient.

    first_week = [tuple(range(i, i + p)) for i in range(0, n, p)]
    schedule = [first_week]
    used_pairs = set()
    for group in first_week:
        used_pairs.update(combinations(group, 2))
    nodes = 0
    backtracks = 0

    def search_week():
        nonlocal nodes
        if len(schedule) == w:
            return True
        week = []

        def search_group(remaining):
            nonlocal nodes, backtracks
            nodes += 1
            if stats is not None:
                stats.update(nodes=nodes, backtracks=backtracks, elapsed=perf_counter() - started)
            if nodes > max_nodes:
                raise RuntimeError("NODE_LIMIT")
            if max_seconds is not None and perf_counter() - started >= max_seconds:
                raise TimeoutError("TIMEOUT")
            if not remaining:
                schedule.append(week.copy())
                if search_week():
                    return True
                schedule.pop()
                backtracks += 1
                return False

            anchor = remaining[0]
            # A group always starts with the smallest unassigned player:
            # permutations of the groups are not searched separately.
            choices = combinations(remaining[1:], p - 1)
            if rng is not None:
                choices = list(choices)
                rng.shuffle(choices)
            for others in choices:
                group = (anchor,) + others
                pairs = tuple(combinations(group, 2))
                if any(pair in used_pairs for pair in pairs):
                    continue
                selected = set(group)
                rest = tuple(x for x in remaining if x not in selected)
                used_pairs.update(pairs)
                week.append(group)
                # Forward checking: every unassigned player must have enough
                # compatible partners to form a group in this week.
                feasible = True
                if forward_check and rest:
                    for player in rest:
                        partners = sum(1 for other in rest
                                       if other != player and
                                       (min(player, other), max(player, other)) not in used_pairs)
                        if partners < p - 1:
                            feasible = False
                            break
                if feasible and search_group(rest):
                    return True
                week.pop()
                used_pairs.difference_update(pairs)
                backtracks += 1
            return False

        return search_group(tuple(range(n)))

    found = search_week()
    if stats is not None:
        stats.update(nodes=nodes, backtracks=backtracks, elapsed=perf_counter() - started)
    return (schedule if found else None), nodes


def validate(schedule, g, p):
    n = g * p
    seen = set()
    for week in schedule:
        if len(week) != g or any(len(group) != p for group in week):
            return False
        if sorted(x for group in week for x in group) != list(range(n)):
            return False
        for group in week:
            for pair in combinations(sorted(group), 2):
                if pair in seen:
                    return False
                seen.add(pair)
    return True


def compare_weeks(g=8, p=4, weeks=(2, 3, 4, 5), max_nodes=200_000,
                  max_seconds=5.0, show_schedule=False, seed=None, forward_check=True):
    """Run each week count independently and report results without false claims."""
    print(f"Players: {g * p} | Groups: {g} | Players/group: {p}")
    print(f"Limits per case: {max_nodes} nodes, {max_seconds} seconds")
    print(f"{'Weeks':>5}  {'Status':<13} {'Nodes':>12} {'Backtracks':>12} {'Seconds':>10}")
    for w in weeks:
        stats = {}
        try:
            schedule, _ = solve(g, p, w, max_nodes=max_nodes,
                                max_seconds=max_seconds, stats=stats,
                                seed=seed, forward_check=forward_check)
            if schedule is None:
                status = "BOUND_EXCEEDED" if w * (p - 1) > g * p - 1 else "NO_SOLUTION"
            else:
                status = "VALID" if validate(schedule, g, p) else "INVALID"
        except TimeoutError:
            schedule, status = None, "TIMEOUT"
        except RuntimeError as exc:
            if str(exc) != "NODE_LIMIT":
                raise
            schedule, status = None, "NODE_LIMIT"
        print(f"{w:>5}  {status:<13} {stats['nodes']:>12,} "
              f"{stats['backtracks']:>12,} {stats['elapsed']:>10.3f}")
        if show_schedule and schedule is not None:
            for week_index, week in enumerate(schedule, 1):
                print(f"  Week {week_index}:")
                for group_index, group in enumerate(week, 1):
                    print(f"    Group {group_index}: {group}")
    print("VALID = found; NO_SOLUTION = exhaustive; TIMEOUT/NODE_LIMIT = unknown.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Social Golfers DFS + Backtracking")
    parser.add_argument("--weeks", type=int, nargs="+", default=[2, 3, 4, 5])
    parser.add_argument("--groups", type=int, default=8)
    parser.add_argument("--players-per-group", type=int, default=4)
    parser.add_argument("--max-nodes", type=int, default=200_000)
    parser.add_argument("--max-seconds", type=float, default=5.0)
    parser.add_argument("--show-schedule", action="store_true")
    parser.add_argument("--seed", type=int, default=None,
                        help="Randomize DFS candidate order reproducibly")
    parser.add_argument("--no-forward-check", action="store_true")
    args = parser.parse_args()
    compare_weeks(args.groups, args.players_per_group, args.weeks,
                  args.max_nodes, args.max_seconds, args.show_schedule,
                  args.seed, not args.no_forward_check)
