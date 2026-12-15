"""Independent receipt checker: exact inequalities, containment and volume."""
from fractions import Fraction as F
from math import prod
import argparse,json,heapq
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('target')
p.add_argument('input')
p.add_argument('proof')
p.add_argument('remaining')
p.add_argument('sources',nargs='+')
q=p.parse_args();C=F(q.target);assert C<=F('.380685')
def read(x):return json.loads(Path(x).read_text())
d=read('certificate.json');D=d['scale']
freqs=[int(F(x)*D) for x in ('3.14','25','30','27.5','23','35.75')]
E={}
for f in q.sources:E.update(read(f))
S=read('slack.json')
for k in ('low','high'):
 a,b=S[k];E[k]=dict(row=d['cases'][k],a=a,b=b,cost='0')
def pass_box(box,key):
 e=E[key];a,b,c=map(F,(e['a'],e['b'],e['cost']))
 terms={t:[0,0,0] for t in freqs}
 for t,L,H,R,p,q,r in e['row']['chords']:
  assert p>=0
  x=terms[t]
  x[0]-=p;x[1]+=p*(L+H)+(q-r)*D;x[2]-=p*L*H+(q*L-r*H)*D
 gain=0
 for t,(l,h) in zip(freqs,box):
  p,s,o=terms[t]
  gain+=min(p*l*l+s*l,p*h*h+s*h)+o
 assert a-C*b-c+F(gain,D**3)>0,key
def rect(b):return tuple(tuple(z) for z in b)
proof=read(q.proof); covered=[]
for b,rec in proof:
 if isinstance(rec[0],str):
  k,box=rec
  assert box==b
  pass_box(box,k);covered.append(rect(box))
 else:
  j,ints=rec
  for l,h,k in ints:
   assert b[j][0]<=l<h<=b[j][1]
   box=b[:j]+[[l,h]]+b[j+1:]
   pass_box(box,k);covered.append(rect(box))
left=list(map(rect,read(q.remaining)))
orig=list(map(rect,read(q.input)))
children=covered+left
def vol(b):
 assert len(b)==6 and all(l<h for l,h in b)
 return prod(h-l for l,h in b)
def subset(a,b):
 return all(l<=x<y<=h for (x,y),(l,h) in zip(a,b))
def interior_overlap(a,b):
 return all(max(l,x)<min(h,y) for (l,h),(x,y) in zip(a,b))
for i,b in enumerate(orig):
 assert not any(interior_overlap(b,a) for a in orig[:i]),i
g={}
for ix,b in enumerate(children):
 idx=next((j for j,a in enumerate(orig) if subset(b,a)),None)
 assert idx is not None,ix
 g.setdefault(idx,[]).append(b)
for i,a in enumerate(orig):
 # Sweep on the direction with fewest overlapping projections.
 def events(axis):
  h=[];out=0
  for l,r in sorted(b[axis] for b in g[i]):
   while h and h[0]<=l:heapq.heappop(h)
   out+=len(h);heapq.heappush(h,r)
  return out
 j=min(range(6),key=events)
 group=sorted(g[i],key=lambda b:b[j][0])
 assert sum(map(vol,group))==vol(a),i
 active=[]
 for b in group:
  active=[r for r in active if r[j][1]>b[j][0]]
  assert not any(interior_overlap(b,r) for r in active),i
  active.append(b)
v=sum(map(vol,orig));o=sum(map(vol,left))
r=F(v-o,v); print('validated exact scalar inequalities for',len(covered),'leaf boxes')
print('validated closed partition of',len(orig),'input boxes;',len(left),'open pieces')
print('fraction of input rectangular volume closed:',r,float(r))
