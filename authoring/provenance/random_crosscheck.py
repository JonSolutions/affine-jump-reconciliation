#!/usr/bin/env python3
"""Synthetic independent cross-check. Run from the unpacked bundle.
The point-evaluator below does not construct affine segments at all.
"""
import importlib.util
import json
import random
import time
from fractions import Fraction as Q
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

ref=load('ref',ROOT/'solution/reference_solver.py')
oracle=load('oracle',ROOT/'authoring/provenance/oracle.py')
rng=random.Random(9260923)
choices=[Q(0),Q(1),Q(2),Q(5,2),Q(3),Q(4),Q(6),Q(9),Q(11),Q(12)]

def n(lo=-5,hi=5):return str(Q(rng.randint(lo,hi),rng.randint(1,7)))

def model():
    bases={}
    for j in range(rng.randint(1,4)):
        events=[]
        for t in sorted(rng.sample(choices,rng.randint(2,5))):
            updates=rng.sample(['set','add','slope'],rng.randint(1,3))
            # More than one record at a timestamp is deliberate.
            for k in updates: events.append({'time':str(t), k:n()})
        rng.shuffle(events)
        bases[f'b{j}']={'initial':{'value':n(),'slope':n(-2,2)},'events':events}
    derived={};order=[];available=list(bases)
    for j in range(rng.randint(1,5)):
        parents=rng.sample(available,rng.randint(1,min(3,len(available))))
        epochs=[]
        for t in sorted(rng.sample(choices,rng.randint(1,3))):
            update={'time':str(t)}
            if rng.getrandbits(1): update['bias']=n(-2,2)
            if rng.getrandbits(1): update['coeffs']={rng.choice(parents):n(-2,2)}
            if len(update)==1: update['low']='-3';update['high']='3'
            epochs.append(update)
        name=f'd{j}'
        derived[name]={'parents':parents,'coeffs':{p:n(-2,2) for p in parents},'bias':n(-2,2),
                       'low':'-3','high':'3','epochs':epochs}
        available.append(name);order.append(name)
    queries=[]
    for j in range(rng.randint(5,10)):
        a,b=sorted(rng.sample(choices,2))
        queries.append({'id':f'q{j}','node':rng.choice(available),'start':str(a),'end':str(b),'threshold':n(-3,3)})
    # Probe the right-side state exactly at the last query time.
    queries.append({'id':'terminal','node':rng.choice(available),'start':'12','end':'12','threshold':'0'})
    return {'bases':bases,'derived':derived,'derived_order':order,'queries':queries}


def direct_at(m,name,t):
    t=Q(t)
    if name in m['bases']:
        node=m['bases'][name]
        v=Q(node['initial']['value']);s=Q(node['initial']['slope']);last=Q(0)
        events={}
        for event in node['events']:events.setdefault(Q(event['time']),[]).append(event)
        for when in sorted(events):
            if when>t:break
            v+=s*(when-last)
            rows=events[when]
            sets=[Q(x['set']) for x in rows if 'set' in x]
            slopes=[Q(x['slope']) for x in rows if 'slope' in x]
            if sets:v=sets[0]
            v+=sum((Q(x['add']) for x in rows if 'add' in x),Q(0))
            if slopes:s=slopes[0]
            last=when
        return v+s*(t-last)
    node=m['derived'][name]
    coef={p:Q(v) for p,v in node['coeffs'].items()}
    bias=Q(node['bias']);low=Q(node['low']);high=Q(node['high'])
    for e in sorted(node['epochs'],key=lambda x:Q(x['time'])):
        if Q(e['time'])>t:break
        if 'bias' in e:bias=Q(e['bias'])
        if 'low' in e:low=Q(e['low'])
        if 'high' in e:high=Q(e['high'])
        for p,c in e.get('coeffs',{}).items():coef[p]=Q(c)
    raw=bias+sum((coef[p]*direct_at(m,p,t) for p in node['parents']),Q(0))
    return min(high,max(low,raw))


def main():
    start=time.perf_counter()
    count=200;points=0
    for i in range(count):
        m=model()
        actual=ref.solve(m)
        independent=oracle.solve(m)
        assert actual==independent,(i,'full-result mismatch')
        for q,row in zip(m['queries'],actual['queries']):
            for label,field in [('start','value_start'),('end','value_end')]:
                assert Q(row[field])==direct_at(m,q['node'],q[label]),(i,q['id'],label)
                points+=1
    duration=time.perf_counter()-start
    report={'seed':9260923,'models':count,'reference_independent_matches':count,
            'direct_point_checks':points,'direct_point_mismatches':0,'duration_seconds':round(duration,3)}
    (ROOT/'authoring/evidence/random-crosscheck.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
