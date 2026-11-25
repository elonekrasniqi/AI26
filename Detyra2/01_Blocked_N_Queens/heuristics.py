"""Unit-cost heuristics; infinity denotes a provably impossible state."""
from math import inf


def domains(state, n, blocked):
    return [set(c for c in range(n) if (r,c) not in blocked and all(
        c != q for q in state) and all(abs(r-i) != abs(c-q)
        for i,q in enumerate(state))) for r in range(len(state), n)]


def remaining_queens(state, n, blocked):
    return n-len(state)


def forward_check(state, n, blocked):
    return inf if any(not d for d in domains(state,n,blocked)) else n-len(state)


def matching(state, n, blocked):
    ds = domains(state,n,blocked)
    owner = {}
    def augment(r, seen):
        for c in sorted(ds[r]):
            if c in seen:
                continue
            seen.add(c)
            if c not in owner or augment(owner[c],seen):
                owner[c] = r
                return True
        return False
    return n-len(state) if all(augment(r,set()) for r in range(len(ds))) else inf

HEURISTICS = {'remaining': remaining_queens, 'forward_check': forward_check, 'matching': matching}
