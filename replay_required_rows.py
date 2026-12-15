"""Recompute all coefficients used by the full-domain coverage proof."""
from replay_update import *
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
COVER=F(sys.argv[1]) if len(sys.argv)>1 else F('.38068235'); assert COVER<=C
entries=json.loads(Path('guard_rows.json').read_text())
keys=json.loads(Path('required_rows685.json').read_text())
assert set(keys)<=set(entries)|{'low','high'}
def check(k):
 e=entries[k];row=e['row']
 if k in d['cases']: assert row==cases[k]
 assert not any(row.get(q) for q in ('hyper','pair_sub','quart')) and not e.get('op_norm') and not e.get('cap_mode')
 assert row['n']==cases['pre']['n'] and row['abcd'][3]==0 and not row['goals']
 assert all(R==0 and p>=0 and f in T for f,_,_,R,p,_,_ in row['chords'])
 a,b,g,den,co=v.evaluate(row,D,zero,zero,zero)
 _,_,g0,den0,_=prelim();assert den==den0
 S,q=env['check_cauchy'](row,D,g,g0,den,co)
 n=row['n']
 M=F(sum(w*min((i+1)*C.denominator,n*C.numerator) for i,w in enumerate(q)),
       2*n*n*den*C.denominator)
 M=min(M,F(max(q),den)*(C-F(1,4)))
 if 'refined_n' in e:
  assert (a,b)==tuple(F(e[k]) for k in ('scalar_parent_a','scalar_parent_b'))
  row2=dict(row,n=e['refined_n']);row2.pop('B')
  aa,bb,*_=v.evaluate(row2,D,zero,zero,zero)
  a,b=max(a,aa),min(b,bb)
 assert (a,b,M)==tuple(F(e[k0]) for k0 in ('a','b','cost')),k
 print('exact scalar and residual replay:',k,flush=True)
 return k
if __name__=='__main__':
 specs=v.fixed_conditions(d)
 for k in ('odd1','odd2','V3','low','high'):
  a,b,*_=v.evaluate(cases[k],D,zero,*specs[k])
  assert a>C*b
  assert (a,b)==slack[k]
  print('exact preliminary branch',k,', margin at 0.380685:',float(a-C*b),flush=True)
 a,b,*_=prelim()
 print('exact common budget margin at 0.380685:',float(v.EPS-C*(b+v.ETA0/2)+a),flush=True)
 with ProcessPoolExecutor(max_workers=5) as pool:
  seen=list(pool.map(check,sorted(entries)))
 assert set(seen)==set(entries)
 if json.loads(Path('uncovered.json').read_text()):raise ArithmeticError('open coverage obligations')
 print('FULL REPLAY PASSED: strict lower bound >',float(COVER),flush=True)
