"""Pareto-driven hill climbing with uniform, adaptive and evolved policies."""
import argparse, json, random, math, time, heapq
from pathlib import Path
from local_search import load_graph

OPS = ('swap', 'insert', 'reverse', 'greedy_restart', 'bottleneck', 'perturb', 'rebuild')

def bits(graph):
    return [sum(1 << u for u in ns) for ns in graph]

def degrees_fast(base, order, prefix=None):
    adj, ds, offset = (base.copy(), [], 0) if prefix is None else (prefix[0].copy(), prefix[1][:], prefix[2])
    for v in order[offset:]:
        ns=adj[v]; d=ns.bit_count()
        if d>500: return None
        ds.append(d); remaining=ns; mask=~(1<<v)
        while remaining:
            b=remaining & -remaining; remaining ^= b
            u=b.bit_length()-1
            adj[u]=(adj[u] | (ns ^ b)) & mask
        adj[v]=0
    return ds

def greedy(base,rng,randomized=False,fill=False):
    adj=base.copy(); live=set(range(len(base))); order=[]
    heap=[(x.bit_count(),v) for v,x in enumerate(adj)]; heapq.heapify(heap)
    while live:
        choices=[]
        while heap and len(choices)<(8 if fill else 4 if randomized else 1):
            d,v=heapq.heappop(heap)
            if v in live and d==adj[v].bit_count() and v not in choices: choices.append(v)
        def cost(v):
            ns=adj[v]; x=ns; missing=0
            while x:
                b=x & -x; x^=b; missing+=(x & ~adj[b.bit_length()-1]).bit_count()
            return missing,ns.bit_count()
        v=min(choices,key=lambda v:(cost(v),rng.random())) if fill else rng.choice(choices) if randomized else choices[0]
        for u in choices:
            if u!=v: heapq.heappush(heap,(adj[u].bit_count(),u))
        ns=adj[v]; remaining=ns; mask=~(1<<v)
        while remaining:
            b=remaining & -remaining; remaining ^= b; u=b.bit_length()-1
            adj[u]=(adj[u] | (ns ^ b)) & mask
            heapq.heappush(heap,(adj[u].bit_count(),u))
        adj[v]=0; live.remove(v); order.append(v)
    return tuple(order)


def rebuild_segment(base, order, lo, hi, rng, weights):
    """Reorder a window using live adjacency, fill cost and evolved scoring."""
    adj=base.copy()
    def eliminate(v):
        ns=adj[v]; rem=ns
        while rem:
            b=rem & -rem; rem^=b; u=b.bit_length()-1
            adj[u]=(adj[u]|(ns^b)) & ~(1<<v)
        adj[v]=0
    for v in order[:lo]: eliminate(v)
    pending=list(order[lo:hi]); result=[]; scale=max(1,len(base))
    while pending:
        pool=heapq.nsmallest(6,pending,key=lambda v:adj[v].bit_count())
        def cost(v):
            ns=adj[v]; d=ns.bit_count(); rem=ns; fill=0; neighbor=0
            while rem:
                b=rem & -rem; rem^=b; a=adj[b.bit_length()-1]
                fill+=(rem & ~a).bit_count(); neighbor+=a.bit_count()
            x=[d/32,fill/max(1,d*d),neighbor/max(1,d*32),len(pending)/scale]
            neural=sum(weights[12+h]*math.tanh(sum(weights[4*h+j]*x[j] for j in range(4))) for h in range(3))
            return d+fill/max(1,d)+neural+rng.random()*.5
        v=min(pool,key=cost); pending.remove(v); result.append(v); eliminate(v)
    return tuple(order[:lo])+tuple(result)+tuple(order[hi:])


def hv(points,n):
    # Local reference point; not asserted to be ESA's official reference.
    area=0; last=n
    for w,t in sorted(points):
        if t<last: area+=(501-w)*(last-t); last=t
    return area

