from astar import solve, display
from heuristics import HEURISTICS
from time import perf_counter

if __name__ == '__main__':
    for n, blocked in [(4,{(0,0),(2,2)}),(8,{(0,0),(1,2),(3,4)}),(8,{(0,c) for c in range(8)})]:
        print(f'\nN={n}, blocked={sorted(blocked)}')
        for name in HEURISTICS:
            start=perf_counter()
            solution,nodes=solve(n,blocked,name)
            print(f'{name:16} nodes={nodes:6} time={perf_counter()-start:.6f}s solution={solution}')
