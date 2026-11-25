import argparse, random, time

def bound(graph,rng):
    a=[set(s) for s in graph]; live=set(range(len(a))); lb=0
    while live:
        d=min(map(lambda v:len(a[v]),live)); lb=max(lb,d)
        v=rng.choice([v for v in live if len(a[v])==d]); live.remove(v)
        if not a[v]: continue
        u=min(a[v],key=lambda u:(len(a[u]&a[v]),rng.random()))
        for w in a[v]-{u}:
            a[w].discard(v); a[w].add(u); a[u].add(w)
        a[u].discard(v); a[v].clear()
    return lb
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--graph',required=True); p.add_argument('--seconds',type=float,default=180); args=p.parse_args()
    edges=[tuple(map(int,l.split())) for l in open(args.graph) if l.strip()]; g=[set() for _ in range(1+max(max(e) for e in edges))]
    for u,v in edges: g[u].add(v); g[v].add(u)
    rng=random.Random(42); end=time.monotonic()+args.seconds; best=0; runs=0
    while time.monotonic()<end and best<19:
        b=bound(g,rng); runs+=1
        if b>best: best=b; print('Lower bound:',best,flush=True)
    print({'lower_bound':best,'runs':runs})
