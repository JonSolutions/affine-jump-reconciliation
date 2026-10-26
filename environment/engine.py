from fractions import Fraction
import hashlib, json


def Q(x):
    return Fraction(str(x))


def fmt(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def base_value(base, t):
    v = Q(base['initial']['value'])
    slope = Q(base['initial']['slope'])
    last = Q(0)
    for e in sorted(base['events'], key=lambda z: Q(z['time'])):
        et = Q(e['time'])
        if et > t:
            break
        v += slope * (et - last)
        last = et
        for k, val in e.items():
            if k == 'set': v = Q(val)
            elif k == 'add': v += Q(val)
            elif k == 'slope': slope = Q(val)
    return v + slope * (t - last)


def active_cfg(node, t):
    cfg = {
        'bias': Q(node['bias']),
        'coeffs': {k: Q(v) for k,v in node['coeffs'].items()},
        'low': Q(node['low']),
        'high': Q(node['high']),
    }
    for e in node.get('epochs', []):
        if Q(e['time']) >= t:
            break
        if 'bias' in e: cfg['bias'] = Q(e['bias'])
        if 'low' in e: cfg['low'] = Q(e['low'])
        if 'high' in e: cfg['high'] = Q(e['high'])
        for k,v in e.get('coeffs', {}).items(): cfg['coeffs'][k] = Q(v)
    return cfg


def eval_node(name, t, model, memo):
    key=(name,t)
    if key in memo: return memo[key]
    if name in model['bases']:
        ans=base_value(model['bases'][name], t)
    else:
        n=model['derived'][name]
        c=active_cfg(n,t)
        z=c['bias'] + sum(c['coeffs'].get(p,Q(0))*eval_node(p,t,model,memo) for p in n['parents'])
        ans=min(c['high'], max(c['low'], z))
    memo[key]=ans
    return ans


def solve(model):
    times={Q(0)}
    for b in model['bases'].values():
        times.update(Q(e['time']) for e in b['events'])
    for d in model['derived'].values():
        times.update(Q(e['time']) for e in d.get('epochs',[]))
    for q in model['queries']:
        times.update([Q(q['start']),Q(q['end'])])
    times=sorted(times)
    rows=[]
    for q in model['queries']:
        a,b=Q(q['start']),Q(q['end']); th=Q(q['threshold']); name=q['node']
        local=[x for x in times if a <= x <= b]
        if local[0]!=a: local=[a]+local
        if local[-1]!=b: local=local+[b]
        integ=Fraction(0); dwell=Fraction(0)
        for x,y in zip(local,local[1:]):
            vx=eval_node(name,x,model,{})
            vy=eval_node(name,y,model,{})
            integ += (vx+vy)*(y-x)/2
            if vx >= th and vy >= th: dwell += y-x
            elif vx < th and vy < th: pass
            else:
                cross=x+(th-vx)*(y-x)/(vy-vx)
                dwell += (y-cross) if vy>=th else (cross-x)
        row={'id':q['id'],'value_start':fmt(eval_node(name,a,model,{})),'value_end':fmt(eval_node(name,b,model,{})),'integral':fmt(integ),'dwell_ge':fmt(dwell)}
        rows.append(row)
    payload={'schema':'reconciliation-v1','queries':rows}
    payload['digest']=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return payload
