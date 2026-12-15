"""Exact narrow-box and partition replay; only the Python standard library."""
import functools, hashlib, json, sys, itertools
from pathlib import Path
from fractions import Fraction as F
from concurrent.futures import ProcessPoolExecutor
import verify as v

def pin(path,digest):
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
pin('certificate.json','0cc231103e142224fcc872836416ac4785a7912ec5294ff41f91067dc210b8d4')
pin('verify.py','609dfb78b0ca62e2d1a8d498bc287f58d25101183ab8dff7df3569d609fd9e47')
v.trig=functools.lru_cache(maxsize=145)(v.trig)
C=F('.380685')
v.EPS=F(77,10**6)
d=json.loads(Path('certificate.json').read_text()); D=d['scale']; cases=d['cases']
T=[314*D//100,25*D,30*D,55*D//2,23*D,143*D//4]
zero=F(0);slack={k:tuple(map(F,x)) for k,x in json.loads(Path('slack.json').read_text()).items()}
extras={}
for f in ['merged_ck34_plus_my3.json','guard59_tiles_t3e.json','pocket_final_ref1.json']:
 extras.update(json.loads(Path(f).read_text()))
for f in sorted(Path('.').glob('next_exact_*.json')):
 extras.update(json.loads(f.read_text()))
src=Path('verify.py').read_text()
old='''    for i in range(n):
        require(div*sq[i]<=num*(g0[i]+e0)*(g[i]+e))
    return total'''
new='''    lift = [max(0, -(-(div*q)//(num*(gg+e0))) - h) for q,gg,h in zip(sq,g0,g)]
    assert all(div*q<=num*(gg+e0)*(h+r) for q,gg,h,r in zip(sq,g0,g,lift))
    return total,lift'''
assert src.count(old)==1
env={'__name__':'pinned_comparison_with_lift'}
exec(compile(src.replace(old,new),'pinned comparison with integer lift','exec'),env)
env['EPS']=v.EPS

@functools.cache
def prelim():
 p=v.evaluate(cases['pre'],D,zero,F('-.0045'),F('.0045'))
 assert C*(p[1]+v.ETA0/2)-p[0]<v.EPS
 return p
def verify_row(x):
 k,row=x
 assert row['n']==cases['pre']['n'] and row['abcd'][3]==0 and not row['goals']
 assert all(R==0 and p>=0 for _,_,_,R,p,_,_ in row['chords'])
 a,b,g,den,co=v.evaluate(row,D,zero,zero,zero)
 _,_,g0,den0,_=prelim();assert den==den0
 n=row['n']
 S,q=env['check_cauchy'](row,D,g,g0,den,co)
 M=F(sum(w*min((i+1)*C.denominator,n*C.numerator) for i,w in enumerate(q)),2*n*n*den*C.denominator)
 M=min(M,F(max(q),den)*(C-F(1,4)))
 if k in extras and k.startswith(('ck','my','t3e')):
  assert a==F(extras[k]['a']) and b+v.ETA/2==F(extras[k]['b']),k
  assert v.check_cauchy(row,D,g,g0,den,co)==S
  assert a-C*(b+v.ETA)+v.ETA/4>0
 if k in extras and k.startswith(('pocket_new','new_')):
  assert (a,b,M)==tuple(F(extras[k][u]) for u in ('a','b','cost')),k
  assert a-C*b-M>0,k
 print(k,'adaptive budget cost',float(M),'margin',float(a-C*b-M),flush=True)
 return k,dict(row=row,a=str(a),b=str(b),cost=str(M))
def packed(e,c):
 a,b,co=[F(e[k]) for k in ('a','b','cost')]
 th=(c*b+co-a)*D**3//1
 terms=[[] for _ in T]
 for f,l,h,R,p,q,r in e['row']['chords']:
  terms[T.index(f)].append((p,p*(l+h)+(q-r)*D,p*l*h+(q*l-r*h)*D))
 return th,terms
def gain(z,e):
 t,terms=e
 return sum(min((s-p*l)*l,(s-p*h)*h)-o for (l,h),cs in zip(z,terms) for p,s,o in cs)-t
def scan(path,parts,entries,c):
 assert c<=C
 P=[packed(e,c) for e in entries.values()]
 rem=[b for b in parts if all(gain(b,p)<=0 for p in P)]
 Path(path+'.json').write_text(json.dumps(rem,separators=(',',':')))
 print(c,'closed',len(parts)-len(rem),'of',len(parts),'remaining',len(rem),flush=True)
 return rem
if __name__=='__main__':
 entries={k:r for k,r in cases.items() if k.startswith('guard')}
 entries.update({k:e['row'] for k,e in extras.items()})
 touched=prelim()
 print('exact common budget slack',float(v.EPS-C*(touched[1]+v.ETA0/2)+touched[0]),flush=True)
 with ProcessPoolExecutor(max_workers=4) as p: E=dict(p.map(verify_row,entries.items()))
 for k in ['odd1','odd2','V3','low','high']:
  a,b=slack[k]
  assert a>C*b
  if k in ['low','high']: E[k]=dict(row=cases[k],a=str(a),b=str(b),cost='0')
 rem=scan('replayed_direct_open685',json.loads(Path('remaining685.json').read_text()),E,C)
 cuts=sorted({z for k,e in E.items() if not k.startswith(('pocket_new','new_')) for f,L,H,*_ in e['row']['chords'] if f==23*D for z in [L,H]})
 parts=[]
 for b in rem:
  lo,hi=b[4]; xs=[lo]+[y for y in cuts if lo<y<hi]+[hi]
  parts.extend(b[:4]+[[l,r]]+b[5:] for l,r in itertools.pairwise(xs))
 for c in [F('.380683'),F('.380684'),C]:
  scan('replayed_split_open'+f'{int(c*10**6):06d}',parts,E,c)
 Path('replayed_rows.json').write_text(json.dumps(E,separators=(',',':')))
