"""Check frozen denominators and both independent evidence validators."""
import argparse,hashlib,json
from pathlib import Path
from check_annotations import check_record
from check_queries import check
ROOT=Path(__file__).resolve().parents[1]
def audit(out):
    complete=json.loads((out/'COMPLETE.json').read_text())
    for name,sha in complete['files'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest()==sha,name
    freeze=json.loads((ROOT/'EXECUTION_FREEZE.json').read_text())
    for name,sha in freeze['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name
    inputs=json.loads((ROOT/'inputs/INPUT_FREEZE.json').read_text())
    for name,sha in inputs['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name
    slots=json.loads((ROOT/'inputs/slots.json').read_text())['slots'];expected={s['id']:s for s in slots};counts={};query_count=0;score_count=0
    for module in [m['analysis_module'] for m in inputs['modules']]:
        reference_db=None
        for arm in ('native','coverage-first','full-gate'):
            directory=out/f'{module}--{arm}';d=json.loads((directory/'evaluation.json').read_text());assert d['module']==module and d['arm']==arm
            actual={r['slot']['id'] for r in d['results']};assert actual=={k for k,s in expected.items() if s['module']==module}
            assert len(actual)==len(d['results'])
            for r in d['results']:
                assert r['slot']==expected[r['slot']['id']];check_record(r)
            query_payload=json.loads((directory/'queries.json').read_text());db=query_payload['database']
            canonical_db=None if db is None else {'attributes':db['attributes'],'idfs':db['idfs'],'average':db['average']}
            if arm=='native':reference_db=canonical_db
            else:assert canonical_db==reference_db, f'Candidate database differs across arms: {module}/{arm}'
            q=check(directory/'queries.json');query_count+=q['queries'];score_count+=q['score_values'];counts[f'{module}/{arm}']=len(actual)
    assert sum(counts.values())==len(slots)*3
    return {'selected_slots':len(slots),'arm_slot_records':sum(counts.values()),'query_calls':query_count,'independent_score_values':score_count,'independent_decimal_precision':80,'module_arm_counts':counts,'frozen_source_checks':True,'annotation_AST_and_diagnostic_checks':True}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');a=p.parse_args();out=Path(a.directory);r=audit(out);(out/'independent-complete-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
