#!/usr/bin/env python3
"""Three hand-built lightweight partial attempts, not frontier-agent trials.
This is an authoring-only experiment. A disposable host mounts /app and /tests.
"""
import json
import subprocess
import tempfile
from pathlib import Path
import time

ROOT=Path(__file__).resolve().parents[2]
RESULT=Path('/app/result.json')
LOG=Path('/logs/verifier')

def grade(label):
    (LOG/'reward.txt').unlink(missing_ok=True)
    (LOG/'ctrf.json').unlink(missing_ok=True)
    start=time.perf_counter()
    p=subprocess.run(['bash',str(ROOT/'tests/test.sh')],cwd='/tests',capture_output=True,text=True,timeout=45)
    ctrf=json.loads((LOG/'ctrf.json').read_text()) if (LOG/'ctrf.json').exists() else None
    return {'label':label,'reward':(LOG/'reward.txt').read_text().strip(),
            'passed':ctrf['results']['summary']['passed'] if ctrf else None,
            'failed':ctrf['results']['summary']['failed'] if ctrf else None,
            'time_seconds':round(time.perf_counter()-start,4),
            'stdout_first_lines':p.stdout.strip().splitlines()[:3]}

def run_source(text,name):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/name
        path.write_text(text)
        subprocess.run(['python',str(path),'/app/data/experiment.json','/app/result.json'],check=True,timeout=30)


def main():
    results=[]
    # Untouched starter.
    RESULT.unlink(missing_ok=True)
    subprocess.run(['python',str(ROOT/'environment/run_engine.py')],check=True,timeout=30)
    results.append(grade('untouched_starter'))
    original=(ROOT/'solution/reference_solver.py').read_text()
    assert original.count('        if m:\n            for bound in (lo,hi):')==1
    endpoint=original.replace('        if m:\n            for bound in (lo,hi):','        if False and m:\n            for bound in (lo,hi):')
    run_source(endpoint,'endpoint_only.py')
    results.append(grade('endpoint_only_saturation'))
    assert original.count("if q(e['time'])>t: break")==1
    wrong_epoch=original.replace("if q(e['time'])>t: break", "if q(e['time'])>=t: break")
    run_source(wrong_epoch,'left_sided_epochs.py')
    results.append(grade('left_sided_calibration_epochs'))
    subprocess.run(['bash','/solution/solve.sh'],check=True,timeout=30)
    results.append(grade('reference_after_shallow_probes'))
    assert [x['reward'] for x in results] == ['0','0','0','1'],results
    (ROOT/'authoring/evidence/shallow-results.json').write_text(json.dumps({'kind':'local hand-built strategies (NOT real AI-agent easiness probe)','results':results},indent=2,sort_keys=True)+'\n')
    for x in results: print(x)

if __name__=='__main__':main()
