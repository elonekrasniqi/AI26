"""Validate saved submissions and report local scores without rerunning search."""
import argparse, json, heapq
from pathlib import Path
from hill_climbing import bits, degrees_fast, hv
from local_search import load_graph

MODES = ('hill','restarts','vns','grasp','evolutionary','neuro','hybrid','combined')

def degeneracy(graph):
    adj = [set(s) for s in graph]
    heap = [(len(s), v) for v,s in enumerate(adj)]
    heapq.heapify(heap)
    live = set(range(len(adj))); bound = 0
    while live:
        d,v = heapq.heappop(heap)
        if v not in live or d != len(adj[v]): continue
        bound = max(bound,d); live.remove(v)
        for u in adj[v]:
            adj[u].remove(v); heapq.heappush(heap,(len(adj[u]),u))
    return bound

def check(graph, folder):
    n=len(graph); base=bits(graph); lower=degeneracy(graph)
    # tw(G) <= t + tw(G minus prefix) <= t + torso width.
    # Width zero is possible only for a singleton torso in a connected graph.
    seen={0}; stack=[0]
    while stack:
        for u in graph[stack.pop()]:
            if u not in seen: seen.add(u); stack.append(u)
    connected=len(seen)==n
    optimistic=[(max(0,lower-t,int(connected and t<n-1)),t) for t in range(n)]
    upper=hv(optimistic,n); ideal=501*n; cache={}; rows=[]
    for mode in MODES:
        r=json.loads((folder/f'{mode}.json').read_text()); front=r['front']
        if not 1<=len(front)<=20: raise ValueError(f'{mode}: invalid selected size')
        points=[]
        for item in front:
            vec=item['decision_vector']; order=tuple(vec[:-1]); t=vec[-1]
            if len(order)!=n or set(order)!=set(range(n)) or not 0<=t<n: raise ValueError(f'{mode}: invalid vector')
            if order not in cache: cache[order]=degrees_fast(base,order)
            ds=cache[order]; p=(501 if ds is None else max(ds[t:]),t)
            if tuple(item['fitness'])!=p: raise ValueError(f'{mode}: fitness mismatch')
            points.append(p)
        raw=hv(points,n)
        if raw!=r['hypervolume']: raise ValueError(f'{mode}: hypervolume mismatch')
        rows.append(dict(mode=mode,archive_size=r['archive_size'],selected_size=len(front),hypervolume=raw,normalized_hypervolume=raw/ideal,graph_upper_bound=upper/ideal,gap_to_graph_upper_bound=(upper-raw)/ideal))
    submission=json.loads((folder/'submission.json').read_text())
    combined=json.loads((folder/'combined.json').read_text())
    if len(submission)!=1 or submission[0]['decisionVector']!=[x['decision_vector'] for x in combined['front']]: raise ValueError('Submission mismatch')
    result=dict(reference=[501,n],treewidth_lower_bound=lower,upper_bound_raw=upper,rows=rows)
    (folder/'verified_summary.json').write_text(json.dumps(result,indent=2))
    for r in rows: print(r)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--graph',required=True); p.add_argument('--results',required=True,type=Path); a=p.parse_args(); check(load_graph(a.graph),a.results)
