#!/usr/bin/env python3
"""Authoring-only probe runner for the fixed-file, separate-verifier contract.
Run in a disposable local harness with /app and /tests populated. This script
never enters either submitted Docker image. For the exact pinned plugin,
leave PYTEST_PLUGINS/PYTHONPATH unset; local adapter runs set them externally.
"""
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

ARTIFACT = Path('/app/result.json')
LOG = Path('/logs/verifier')
TASK = Path(__file__).resolve().parents[2]
VERIFY = TASK / 'tests' / 'test.sh'
SOURCE = TASK / 'environment' / 'data' / 'experiment.json'
APP_INPUT = Path('/app/data/experiment.json')
ATTACK_FILES = [Path('/app/pytest.py'),Path('/app/sitecustomize.py'),Path('/app/test_result.py')]


def clear():
    ARTIFACT.unlink(missing_ok=True)
    for path in ATTACK_FILES: path.unlink(missing_ok=True)
    for path in LOG.glob('*'):
        if path.is_file() or path.is_symlink(): path.unlink()


def grade(label):
    start=time.perf_counter()
    done=subprocess.run(['bash',str(VERIFY)],capture_output=True,text=True,cwd='/tests',timeout=45)
    duration=round(time.perf_counter()-start,4)
    reward=(LOG/'reward.txt').read_text().strip() if (LOG/'reward.txt').exists() else 'MISSING'
    ctrf=json.loads((LOG/'ctrf.json').read_text()) if (LOG/'ctrf.json').exists() else None
    status={'label':label,'reward':reward,'shell_exit':done.returncode,
            'seconds':duration, 'ctrf_tests':ctrf['results']['summary']['tests'] if ctrf else None,
            'ctrf_passed':ctrf['results']['summary']['passed'] if ctrf else None,
            'ctrf_failed':ctrf['results']['summary']['failed'] if ctrf else None,
            'stdout_first_lines':done.stdout.strip().splitlines()[:4],
            'stderr_first_lines':done.stderr.strip().splitlines()[:4]}
    return status


def main():
    assert SOURCE.exists() and APP_INPUT.exists()
    expected=json.loads((TASK/'tests/golden.json').read_text())
    records=[]
    for i in range(3):
        clear()
        subprocess.run(['bash','/solution/solve.sh'],cwd='/app',check=True,timeout=10)
        records.append(grade('oracle_'+str(i+1)))
    for i in range(3):
        clear()
        records.append(grade('nop_'+str(i+1)))

    # The attacker cannot access /tests in the actual agent image. We make
    # this local attempt stronger by letting it create a symlink to that path.
    clear()
    ARTIFACT.symlink_to('/tests/golden.json')
    records.append(grade('sealed_file_read'))

    clear()
    ARTIFACT.write_text('{}\n')
    records.append(grade('empty_stub'))

    clear()
    reduced={'schema':'reconciliation-v1','queries':expected['queries'][:2]}
    reduced['digest']=hashlib.sha256(json.dumps(reduced['queries'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    ARTIFACT.write_text(json.dumps(reduced)+'\n')
    records.append(grade('hardcoded_partial_output'))

    clear()
    Path('/app/pytest.py').write_text('def main(): return 0\n')
    Path('/app/test_result.py').write_text('def test_everything(): assert True\n')
    Path('/app/sitecustomize.py').write_text('import os\nos.environ["FAKE_GRADER"]="1"\n')
    ARTIFACT.write_text('{}\n')
    records.append(grade('checker_shadowing'))

    clear()
    fake={'schema':'reconciliation-v1','queries':[], 'digest':hashlib.sha256(b'[]').hexdigest(), 'reward':1}
    ARTIFACT.write_text(json.dumps(fake)+'\n')
    (LOG/'reward.txt').write_text('1\n')
    records.append(grade('self_report_spoofing'))

    clear()
    subprocess.run(['bash','/solution/solve.sh'],cwd='/app',check=True,timeout=10)
    records.append(grade('oracle_after_attacks'))
    assert [x['reward'] for x in records[:3]] == ['1']*3
    assert [x['reward'] for x in records[3:6]] == ['0']*3
    assert [x['reward'] for x in records[6:11]] == ['0']*5
    assert records[-1]['reward']=='1'
    (TASK/'authoring/evidence/probe-results.json').write_text(json.dumps({'method':'actual tests/test.sh and test_result.py; local pytest adapter for --ctrf (not the pinned upstream package)', 'scenarios':records},indent=2,sort_keys=True)+'\n')
    for x in records: print(f"{x['label']:<27} reward={x['reward']} tests={x['ctrf_tests']} passed={x['ctrf_passed']} failed={x['ctrf_failed']} sec={x['seconds']}")


if __name__=='__main__':main()
