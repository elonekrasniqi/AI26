import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_queens():
    import sys
    sys.path.insert(0, str(ROOT / '01_Blocked_N_Queens'))
    mod = load('01_Blocked_N_Queens/astar.py', 'astar')
    sol, nodes = mod.solve(4, {(0, 0), (2, 2)})
    assert sol is not None and len(sol) == 4 and nodes > 0
    assert all((r, c) not in {(0, 0), (2, 2)} for r, c in enumerate(sol))
    assert len(set(sol)) == 4
    assert len({r - c for r, c in enumerate(sol)}) == 4
    assert len({r + c for r, c in enumerate(sol)}) == 4


def test_sat_var():
    mod = load('02_SAT_Problem/sat_solver.py', 'sat_solver')
    assert mod.var(0, 0) == 1
    assert mod.var(99, 9) == 1000


def test_killer_rejects_empty():
    mod = load('03_Killer_Sudoku/killer_sudoku.py', 'killer_sudoku')
    assert not mod.validate([[0] * 9 for _ in range(9)], [])


def test_annealing_engine():
    mod = load('04_Torso_Decompositions/local_search.py', 'local_search')
    best, score = mod.simulated_annealing(10, lambda x, rng: max(0, x - 1),
                                          lambda x: x, steps=20)
    assert best == 0 and score == 0


def test_cnf_generation():
    m=load('02_SAT_Problem/sat_solver.py','sat_solver')
    top, clauses=m.build_cnf({i:'F' if i%2==0 else 'M' for i in range(100)},[(0,4)],[(1,6)])
    assert top>1000 and all(0<abs(x)<=top for c in clauses for x in c)
    assert [-m.var(0,0),-m.var(4,0)] in clauses
    assert [-m.var(1,0),m.var(6,0)] in clauses


def test_killer_solve():
    import json
    m=load('03_Killer_Sudoku/killer_sudoku.py','killer_sudoku')
    cages=json.loads((ROOT/'03_Killer_Sudoku/example.json').read_text())['cages']
    assert m.validate(m.solve(cages),cages)


def test_torso():
    m=load('04_Torso_Decompositions/local_search.py','local_search')
    g=[{1},{0,2},{1}]
    assert m.fitness(g,((1,0,2),0))==(2,0)
    assert m.fitness(g,((1,0,2),1))==(1,1)
    for p,s in m.optimize(g,10): assert p==m.fitness(g,s)
