"""CSP constraint checker for a 9x9 Killer Sudoku grid.

A cage is a tuple (target_sum, [(row,col), ...]); indices zero-based.
Includes a manual CSP solver.
"""


def validate(grid, cages):
    if len(grid) != 9 or any(len(row) != 9 for row in grid):
        return False
    if any(not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 9
           for row in grid for v in row):
        return False
    target = set(range(1, 10))
    for r in range(9):
        if set(grid[r]) != target or {grid[i][r] for i in range(9)} != target:
            return False
    for r0 in (0, 3, 6):
        for c0 in (0, 3, 6):
            if {grid[r][c] for r in range(r0, r0 + 3)
                for c in range(c0, c0 + 3)} != target:
                return False
    seen = set()
    for total, cells in cages:
        if not cells or len(set(map(tuple, cells))) != len(cells):
            return False
        if any(not (0 <= r < 9 and 0 <= c < 9) for r, c in cells):
            return False
        if seen.intersection(map(tuple, cells)):
            return False
        seen.update(map(tuple, cells))
        vals = [grid[r][c] for r, c in cells]
        if len(vals) != len(set(vals)) or sum(vals) != total:
            return False
    return len(seen) == 81




def solve(cages, givens=None):
    """Manual CSP: MRV, forward checking, cage combination filtering."""
    from itertools import combinations
    cells = [(r,c) for r in range(9) for c in range(9)]
    groups = [[(r,c) for c in range(9)] for r in range(9)] + [[(r,c) for r in range(9)] for c in range(9)] + [[(r,c) for r in range(a,a+3) for c in range(b,b+3)] for a in (0,3,6) for b in (0,3,6)]
    cages = [(s,[tuple(c) for c in cs]) for s,cs in cages]
    if sorted(c for _,cs in cages for c in cs)!=cells or any(not 1<=len(cs)<=9 for _,cs in cages): raise ValueError('Cages must partition the grid')
    combos = [(cs,[set(x) for x in combinations(range(1,10),len(cs)) if sum(x)==s]) for s,cs in cages]
    domains = {c:set(range(1,10)) for c in cells}
    for c,v in (givens or {}).items(): domains[c]={v} if v in range(1,10) else set()
    def propagate(d):
        while True:
            old=sum(map(len,d.values()))
            for group in groups+[cs for _,cs in cages]:
                fixed=[next(iter(d[c])) for c in group if len(d[c])==1]
                if len(set(fixed))!=len(fixed): return False
                for c in group:
                    if len(d[c])>1: d[c]-=set(fixed)
            for cs, options in combos:
                valid=[o for o in options if all(d[c]&o for c in cs) and all(len(d[c])!=1 or d[c]<=o for c in cs)]
                if not valid: return False
                allowed=set.union(*valid)
                for c in cs: d[c]&=allowed
            if any(not v for v in d.values()): return False
            if sum(map(len,d.values()))==old: return True
    def search(d):
        if not propagate(d): return None
        pending=[c for c in cells if len(d[c])>1]
        if not pending:
            grid=[[next(iter(d[r,c])) for c in range(9)] for r in range(9)]
            return grid if validate(grid,cages) else None
        c=min(pending,key=lambda c:len(d[c]))
        for v in sorted(d[c]):
            nxt={k:s.copy() for k,s in d.items()}; nxt[c]={v}
            result=search(nxt)
            if result is not None: return result
        return None
    return search(domains)

if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(); p.add_argument('--input',default=str(Path(__file__).with_name('example.json'))); a=p.parse_args()
    data=json.load(open(a.input)); grid=solve(data['cages'])
    if grid is None: print('UNSAT')
    else:
        for row in grid: print(*row)
        print('Valid:',validate(grid,data['cages']))
