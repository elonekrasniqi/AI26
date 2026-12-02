"""Reproducible, standard-library-only comparison of torso metaheuristics."""
import argparse, json, random, time, math
from pathlib import Path
from hill_climbing import bits, greedy, degrees_fast, hv, search, rebuild_segment
from local_search import load_graph

MODES=('hill','restarts','vns','grasp','evolutionary','neuro','hybrid')

def points(base, order):
    ds=degrees_fast(base,order)
    if ds is None: return []
    for i in range(len(ds)-2,-1,-1): ds[i]=max(ds[i],ds[i+1])
    return [(w,t) for t,w in enumerate(ds) if t==0 or w<ds[t-1]]

def merge(archive, order, ps):
    for p in ps:
        if any(w<=p[0] and t<=p[1] for w,t in archive): continue
        for q in list(archive):
            if p[0]<=q[0] and p[1]<=q[1]: del archive[q]
        archive[p]=order

def select20(archive,n):
    ps=sorted(archive)
    # For a sorted nondominated front, exclusive area is a local rectangle.
    while len(ps)>20:
        def loss(i):
            w,t=ps[i]; prev= n if i==0 else ps[i-1][1]
            nxt=501 if i==len(ps)-1 else ps[i+1][0]
            return (nxt-w)*(prev-t)
        ps.pop(min(range(len(ps)),key=loss))
    return ps

def report(archive,n):
    ps=select20(archive,n); raw=hv(ps,n); ideal=501*n
    return dict(hypervolume=raw,normalized_hypervolume=raw/ideal,
                upper_bound=1.0,gap_to_upper_bound=1-raw/ideal,
                reference=[501,n],archive_size=len(archive),selected_size=len(ps),
                front=[dict(fitness=p,decision_vector=list(archive[p])+[p[1]]) for p in ps])

def mutate(order,rng,k):
    a=list(order); n=len(a)
    if n<2:return order
    i=rng.randrange(n); j=rng.randrange(max(0,i-40),min(n,i+41)) if rng.random()<.8 else rng.randrange(n)
    if k==0:a[i],a[j]=a[j],a[i]
    elif k==1:a.insert(j,a.pop(i))
    else:
        i,j=sorted((i,j)); a[i:j+1]=reversed(a[i:j+1])
    return tuple(a)

def crossover(a,b,rng):
    i,j=sorted(rng.sample(range(len(a)+1),2)); segment=a[i:j]; used=set(segment)
    rest=[v for v in b if v not in used]; return tuple(rest[:i])+segment+tuple(rest[i:])

def run(graph,mode,seconds,seed):
    start=time.perf_counter(); deadline=start+seconds; rng=random.Random(seed); base=bits(graph); n=len(base)
    initial=greedy(base,rng); ps=points(base,initial); archive={}; merge(archive,initial,ps)
    baseline=report(archive,n)['normalized_hypervolume']; current=initial; value=hv(ps,n); steps=accepted=stale=k=0
    population=[(value,current)]; history=[]
    if mode in ('neuro','hybrid') and time.perf_counter()<deadline:
        result=search(graph,max(.001,deadline-time.perf_counter()),seed,mode)
        for item in result['front']:
            o=tuple(item['decision_vector'][:-1]); merge(archive,o,points(base,o))
        steps=result['steps']; accepted=sum(result['accepted'].values())
    else:
        while time.perf_counter()<deadline:
            restart=(mode=='restarts' and stale>=80) or (mode=='grasp' and stale>=40)
            if restart:
                candidate=greedy(base,rng,randomized=True); stale=0
            elif mode=='evolutionary':
                a=max(rng.choices(population,k=3))[1]; b=rng.choice(population)[1]
                candidate=mutate(crossover(a,b,rng),rng,rng.randrange(3))
                if steps%20==0:candidate=greedy(base,rng,randomized=True)
            else:
                candidate=mutate(current,rng,k if mode=='vns' else rng.randrange(3))
                if mode=='vns' and stale>=30:
                    for _ in range(k+1):candidate=mutate(candidate,rng,k)
            q=points(base,candidate); score=hv(q,n); merge(archive,candidate,q); steps+=1
            if mode=='evolutionary':
                if q and candidate not in [o for _,o in population]:
                    population=sorted(population+[(score,candidate)],reverse=True)[:12]; accepted+=int(any(o==candidate for _,o in population))
            elif q and (restart or score>value):
                current,value=candidate,score; accepted+=1; stale=0; k=0
            else:
                stale+=1
                if mode=='vns':k=(k+1)%3
            if steps%100==0:history.append([steps,hv(archive,n)])
    result=report(archive,n); result.update(mode=mode,seed=seed,seconds=time.perf_counter()-start,steps=steps,accepted=accepted,baseline_normalized=baseline,improvement=result['normalized_hypervolume']-baseline,history=history)
    return result

def main():
    p=argparse.ArgumentParser(); p.add_argument('--graph',required=True); p.add_argument('--seconds',type=float,default=180); p.add_argument('--seed',type=int,default=123); p.add_argument('--mode',choices=(*MODES,'all'),default='all'); p.add_argument('--problem',choices=['small-graph','medium-graph','large-graph'],required=True); p.add_argument('--output',default='results/comparison'); a=p.parse_args()
    if a.seconds<=0:p.error('seconds must be positive')
    graph=load_graph(a.graph); out=Path(a.output); out.mkdir(parents=True,exist_ok=True); combined={}; summary=[]
    for mode in MODES if a.mode=='all' else (a.mode,):
        r=run(graph,mode,a.seconds,a.seed); (out/f'{mode}.json').write_text(json.dumps(r,indent=2)); summary.append({k:v for k,v in r.items() if k not in ('front','history')}); print(mode,summary[-1],flush=True)
        for item in r['front']:merge(combined,tuple(item['decision_vector'][:-1]),[tuple(item['fitness'])])
    final=report(combined,len(graph)); (out/'combined.json').write_text(json.dumps(final,indent=2)); (out/'summary.json').write_text(json.dumps(summary,indent=2)); (out/'submission.json').write_text(json.dumps([dict(decisionVector=[x['decision_vector'] for x in final['front']],problem=a.problem,challenge='spoc-3-torso-decompositions')]))
    print('Combined:',{k:v for k,v in final.items() if k!='front'})
if __name__=='__main__':main()
