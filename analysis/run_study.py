import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from check_queries import check
from evaluate import evaluate
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=False)
slots=json.loads((ROOT/'inputs/slots.json').read_text())['slots'];mods=[x['analysis_module'] for x in json.loads((ROOT/'inputs/INPUT_FREEZE.json').read_text())['modules']];env=os.environ.copy();env['PYTHONHASHSEED']='0'
for module in mods:
 for arm in ('native','coverage-first','full-gate'):
  run=out/f'{module}--{arm}'
  with (out/f'{module}--{arm}.log').open('w') as log:
   p=subprocess.run([str(ROOT/'.venv/bin/python'),str(ROOT/'analysis/run_native.py'),'--module',module,'--arm',arm,'--out',str(run)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
  if p.returncode:raise RuntimeError(f'Native {module}/{arm} failed: {p.returncode}; no replacement permitted')
  raw=json.loads((run/'predictions.json').read_text());assert module in raw,f'Module omitted: {module}'
  audit=check(run/'queries.json');(run/'independent-query-check.json').write_text(json.dumps(audit,sort_keys=True,indent=2)+'\n')
  selected=[s for s in slots if s['module']==module]
  results=[]
  with tempfile.TemporaryDirectory(prefix='quac-annotation-') as tmp:
   for s in selected:
    predictions=raw.get(module,{}).get(s['class'],{}).get(s['function'],{}).get(s['slot'],[]);assert len(predictions)<=1
    results.append(evaluate(s,predictions[0] if predictions else '',Path(tmp)))
  (run/'evaluation.json').write_text(json.dumps({'module':module,'arm':arm,'results':results},sort_keys=True,indent=2)+'\n')
  print('COMPLETE MODULE ARM',module,arm,len(results),'selected slots',flush=True)
files={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*.json'))};(out/'COMPLETE.json').write_text(json.dumps({'selected_slots':len(slots),'arms':3,'files':files},sort_keys=True,indent=2)+'\n');print('STUDY COMPLETE',len(files),'scientific JSON files',flush=True)
