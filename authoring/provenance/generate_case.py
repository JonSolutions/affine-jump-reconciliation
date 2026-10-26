#!/usr/bin/env python3
import json, random
from pathlib import Path
from oracle import solve
SEED=918273
random.seed(SEED)
# Hand-shaped topology; the fixed seed only generates the query mix and harmless event perturbations.
model={
 'seed':SEED,
 'bases':{
  'a':{'initial':{'value':'3/2','slope':'2/5'},'events':[
    {'time':'3','add':'-5/4'},{'time':'3','slope':'-1/3'},{'time':'11/2','set':'7/3'},{'time':'11/2','add':'1/6'},{'time':'8','slope':'5/7'},{'time':'12','add':'-9/5'}]},
  'b':{'initial':{'value':'-2','slope':'3/4'},'events':[
    {'time':'2','add':'5/3'},{'time':'5','set':'-4/5'},{'time':'5','slope':'2/9'},{'time':'17/2','add':'7/6'},{'time':'13','slope':'-4/11'}]},
  'c':{'initial':{'value':'5/3','slope':'-2/7'},'events':[
    {'time':'4','slope':'5/8'},{'time':'4','add':'-3/2'},{'time':'7','set':'1/4'},{'time':'10','add':'8/9'},{'time':'10','slope':'-5/12'},{'time':'29/2','add':'2/3'}]},
  'd':{'initial':{'value':'1/5','slope':'7/10'},'events':[
    {'time':'3','set':'-1'},{'time':'3','add':'2/5'},{'time':'6','slope':'-3/8'},{'time':'9','add':'11/10'},{'time':'25/2','set':'3/7'},{'time':'25/2','slope':'1/2'}]}
 },
 'derived_order':['u','v','w','x','y','z','omega'],
 'derived':{
  'u':{'parents':['a','b'],'bias':'1/3','coeffs':{'a':'4/5','b':'-3/7'},'low':'-2','high':'3','epochs':[
    {'time':'5','coeffs':{'b':'2/3'}},{'time':'10','high':'5/2','bias':'-1/4'}]},
  'v':{'parents':['b','c'],'bias':'-2/5','coeffs':{'b':'-5/6','c':'7/8'},'low':'-5/2','high':'9/4','epochs':[
    {'time':'4','low':'-7/4'},{'time':'9','coeffs':{'b':'1/2','c':'-3/5'}}]},
  'w':{'parents':['u','d'],'bias':'1/6','coeffs':{'u':'5/4','d':'-2/3'},'low':'-3','high':'13/5','epochs':[
    {'time':'6','coeffs':{'u':'-4/3'}},{'time':'12','bias':'7/10','high':'11/5'}]},
  'x':{'parents':['u','v'],'bias':'-1/7','coeffs':{'u':'3/5','v':'4/3'},'low':'-8/3','high':'7/3','epochs':[
    {'time':'15/2','coeffs':{'u':'-7/6'}},{'time':'13','low':'-2'}]},
  'y':{'parents':['v','w','c'],'bias':'2/9','coeffs':{'v':'5/7','w':'-3/4','c':'1/5'},'low':'-11/4','high':'3','epochs':[
    {'time':'5','coeffs':{'c':'-2/5'}},{'time':'21/2','bias':'-5/8'}]},
  'z':{'parents':['x','y'],'bias':'-3/10','coeffs':{'x':'7/9','y':'-5/6'},'low':'-12/5','high':'13/6','epochs':[
    {'time':'8','high':'7/4'},{'time':'12','coeffs':{'y':'4/5'}}]},
  'omega':{'parents':['z','w','a'],'bias':'1/8','coeffs':{'z':'6/5','w':'-2/7','a':'3/10'},'low':'-5/2','high':'11/5','epochs':[
    {'time':'17/2','coeffs':{'z':'-9/8'}},{'time':'14','low':'-9/4','bias':'2/3'}]}
 },
 'queries':[]
}
windows=[('u','1','15','1/2'),('v','0','14','-1/3'),('w','2','16','3/5'),('x','3','15','0'),('y','1','16','-2/5'),('z','4','16','1/4'),('omega','0','16','-1/2'),
('omega','3','29/2','3/4'),('z','5','27/2','-3/4'),('y','11/2','14','1'),('x','7/2','25/2','-1'),('w','4','31/2','0'),('v','2','12','1/2'),('u','3','13','2'),
('omega','5','15','0'),('z','0','12','1'),('y','6','16','-1/5'),('x','8','16','2/3')]
for i,(n,a,b,h) in enumerate(windows,1): model['queries'].append({'id':f'q{i:02d}','node':n,'start':a,'end':b,'threshold':h})
root=Path(__file__).resolve().parents[2]
(root/'environment/data/experiment.json').write_text(json.dumps(model,indent=2,sort_keys=True)+'\n')
(root/'tests/golden.json').write_text(json.dumps(solve(model),indent=2,sort_keys=True)+'\n')
(root/'authoring/provenance/seed.txt').write_text(str(SEED)+'\n')
