#!/usr/bin/env python3
import json
from pathlib import Path
from engine import solve

src = Path('/app/data/experiment.json')
out = Path('/app/result.json')
out.write_text(json.dumps(solve(json.loads(src.read_text())), indent=2, sort_keys=True) + '\n')
print(out)
