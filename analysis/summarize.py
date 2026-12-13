import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('directory');a=p.parse_args();out=Path(a.directory)
slots=json.loads((ROOT/'inputs/slots.json').read_text())['slots'];records={arm:{} for arm in ('native','coverage-first','full-gate')};modules={}
for f in sorted(out.glob('*/evaluation.json')):
    d=json.loads(f.read_text());records[d['arm']].update({r['slot']['id']:r for r in d['results']})
def stats(rows):
    return {'selected':len(rows),'nontrivial':sum(r['state']!='abstained' for r in rows),'abstained':sum(r['state']=='abstained' for r in rows),'unrepresentable':sum(r['state']=='unrepresentable' for r in rows),'checked':sum(r['state']=='checked' for r in rows),'no_new_errors':sum(r.get('no_new_errors',False) for r in rows),'zero_errors':sum(r.get('zero_errors',False) for r in rows),'baseline_has_errors':sum(bool(r.get('baseline',{}).get('diagnostics')) for r in rows),'new_error_diagnostics':sum(len(r['new_diagnostics']) for r in rows),'predictions_with_nested_any':sum(r.get('nested_any',False) for r in rows)}
for arm,rows in records.items():assert set(rows)=={s['id'] for s in slots}
for module in sorted({s['module'] for s in slots}):modules[module]={arm:stats([r for r in rows.values() if r['slot']['module']==module]) for arm,rows in records.items()}
paired={}
for control in ('native','coverage-first'):
    win=[];loss=[];tie=[]
    for s in slots:
        i=s['id'];candidate=records['full-gate'][i].get('no_new_errors',False);baseline=records[control][i].get('no_new_errors',False)
        (win if candidate and not baseline else loss if baseline and not candidate else tie).append(i)
    paired[control]={'gains':win,'losses':loss,'ties':tie,'net_slots':len(win)-len(loss),'denominator':len(slots),'net_percentage_points':100*(len(win)-len(loss))/len(slots)}
r={'cohort':len(slots),'arms':{arm:stats(list(rows.values())) for arm,rows in records.items()},'modules':modules,'paired_full_gate_minus':paired,'interpretation_scope':'no-new-checker-diagnostic coverage on this fixed cohort; not runtime soundness or population superiority'};(out/'summary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('modules','paired_full_gate_minus')},indent=2));print({k:{x:v for x,v in vals.items() if x not in ('gains','losses','ties')} for k,vals in paired.items()})
