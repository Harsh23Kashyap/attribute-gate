"""Verify saved scientific bytes and each public evidence record."""
import ast, gzip, hashlib, json
from pathlib import Path
R=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=json.loads((R/'SCIENTIFIC_SEAL.json').read_text())
for name,digest in seal.items():assert sha(R/name)==digest,name
manifest=json.loads((R/'WEBSITE_RELEASE.json').read_text())
actual={str(p.relative_to(R)):sha(p) for p in (R/'website').rglob('*') if p.is_file()}
assert actual==manifest
study=json.loads((R/'website/study.json').read_text());slots=json.loads((R/'inputs/slots.json').read_text())['slots'];assert len(study['cases'])==len(slots)==192
assert study['summary']==json.loads((R/'results/first/summary.json').read_text())
evals={}
for p in (R/'results/first').glob('*/evaluation.json'):
 d=json.loads(p.read_text());evals[(d['module'],d['arm'])]={r['slot']['id']:r for r in d['results']}
queries={}
for p in (R/'results/first').glob('*/queries.json'):
 d=json.loads(p.read_text());queries[(d['module'],d['arm'])]=d
for i,slot in enumerate(slots):
 record=json.loads(gzip.decompress((R/f'website/data/{i}.json.gz').read_bytes()));assert record['index']==i and record['slot']==slot
 source=(R/f'inputs/modules/{slot["module"]}.py').read_text();tree=ast.parse(source);body=tree.body
 if slot['class']!='global':body=next(n for n in body if isinstance(n,ast.ClassDef) and n.name==slot['class']).body
 fn=next(n for n in body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==slot['function'])
 assert record['source']==ast.get_source_segment(source,fn) and record['function_start_line']==fn.lineno
 for arm,row in record['arms'].items():
  original=evals[(slot['module'],arm)][slot['id']]
  for k,v in original.items():
   if k not in ('baseline_source','annotated_source','slot'):assert row[k]==v,(i,arm,k)
  q=queries[(slot['module'],arm)]
  if slot['slot']=='return':kind,line,col='AST',fn.lineno,fn.col_offset
  else:
   args=fn.args;allargs=args.posonlyargs+args.args+args.kwonlyargs+([args.vararg] if args.vararg else [])+([args.kwarg] if args.kwarg else [])
   a=next(x for x in allargs if x.arg==slot['slot']);kind,line,col='arg',a.lineno,a.col_offset
  expected=[x for x in q['queries'] if any(loc[:3]==[kind,line,col] for loc in x['locations'])]
  assert row['root_matching_queries']==expected
  used={c for x in expected for c in x['classes']}
  assert row['candidate_attributes']=={c:q['database']['attributes'][c] for c in used}
 native=record['arms']['native'].get('no_new_errors',False);gate=record['arms']['full-gate'].get('no_new_errors',False)
 assert record['category']==('gain' if gate and not native else 'loss' if native and not gate else 'tie')
 assert study['cases'][i]['category']==record['category']
print(json.dumps({'sealed_files':len(seal),'runtime_files':len(actual),'source_bound_cases':192,'source_bound_arm_records':576,'passed':True}))
