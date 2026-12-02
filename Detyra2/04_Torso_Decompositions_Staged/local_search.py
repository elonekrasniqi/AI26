"""Simulated annealing and ESA-style torso elimination objectives."""
import math
import random


def simulated_annealing(initial, neighbor, objective, steps=1000,
                        start_temperature=1.0, cooling=0.995, seed=42):
    if steps < 0 or start_temperature <= 0 or not 0 < cooling <= 1:
        raise ValueError('Invalid annealing parameters')
    rng = random.Random(seed)
    current = initial
    current_score = objective(current)
    best, best_score = current, current_score
    temperature = start_temperature
    for _ in range(steps):
        candidate = neighbor(current, rng)
        score = objective(candidate)
        delta = score - current_score  # minimization
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current, current_score = candidate, score
            if score < best_score:
                best, best_score = candidate, score
        temperature = max(temperature * cooling, 1e-12)
    return best, best_score




def degrees(graph, order, cap=500):
    if sorted(order)!=list(range(len(graph))): raise ValueError('Invalid permutation')
    adj=[set(s) for s in graph]; result=[]
    for v in order:
        ns=adj[v]; result.append(len(ns))
        if len(ns)>cap: return None
        for u in ns:
            adj[u].update(ns-{u}); adj[u].discard(v)
        adj[v]=set()
    return result


def fitness(graph, state):
    order,t=state
    if not 0<=t<len(graph): raise ValueError('Invalid threshold')
    ds=degrees(graph,order)
    return (501,t) if ds is None else (max(ds[t:]),t)


def min_degree_order(graph):
    adj=[set(s) for s in graph]; live=set(range(len(graph))); order=[]
    while live:
        v=min(live,key=lambda x:(len(adj[x]),x)); ns=adj[v]
        for u in ns: adj[u].update(ns-{u}); adj[u].discard(v)
        live.remove(v); order.append(v)
    return tuple(order)


def optimize(graph,steps=100,seed=42):
    n=len(graph); initial_order=min_degree_order(graph); candidates=[]
    def neighbor(state,rng):
        order,t=state; order=list(order)
        if n>1 and rng.random()<.7:
            a,b=rng.sample(range(n),2); order[a],order[b]=order[b],order[a]
        else: t=max(0,min(n-1,t+rng.choice([-1,1])*rng.randint(1,max(1,n//10))))
        return tuple(order),t
    for i,w in enumerate((0.1,0.3,0.5,0.7,0.9)):
        def objective(state):
            d,t=fitness(graph,state); return w*d/n+(1-w)*t/n
        initial=(initial_order,0)
        best,_=simulated_annealing(initial,neighbor,objective,steps,.02,.98,seed+i)
        candidates.extend([initial,best])
    # Include breakpoints of the greedy ordering, then retain nondominated points.
    ds=degrees(graph,initial_order)
    if ds is not None:
        best=n+1
        suffix=[0]*n; m=0
        for i in range(n-1,-1,-1): m=max(m,ds[i]); suffix[i]=m
        for t,d in enumerate(suffix):
            if d<best: candidates.append((initial_order,t)); best=d
    points={fitness(graph,s):s for s in candidates}
    front=[(p,s) for p,s in sorted(points.items()) if not any(q!=p and q[0]<=p[0] and q[1]<=p[1] for q in points)]
    if len(front)>20: front=[front[round(i*(len(front)-1)/19)] for i in range(20)]
    return front


def load_graph(path):
    edges=[]
    with open(path) as f:
        for line in f:
            if line.strip() and not line.lstrip().startswith('#'): edges.append(tuple(map(int,line.split())))
    if not edges or any(len(e)!=2 or min(e)<0 for e in edges): raise ValueError('Expected zero-based edge list')
    graph=[set() for _ in range(max(max(e) for e in edges)+1)]
    for a,b in edges:
        if a!=b: graph[a].add(b); graph[b].add(a)
    return graph

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(); p.add_argument('--graph'); p.add_argument('--steps',type=int,default=50); p.add_argument('--output',default='torso_results.json'); a=p.parse_args()
    graph=load_graph(a.graph) if a.graph else [{1,3},{0,2},{1,3},{0,2,4},{3}]
    front=optimize(graph,a.steps)
    result=[{'fitness':p,'decision_vector':list(s[0])+[s[1]]} for p,s in front]
    json.dump(result,open(a.output,'w'),indent=2)
    print('Nodes:',len(graph),'Pareto objectives:',[p for p,s in front])
