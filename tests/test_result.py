import hashlib, json, re
from pathlib import Path

RESULT=Path('/app/result.json')
GOLDEN=Path('/tests/golden.json')
RAT=re.compile(r'^-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?$')


def load_json(path):
    return json.loads(path.read_text())


def test_result_exists_regular_file():
    assert RESULT.exists() and RESULT.is_file() and not RESULT.is_symlink()
    assert RESULT.stat().st_size < 100_000


def test_strict_schema_and_canonical_rationals():
    got=load_json(RESULT)
    assert set(got)=={'schema','queries','digest'}
    assert got['schema']=='reconciliation-v1'
    assert isinstance(got['queries'],list)
    for row in got['queries']:
        assert set(row)=={'id','value_start','value_end','integral','dwell_ge'}
        assert isinstance(row['id'],str)
        for k in ('value_start','value_end','integral','dwell_ge'):
            s=row[k]
            assert isinstance(s,str) and RAT.fullmatch(s)
            if '/' in s:
                n,d=s.split('/')
                import math
                assert math.gcd(abs(int(n)),int(d))==1
        assert not row['dwell_ge'].startswith('-')
    raw=json.dumps(got['queries'],sort_keys=True,separators=(',',':')).encode()
    assert got['digest']==hashlib.sha256(raw).hexdigest()


def test_exact_ground_truth():
    assert load_json(RESULT)==load_json(GOLDEN)
