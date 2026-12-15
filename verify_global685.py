"""Complete exact grid and receipt check (no floating arithmetic)."""
import argparse,hashlib,json
from fractions import Fraction as F
from itertools import product,pairwise
from pathlib import Path
from math import prod
from subprocess import run
import sys
p=argparse.ArgumentParser()
p.add_argument('target')
p.add_argument('grid')
p.add_argument('grid_remaining')
p.add_argument('proof')
p.add_argument('outstanding')
p.add_argument('sources',nargs='+')
args=p.parse_args();C=F(args.target);assert C<=F('.380685')
def read(f):return json.loads(Path(f).read_text())
def canon(b):return tuple(tuple(v) for v in b)
data=read('certificate.json');D=data['scale'];original=data['cases']
assert hashlib.sha256(Path('certificate.json').read_bytes()).hexdigest()=='0cc231103e142224fcc872836416ac4785a7912ec5294ff41f91067dc210b8d4'
T=[int(F(t)*D) for t in ('3.14','25','30','27.5','23','35.75')]
bounds={t:(-3*D//4,3*D//4) for t in T};bounds[T[0]]=(384*D//1000,395*D//1000)
pts={t:set(bounds[t]) for t in T}
for k,r in original.items():
 if k not in ('low','high') and not k.startswith('guard'):continue
 for t,l,h,*_ in r['chords']:
  a,b=bounds[t]
  pts[t].update((max(a,min(b,l)),max(a,min(b,h))))
axes=[list(pairwise(sorted(pts[t]))) for t in T]
G=read(args.grid); assert [list(map(tuple,a)) for a in G['axes']]==axes
rows={}
for f in args.sources:rows.update(read(f))
S=read('slack.json')
for k in ('low','high'):
 a,b=S[k];rows[k]=dict(row=original[k],a=a,b=b,cost='0')
used=set()
seen=set()
for k,ids in G['certificates'].items():
 e=rows[k];a,b,c=map(F,(e['a'],e['b'],e['cost']))
 used.add(k)
 z={t:[0,0,0] for t in T}
 for t,l,h,R,p,q,r in e['row']['chords']:
  assert p>=0
  x=z[t];x[0]-=p;x[1]+=p*(l+h)+(q-r)*D;x[2]-=p*l*h+(q*l-r*h)*D
 mins=[[min(q*l*l+s*l,q*h*h+s*h)+b for l,h in ax] for (q,s,b),ax in zip((z[t] for t in T),axes)]
 threshold=(C*b+c-a)*D**3
 for I in ids:
  I=tuple(I);assert len(I)==6 and I not in seen and all(0<=j<len(ax) for j,ax in zip(I,axes)),I
  assert sum(p[j] for p,j in zip(mins,I))>threshold,(k,I)
  seen.add(I)
out={canon(b) for b in read(args.grid_remaining)}
want={tuple(a[j] for a,j in zip(axes,I)) for I in product(*(range(len(x)) for x in axes)) if I not in seen}
assert out==want
print('Grid partition exact:',len(seen),'covered and',len(out),'passed to refinement.',flush=True)
for box,rec in read(args.proof):
 if isinstance(rec[0],str):used.add(rec[0])
 else:used.update(k for l,h,k in rec[1])
Path('required_rows685.json').write_text(json.dumps(sorted(used)))
run([sys.executable,'verify_sweep_receipt685.py',args.target,args.grid_remaining,args.proof,args.outstanding,*args.sources],check=True)
if not read(args.outstanding):
 print('Every original clipped Fourier box is covered at',args.target,flush=True)
else:
 print('Remaining coverage obligations:',len(read(args.outstanding)),flush=True)
