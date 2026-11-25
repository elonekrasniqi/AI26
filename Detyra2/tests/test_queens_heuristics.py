import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'01_Blocked_N_Queens'))
from astar import solve
from heuristics import HEURISTICS, matching, forward_check
from math import inf
import pytest

@pytest.mark.parametrize('name',HEURISTICS)
def test_valid(name):
    blocked={(0,0),(1,2),(3,4)}
    s,_=solve(8,blocked,name)
    assert len(s)==8 and len(set(s))==8
    assert len({r-c for r,c in enumerate(s)})==8
    assert len({r+c for r,c in enumerate(s)})==8
    assert not any((r,c) in blocked for r,c in enumerate(s))

@pytest.mark.parametrize('name',HEURISTICS)
def test_unsatisfiable(name):
    assert solve(4,{(0,c) for c in range(4)},name)[0] is None

def test_matching_stronger():
    blocked={(r,c) for r in range(4) for c in range(1,4)}
    assert forward_check((),4,blocked)==4
    assert matching((),4,blocked)==inf
