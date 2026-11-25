"""SAT seating model, CNF encoder and PySAT solver."""
GUESTS = 100
TABLES = 10
CAPACITY = 10


def var(guest, table):
    """Positive DIMACS variable ID; guest and table are zero-based."""
    if not (0 <= guest < GUESTS and 0 <= table < TABLES):
        raise ValueError('Guest/table index out of range')
    return guest * TABLES + table + 1


def validate_assignment(assignment, genders, apart=(), together=()):
    """assignment maps guest index -> table index; genders maps guest -> 'F'/'M'."""
    if set(assignment) != set(range(GUESTS)) or set(genders) != set(range(GUESTS)):
        return False
    if any(t not in range(TABLES) for t in assignment.values()):
        return False
    if any(g not in ('F', 'M') for g in genders.values()):
        return False
    for t in range(TABLES):
        members = [i for i in range(GUESTS) if assignment[i] == t]
        if len(members) != CAPACITY:
            return False
        female = sum(genders[i] == 'F' for i in members)
        if not 4 <= female <= 6:
            return False
    return (all(assignment[a] != assignment[b] for a, b in apart)
            and all(assignment[a] == assignment[b] for a, b in together))


# Use cardinality encodings, e.g. PySAT CardEnc, and solve actual input lists.


def build_cnf(genders, apart=(), together=()):
    """Sequential counter encoding with unique auxiliary IDs."""
    if set(genders) != set(range(100)) or any(g not in ('F','M') for g in genders.values()):
        raise ValueError('Provide genders for all 100 guests')
    clauses = []
    top = 1000
    def atmost(xs, k):
        nonlocal top
        if k < 0:
            clauses.append([]); return
        if k >= len(xs): return
        if k == 0:
            clauses.extend([-x] for x in xs); return
        # s[i,j] means at least j of the first i literals are true.
        prev = {}
        for i, x in enumerate(xs, 1):
            curr = {}
            for j in range(1, min(i,k)+1):
                top += 1; curr[j] = top
                if j == 1: clauses.append([-x, top])
                if j in prev: clauses.append([-prev[j], top])
                if j-1 in prev: clauses.append([-x, -prev[j-1], top])
            if k in prev: clauses.append([-x, -prev[k]])
            prev = curr
    def between(xs, lo, hi):
        atmost(xs,hi); atmost([-x for x in xs],len(xs)-lo)
    for i in range(100): between([var(i,t) for t in range(10)],1,1)
    for t in range(10):
        between([var(i,t) for i in range(100)],10,10)
        between([var(i,t) for i in range(100) if genders[i]=='F'],4,6)
        for a,b in apart: clauses.append([-var(a,t),-var(b,t)])
        for a,b in together: clauses.extend([[-var(a,t),var(b,t)],[var(a,t),-var(b,t)]])
    return top, clauses


def solve(genders, apart=(), together=(), output='seating.cnf'):
    from pysat.solvers import Solver
    top, clauses = build_cnf(genders, apart, together)
    with open(output,'w') as f:
        f.write(f'p cnf {top} {len(clauses)}\n')
        for c in clauses: f.write(' '.join(map(str,c))+' 0\n')
    with Solver(name='g3', bootstrap_with=clauses) as solver:
        if not solver.solve(): return None
        positive = set(solver.get_model())
    result = {i:t for i in range(100) for t in range(10) if var(i,t) in positive}
    assert validate_assignment(result,genders,apart,together)
    return result

if __name__ == '__main__':
    import argparse, json
    p=argparse.ArgumentParser(); p.add_argument('--input'); p.add_argument('--output',default='seating.cnf'); a=p.parse_args()
    data=json.load(open(a.input)) if a.input else {'genders':['F' if i%2==0 else 'M' for i in range(100)],'apart':[[0,4]],'together':[[1,6]]}
    result=solve(dict(enumerate(data['genders'])),data.get('apart',[]),data.get('together',[]),a.output)
    if result is None: print('UNSAT')
    else:
        print('SAT')
        for t in range(10): print(f'Table {t+1}:', [f'M{i+1}' for i in result if result[i]==t])
