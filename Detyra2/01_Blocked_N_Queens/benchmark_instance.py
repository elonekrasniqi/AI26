import argparse,re
from pathlib import Path
from astar import solve

def parse(text):
    nums={int(x) for x in re.findall(r'num\(\s*(\d+)\s*\)\s*\.',text)}
    if not nums or nums!=set(range(1,max(nums)+1)): raise ValueError('Invalid num facts')
    blocks={(int(a)-1,int(b)-1) for a,b in re.findall(r'block\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\.',text)}
    return max(nums),blocks

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('input'); a=p.parse_args(); n,b=parse(Path(a.input).read_text())
    for h in ('remaining','forward_check','matching'):
        s,k=solve(n,b,h); print(h,k,'UNSAT' if s is None else ' '.join(f'queen({r+1},{c+1}).' for r,c in enumerate(s)))
