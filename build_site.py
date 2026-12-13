"""Project only saved evidence into the public application."""
import ast,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;SITE=ROOT/'website';(SITE/'data').mkdir(parents=True,exist_ok=True)
ARMS=('native','coverage-first','full-gate');slots=json.loads((ROOT/'inputs/slots.json').read_text())['slots'];evaluations={};queries={}
for arm in ARMS:
 evaluations[arm]={}
 for f in (ROOT/'results/first').glob(f'*--{arm}/evaluation.json'):
  d=json.loads(f.read_text());evaluations[arm].update({r['slot']['id']:r for r in d['results']});queries[(d['module'],arm)]=json.loads((f.parent/'queries.json').read_text())
index=[]
for i,slot in enumerate(slots):
 source=(ROOT/'inputs/modules'/f'{slot["module"]}.py').read_text();tree=ast.parse(source);body=tree.body
 if slot['class']!='global':body=next(n for n in body if isinstance(n,ast.ClassDef) and n.name==slot['class']).body
 fn=next(n for n in body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==slot['function'])
 if slot['slot']=='return':root_kind='AST';root_line=fn.lineno;root_col=fn.col_offset
 else:
  args=fn.args;all_args=args.posonlyargs+args.args+([args.vararg] if args.vararg else [])+args.kwonlyargs+([args.kwarg] if args.kwarg else [])
  arg=next(a for a in all_args if a.arg==slot['slot']);root_kind='arg';root_line=arg.lineno;root_col=arg.col_offset
 arms={};native_ok=evaluations['native'][slot['id']].get('no_new_errors',False);gate_ok=evaluations['full-gate'][slot['id']].get('no_new_errors',False)
 category='gain' if gate_ok and not native_ok else 'loss' if native_ok and not gate_ok else 'tie'
 for arm in ARMS:
  raw=evaluations[arm][slot['id']];row={k:v for k,v in raw.items() if k not in ('baseline_source','annotated_source','slot')};query=queries[(slot['module'],arm)];matched=[q for q in query['queries'] if any(loc[0]==root_kind and loc[1]==root_line and loc[2]==root_col for loc in q['locations'])]
  row['root_matching_queries']=matched
  if matched:
   db=query['database'];used=set(c for q in matched for c in q['classes']);row['candidate_attributes']={c:db['attributes'][c] for c in sorted(used)}
  else:row['candidate_attributes']={}
  arms[arm]=row
 record={'index':i,'slot':slot,'source':ast.get_source_segment(source,fn),'function_start_line':fn.lineno,'category':category,'arms':arms,'scope':'First frozen run on pinned standard-library code. Saved checker fixtures; no new inference is run in this browser.'}
 name=f'{i}.json.gz';(SITE/'data'/name).write_bytes(gzip.compress((json.dumps(record,separators=(',',':'))+'\n').encode(),mtime=0));index.append({'index':i,'module':slot['module'],'class':slot['class'],'function':slot['function'],'slot':slot['slot'],'category':category,'gate_state':arms['full-gate']['state'],'id':slot['id']})
summary=json.loads((ROOT/'results/first/summary.json').read_text());(SITE/'study.json').write_text(json.dumps({'cases':index,'summary':summary,'research_revision':'ebc77aa','scope':'192 preselected slots, six CPython3.12.12modules; not the original paper benchmark reproduction','fresh_state':'Fresh execution complete: all predictions, checker evaluations and summaries match. Candidate ordering and floating-point score roundoff varied; 59/90 registered files are byte-identical. Both runs are retained.'},separators=(',',':'))+'\n')
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SITE.rglob('*')) if p.is_file()};(ROOT/'WEBSITE_RELEASE.json').write_text(json.dumps(manifest,indent=2)+'\n');print('PROJECTED',len(index),'cases',len(manifest),'runtime files',sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file()),'bytes')
