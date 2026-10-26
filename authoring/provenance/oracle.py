from fractions import Fraction as R
import hashlib, json

def q(x): return R(str(x))
def fs(x):
    x=R(x); return str(x.numerator) if x.denominator==1 else f'{x.numerator}/{x.denominator}'

def lerp(seg,t):
    a,b,va,vb=seg
    if b==a: return va
    return va+(vb-va)*(t-a)/(b-a)
def locate(parts,t):
    for i,s in enumerate(parts):
        a,b,_,__=s
        if a<=t<b or (i==len(parts)-1 and t==b): return s
    raise AssertionError((t,parts[-1]))
def compact(parts):
    z=[]
    for s in parts:
        if s[0]==s[1]: continue
        if z:
            a,b,va,vb=z[-1]; c,d,vc,vd=s
            if b==c and vb==vc and (vb-va)*(d-c)==(vd-vc)*(b-a):
                z[-1]=(a,d,va,vd); continue
        z.append(s)
    return z

def make_base(spec,H):
    by={}
    for e in spec['events']: by.setdefault(q(e['time']),[]).append(e)
    t=R(0); v=q(spec['initial']['value']); slope=q(spec['initial']['slope']); out=[]
    for u in sorted(by):
        if u>H: break
        pre=v+slope*(u-t)
        if u>t: out.append((t,u,v,pre))
        rows=by[u]
        sets=[q(r['set']) for r in rows if 'set' in r]
        slopes=[q(r['slope']) for r in rows if 'slope' in r]
        v=sets[0] if sets else pre
        v+=sum((q(r['add']) for r in rows if 'add' in r),R(0))
        if slopes: slope=slopes[0]
        t=u
    if t<H: out.append((t,H,v,v+slope*(H-t)))
    return compact(out)
def params(node,t):
    bias=q(node['bias']); co={k:q(v) for k,v in node['coeffs'].items()}; lo=q(node['low']); hi=q(node['high'])
    for e in sorted(node.get('epochs',[]),key=lambda x:q(x['time'])):
        if q(e['time'])>t: break
        if 'bias' in e: bias=q(e['bias'])
        if 'low' in e: lo=q(e['low'])
        if 'high' in e: hi=q(e['high'])
        co.update({k:q(v) for k,v in e.get('coeffs',{}).items()})
    return bias,co,lo,hi
def derived(node, sig, H):
    cuts={R(0),H}
    for p in node['parents']:
        for a,b,_,__ in sig[p]: cuts|={a,b}
    for e in node.get('epochs',[]):
        t=q(e['time'])
        if 0<=t<=H: cuts.add(t)
    cuts=sorted(cuts); out=[]
    for a,b in zip(cuts,cuts[1:]):
        bias,co,lo,hi=params(node,a)
        pseg={}
        for p in node['parents']:
            for ss in sig[p]:
                if ss[0] <= a and b <= ss[1]:
                    pseg[p]=ss; break
            else: raise AssertionError((p,a,b))
        def raw(t):
            return bias+sum(co.get(p,R(0))*lerp(pseg[p],t) for p in node['parents'])
        ra,rb=raw(a),raw(b)
        inner=[]
        if rb!=ra:
            for bound in (lo,hi):
                x=a+(bound-ra)*(b-a)/(rb-ra)
                if a<x<b: inner.append(x)
        xx=[a]+sorted(set(inner))+[b]
        for l,r in zip(xx,xx[1:]):
            vl,vr=raw(l),raw(r)
            mid=raw((l+r)/2)
            if mid<lo: out.append((l,r,lo,lo))
            elif mid>hi: out.append((l,r,hi,hi))
            else: out.append((l,r,max(lo,min(hi,vl)),max(lo,min(hi,vr))))
    return compact(out)
def integ(parts,a,b):
    z=R(0)
    for s in parts:
        l=max(a,s[0]); r=min(b,s[1])
        if l<r: z+=(lerp(s,l)+lerp(s,r))*(r-l)/2
    return z
def dwell(parts,a,b,h):
    z=R(0)
    for s in parts:
        l=max(a,s[0]); r=min(b,s[1])
        if l>=r: continue
        vl,vr=lerp(s,l),lerp(s,r)
        if vl>=h and vr>=h: z+=r-l
        elif vl<h and vr<h: continue
        elif vr!=vl:
            c=l+(h-vl)*(r-l)/(vr-vl)
            z += (r-c) if vr>=h else (c-l)
    return z
def solve(m):
    H=max(q(x['end']) for x in m['queries']) + R(1)
    sig={k:make_base(v,H) for k,v in m['bases'].items()}
    for name in m['derived_order']: sig[name]=derived(m['derived'][name],sig,H)
    rows=[]
    for x in m['queries']:
        a,b=q(x['start']),q(x['end']); p=sig[x['node']]
        rows.append({'id':x['id'],'value_start':fs(lerp(locate(p,a),a)),'value_end':fs(lerp(locate(p,b),b)),'integral':fs(integ(p,a,b)),'dwell_ge':fs(dwell(p,a,b,q(x['threshold'])))})
    ans={'schema':'reconciliation-v1','queries':rows}
    ans['digest']=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return ans
