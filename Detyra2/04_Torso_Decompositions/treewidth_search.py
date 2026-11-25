import argparse,json,time,random
from pathlib import Path

def elim(a,v):
 s=a[v]; r=s
 while r:
  b=r&-r;r^=b;u=b.bit_length()-1;a[u]=(a[u]|(s^b))&~(1<<v)
 a[v]=0
 return s.bit_count()
def fill(a,v):
 r=a[v];f=0
 while r:
  b=r&-r;r^=b;f+=(r&~a[b.bit_length()-1]).bit_count()
 return f
def run(args):
 start=time.perf_counter();end=start+args.seconds;rng=random.Random(args.seed)
 edges=[tuple(map(int,l.split())) for l in Path(args.graph).read_text().splitlines() if l.strip()];n=max(max(e) for e in edges)+1;a=[0]*n
 for u,v in edges:a[u]|=1<<v;a[v]|=1<<u
 best=json.loads(Path(args.warm_start).read_text())['front'][0]['decision_vector'][:-1];assert sorted(best)==list(range(n))
 def profile(p):
  b=a.copy();return [elim(b,v) for v in p]
 ds=profile(best);width=max(ds);steps=0;cache={}
 # Keep a valid prefix and reconstruct the entire suffix under a hard degree bound.
 while time.perf_counter()<end and width>args.target:
  steps+=1;bad=next(i for i,d in enumerate(ds) if d>args.target)
  span=rng.choice([25,40,60,80,120,180,250,400,650,1357]);cut=max(0,bad-span)
  if cut not in cache:
   b=a.copy()
   for v in best[:cut]:elim(b,v)
   cache[cut]=b
  b=cache[cut].copy();left=set(best[cut:]);out=best[:cut];style=rng.randrange(4)
  while left and time.perf_counter()<end:
   pool=[v for v in left if b[v].bit_count()<=args.target]
   if not pool:break
   md=min(b[v].bit_count() for v in pool)
   pool=[v for v in pool if b[v].bit_count()<=md+2]
   if len(pool)>40:pool=rng.sample(pool,40)
   def key(v):
    d=b[v].bit_count();f=fill(b,v)
    return (f!=0, [f,d+f/max(1,d),d,f+2*d][style]+rng.random()*3)
   v=min(pool,key=key);elim(b,v);left.remove(v);out.append(v)
  if not left:
   ds=profile(out);assert max(ds)<=args.target;best=out;width=max(ds);print('TARGET REACHED',width,flush=True)
  if steps%100==0:print('Attempts:',steps,'seconds:',round(time.perf_counter()-start,2),flush=True)
 result=dict(width=width,threshold=0,target_reached=width<=args.target,steps=steps,seconds=time.perf_counter()-start,front=[dict(fitness=[width,0],decision_vector=best+[0])]);Path(args.output).write_text(json.dumps(result));print({k:v for k,v in result.items() if k!='front'})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--graph',required=True);p.add_argument('--warm-start',required=True);p.add_argument('--seconds',type=float,default=180);p.add_argument('--seed',type=int,default=42);p.add_argument('--target',type=int,default=18);p.add_argument('--output',default='easy_width18_v3.json');run(p.parse_args())
