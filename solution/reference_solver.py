#!/usr/bin/env python3
from fractions import Fraction as F
from pathlib import Path
import hashlib, json, sys

def q(x): return F(str(x))
def outq(x):
    x=F(x); return str(x.numerator) if x.denominator==1 else f'{x.numerator}/{x.denominator}'

def merge(parts):
    ans=[]
    for a,b,m,c in parts:
        if a==b: continue
        if ans and ans[-1][1]==a and ans[-1][2]==m and ans[-1][3]==c:
            ans[-1]=(ans[-1][0],b,m,c)
        else: ans.append((a,b,m,c))
    return ans

def base_segments(b, horizon):
    grouped={}
    for e in b['events']:
        grouped.setdefault(q(e['time']),[]).append(e)
    v=q(b['initial']['value']); s=q(b['initial']['slope']); last=F(0); parts=[]
    for t in sorted(grouped):
        if t>horizon: break
        if t>last: parts.append((last,t,s,v-s*last))
        v=v+s*(t-last)
        es=grouped[t]
        sets=[q(e['set']) for e in es if 'set' in e]
        slopes=[q(e['slope']) for e in es if 'slope' in e]
        if sets: v=sets[0]
        v += sum((q(e['add']) for e in es if 'add' in e), F(0))
        if slopes: s=slopes[0]
        last=t
    if last<horizon: parts.append((last,horizon,s,v-s*last))
    return merge(parts)

def at(seg,t):
    for a,b,m,c in seg:
        if a<=t<b or (t==b and b==seg[-1][1]): return m*t+c
    raise ValueError(t)
def piece(seg,a,b):
    for x,y,m,c in seg:
        if x<=a and b<=y: return m,c
    raise ValueError((a,b))

def cfg_at(n,t):
    bias=q(n['bias']); coeff={k:q(v) for k,v in n['coeffs'].items()}; lo=q(n['low']); hi=q(n['high'])
    for e in sorted(n.get('epochs',[]), key=lambda z:q(z['time'])):
        if q(e['time'])>t: break
        if 'bias' in e: bias=q(e['bias'])
        if 'low' in e: lo=q(e['low'])
        if 'high' in e: hi=q(e['high'])
        for k,v in e.get('coeffs',{}).items(): coeff[k]=q(v)
    return bias,coeff,lo,hi

def derive(n, signals, horizon):
    cuts={F(0),horizon}
    for p in n['parents']:
        for a,b,_,__ in signals[p]: cuts.add(a); cuts.add(b)
    for e in n.get('epochs',[]):
        t=q(e['time'])
        if F(0)<=t<=horizon: cuts.add(t)
    cuts=sorted(cuts); ans=[]
    for a,b in zip(cuts,cuts[1:]):
        if a==b: continue
        bias,coef,lo,hi=cfg_at(n,a)
        m=F(0); c=bias
        for p in n['parents']:
            pm,pc=piece(signals[p],a,b); k=coef.get(p,F(0)); m+=k*pm; c+=k*pc
        xs=[a,b]
        if m:
            for bound in (lo,hi):
                t=(bound-c)/m
                if a<t<b: xs.append(t)
        xs=sorted(set(xs))
        for x,y in zip(xs,xs[1:]):
            mid=(x+y)/2; z=m*mid+c
            if z<lo: ans.append((x,y,F(0),lo))
            elif z>hi: ans.append((x,y,F(0),hi))
            else: ans.append((x,y,m,c))
    return merge(ans)
def integrate(seg,a,b):
    s=F(0)
    for x,y,m,c in seg:
        l=max(a,x); r=min(b,y)
        if l<r: s += m*(r*r-l*l)/2 + c*(r-l)
    return s
def dwell(seg,a,b,th):
    tot=F(0)
    for x,y,m,c in seg:
        l=max(a,x); r=min(b,y)
        if l>=r: continue
        vl=m*l+c; vr=m*r+c
        if m==0:
            if vl>=th: tot+=r-l
        else:
            t=(th-c)/m
            if m>0:
                L=max(l,t)
                if L<r: tot+=r-L
            else:
                R=min(r,t)
                if l<R: tot+=R-l
    return tot

def solve(model):
    horizon=max(q(x['end']) for x in model['queries']) + F(1)
    sig={name:base_segments(b,horizon) for name,b in model['bases'].items()}
    for name in model['derived_order']: sig[name]=derive(model['derived'][name],sig,horizon)
    rows=[]
    for z in model['queries']:
        a,b=q(z['start']),q(z['end']); s=sig[z['node']]
        rows.append({'id':z['id'],'value_start':outq(at(s,a)),'value_end':outq(at(s,b)),'integral':outq(integrate(s,a,b)),'dwell_ge':outq(dwell(s,a,b,q(z['threshold'])))})
    payload={'schema':'reconciliation-v1','queries':rows}
    payload['digest']=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return payload

if __name__=='__main__':
    model=json.loads(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(solve(model),indent=2,sort_keys=True)+'\n')