def search(graph,seconds=180,seed=42,mode='adaptive',max_steps=None,warm_start=None,workers=3):
    if not graph or seconds<=0 or workers<1: raise ValueError('Invalid graph or budget')
    rng=random.Random(seed); start=time.perf_counter(); n=len(graph); base=bits(graph)
    front={}; history=[]; counts=[0]*7; wins=[0]*7; rewards=[0.]*7; cache={}; profiles={}; node_genome=[rng.gauss(0,.5) for _ in range(15)]; node_parent=node_genome[:]; static=[x.bit_count() for x in base]; sd=max(1,max(static))
    snapshots={}; elite={}
    def evaluate(o):
        if o in cache: return cache[o]
        prefix=None
        if current_order[0] is not None:
            parent=current_order[0]; k=0
            while k<n and parent[k]==o[k]: k+=1
            k=(k//64)*64
            if k and parent in snapshots: prefix=snapshots[parent].get(k)
        ds=degrees_fast(base,o,prefix); pts=[]
        if ds is not None:
            profiles[o]=ds[:]
            for i in range(n-2,-1,-1): ds[i]=max(ds[i],ds[i+1])
            pts=[(w,t) for t,w in enumerate(ds) if t==0 or w<ds[t-1]]
        if len(cache)>=128: cache.clear(); profiles.clear()
        cache[o]=pts; return pts
    def archive(o,pts):
        old=hv(front,n)
        for p in pts:
            if any(a<=p[0] and b<=p[1] for a,b in front): continue
            for q in list(front):
                if p[0]<=q[0] and p[1]<=q[1]: del front[q]
            front[p]=o
        return hv(front,n)-old
    current_order=[None]
    current=greedy(base,rng); pts=evaluate(current); archive(current,pts)
    if time.perf_counter()-start<seconds:
        alt=greedy(base,rng,fill=True); q=evaluate(alt)
        if archive(alt,q): current,pts=alt,q
    if warm_start:
        for item in json.loads(Path(warm_start).read_text())['front']:
            v=item['decision_vector']; o=tuple(v[:-1])
            if len(o)!=n or set(o)!=set(range(n)) or not 0<=v[-1]<n: raise ValueError('Invalid warm start vector')
            q=evaluate(o)
            if archive(o,q): current,pts=o,q
    def prepare(o):
        if o in snapshots: return
        adj=base.copy(); ds=[]; snaps={}
        for k,v in enumerate(o):
            if k and k%64==0: snaps[k]=(adj.copy(),ds[:],k)
            ns=adj[v]; ds.append(ns.bit_count()); rem=ns
            while rem:
                b=rem & -rem; rem^=b; u=b.bit_length()-1
                adj[u]=(adj[u]|(ns^b)) & ~(1<<v)
            adj[v]=0
        snapshots.clear(); snapshots[o]=snaps
    genome=[rng.gauss(0,.5) for _ in range(21)]; parent=genome[:]; parent_reward=-1; epoch_reward=0
    steps=0; stagnant=0; target=rng.choice(list(front))[0] if front else 1
    # Cooperative trajectories share the archive, but retain their own policy.
    states=[]; worker_steps=[0]*workers; worker_gain=[0]*workers
    for k in range(workers if mode=='hybrid' else 1):
        o=current if k==0 or warm_start else greedy(base,rng,randomized=True,fill=(k%2==1))
        q=evaluate(o); archive(o,q)
        states.append([o,q,0,rng.choice(list(front))[0] if front else 1,
                       [rng.gauss(0,.5) for _ in range(15)],0.])
    active=0
    def score(ps):
        return min((t+max(0,w-target)*n for w,t in ps),default=1e12)
    while time.perf_counter()-start<seconds and (max_steps is None or steps<max_steps):
        if mode=='hybrid' and steps%64==0:
            if steps:
                states[active]=[current,pts,stagnant,target,node_genome[:],epoch_reward]
            active=min(range(len(states)),key=lambda k:worker_steps[k]) if steps<64*len(states) or rng.random()<.25 else max(range(len(states)),key=lambda k:math.log1p(worker_gain[k])/(1+worker_steps[k]/64)+math.sqrt(2*math.log(steps+2)/(1+worker_steps[k]/64)))
            current,pts,stagnant,target,node_genome,epoch_reward=states[active]
            node_parent=node_genome[:]; parent_reward=-1
            if steps and rng.random()<.35 and front:
                point=rng.choice(list(front)); current=front[point]; pts=evaluate(current); target=max(0,point[0]-(point[1]==0)); stagnant=0
        if mode=='uniform' or rng.random()<.25: op=rng.randrange(7 if mode=='hybrid' else 4)
        elif mode in ('adaptive','hybrid'): op=max(range(7 if mode=='hybrid' else 4),key=lambda i:(rewards[i]+1)/(counts[i]+1)+math.sqrt(2*math.log(steps+2)/(counts[i]+1)))
        else:
            x=[min(stagnant/100,1),target/ max(1,n),1]; h=[math.tanh(sum(genome[i*3+j]*x[j] for j in range(3))) for i in range(3)]
            op=max(range(4),key=lambda i:sum(genome[9+i*3+j]*h[j] for j in range(3)))
        iteration_start=time.perf_counter()
        counts[op]+=1; a=list(current)
        if op==3: # threshold is evaluated exhaustively; use a fresh greedy restart instead
            candidate=greedy(base,rng,True,fill=rng.random()<.5)
        elif n<2: candidate=current
        else:
            i=rng.randrange(n); j=rng.randrange(max(0,i-30),min(n,i+31)) if rng.random()<.8 else rng.randrange(n)
            if mode in ('neuro','hybrid') and rng.random()<.8:
                ds=profiles.get(current)
                if ds is None:
                    ds=degrees_fast(base,current)
                    if ds is not None: profiles[current]=ds
                if ds is not None:
                    pool=rng.sample(range(n),min(n,24))+heapq.nlargest(8,range(n),key=ds.__getitem__)
                    dd=max(1,max(ds))
                    def priority(k):
                        x=[static[a[k]]/sd,ds[k]/dd,k/max(1,n-1),float(ds[k]>=target)]
                        return sum(node_genome[12+h]*math.tanh(sum(node_genome[h*4+l]*x[l] for l in range(4))) for h in range(3))
                    i=max(pool,key=priority); j=max(0,min(n-1,i+rng.choice((-1,1))*rng.choice((1,3,10,30,100))))
            if op==4:
                ds=profiles.get(current) or degrees_fast(base,current)
                if ds:
                    # Move a suffix bottleneck into the eliminated prefix, or
                    # postpone an expensive elimination to reduce full width.
                    critical=[k for k,d in enumerate(ds) if d>target]
                    if critical:
                        i=rng.choice(critical[-min(12,len(critical)):])
                        j=max(0,i-rng.choice((1,4,16,64,256))) if rng.random()<.7 else min(n-1,i+rng.choice((1,4,16,64)))
                a.insert(j,a.pop(i))
            elif op==6:
                ds=profiles.get(current) or degrees_fast(base,current)
                critical=[k for k,d in enumerate(ds or []) if d>target]
                center=rng.choice(critical) if critical else i
                size=rng.choice((16,32,64,96)); lo=max(0,center-size//2); hi=min(n,lo+size)
                a=list(rebuild_segment(base,current,lo,hi,rng,node_genome))
            elif op==5:
                for _ in range(rng.choice((2,4,8))):
                    k=rng.randrange(n); l=max(0,min(n-1,k+rng.randint(-64,64))); a.insert(l,a.pop(k))
            elif op==0: a[i],a[j]=a[j],a[i]
            elif op==1: a.insert(j,a.pop(i))
            else: i,j=sorted((i,j)); a[i:j+1]=reversed(a[i:j+1])
            candidate=tuple(a)
        if mode=='hybrid':
            prepare(current); current_order[0]=current
        q=evaluate(candidate); gain=archive(candidate,q)
        if q and (gain or len(elite)<8):
            elite[candidate]=hv(q,n)
            if len(elite)>8: del elite[min(elite,key=elite.get)]
        rewards[op]+=math.log1p(gain)/max(1, (time.perf_counter()-iteration_start)*100); epoch_reward+=math.log1p(gain)
        if gain or score(q)<score(pts) or (mode=='hybrid' and q and op in (5,6) and stagnant>=25 and score(q)<=score(pts)+max(2,n*.01) and rng.random()<.15):
            current,pts=candidate,q; wins[op]+=1; stagnant=0
        else: stagnant+=1
        if gain: history.append({'seconds':time.perf_counter()-start,'hypervolume':hv(front,n)})
        worker_steps[active]+=1; worker_gain[active]+=gain
        steps+=1
        if mode in ('neuro','hybrid') and steps%100==0:
            if epoch_reward>parent_reward: parent,parent_reward=genome[:],epoch_reward; node_parent=node_genome[:]
            genome=[v+rng.gauss(0,.15) for v in parent]; node_genome=[v+rng.gauss(0,.15) for v in node_parent]; epoch_reward=0
        if stagnant>=100 and front:
            p=rng.choice(list(front)); current=rng.choice(list(elite)) if mode=='hybrid' and elite and rng.random()<.15 else front[p]; pts=evaluate(current); target=max(0,p[0]-(1 if p[1]==0 else 0)); stagnant=0
    full=sorted(front); selected=full[:]
    while len(selected)>20:
        i=min(range(len(selected)),key=lambda i: ((501 if i==len(selected)-1 else selected[i+1][0])-selected[i][0])*((n if i==0 else selected[i-1][1])-selected[i][1])); selected.pop(i)
    names=OPS
    return {'front':[{'fitness':p,'decision_vector':list(front[p])+[p[1]]} for p in selected], 'full_front':full,'hypervolume':hv(selected,n),'reference':[501,n],'history':history,'attempts':dict(zip(names,counts)),'accepted':dict(zip(names,wins)),'steps':steps,'seconds':time.perf_counter()-start,'mode':mode,'warm_start':bool(warm_start),'worker_steps':worker_steps,'worker_gain':worker_gain}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--graph',required=True); p.add_argument('--seconds',type=float,default=180); p.add_argument('--seed',type=int,default=42); p.add_argument('--mode',choices=['uniform','adaptive','neuro','hybrid'],default='adaptive'); p.add_argument('--output',default='hill_results.json'); p.add_argument('--problem',choices=['small-graph','medium-graph','large-graph'],default='small-graph'); p.add_argument('--warm-start'); p.add_argument('--workers',type=int,default=3); a=p.parse_args()
    r=search(load_graph(a.graph),a.seconds,a.seed,a.mode,warm_start=a.warm_start,workers=a.workers); out=Path(a.output); out.write_text(json.dumps(r,indent=2)); out.with_name(out.stem+'_submission.json').write_text(json.dumps([{'decisionVector':[x['decision_vector'] for x in r['front']],'problem':a.problem,'challenge':'spoc-3-torso-decompositions'}])); print({k:v for k,v in r.items() if k not in ('history','front','full_front')}); print('Pareto:',r['full_front'])
