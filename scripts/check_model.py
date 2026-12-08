#!/usr/bin/env python3
import json, math, subprocess, sys
from pathlib import Path
r=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(r/'scripts/run_valuation.py')],check=True)
a=json.loads((r/'model/assumptions.json').read_text()); x=json.loads((r/'model/results.json').read_text())
assert x['shares']==51219400
assert math.isclose(x['book_2026e'],112875.78,abs_tol=1e-6)
assert math.isclose(x['net_debt_2026e'],97023,abs_tol=1e-6)
assert math.isclose(x['scenarios']['base']['rows'][0]['fcff'],21360,abs_tol=1e-6)
assert math.isclose(111371.78+80708.01,192079.79,abs_tol=1e-6)
for v in x['scenarios'].values():
 for row in v['rows']:
  assert math.isclose(row['book_end'],row['book_start']+row['net_income_parent']-row['dividend'],abs_tol=1e-6)
print('PASS: arithmetic and capital continuity; forecasts and NCI proxy remain unverified')
