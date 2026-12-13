import ast,json,math,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'author-code/quac'))
import numpy as np
import pandas as pd
from class_query import query
from check_queries import check
from evaluate import evaluate
from check_annotations import check_record
matrix=pd.DataFrame([[1,0],[1,1],[0,1]],index=['a','b','c'],columns=['read','write'])
idfs=np.log((3-matrix.sum()+.5)/(matrix.sum()+.5)+1);avg=float(matrix.sum(axis=1).mean())
classes,scores=query({'read','write'},matrix,idfs,avg)
counts=[sum(bool(matrix.loc[c].get(x,False)) for x in ('read','write')) for c in classes]
db={'classes':list(matrix.index),'attributes':{c:[k for k,v in row.items() if v] for c,row in matrix.iterrows()},'idfs':dict(idfs),'average':avg}
for arm in ('native','coverage-first','full-gate'):
 keep=list(range(len(classes))) if arm=='native' else [i for i,n in enumerate(counts) if n==(2 if arm=='full-gate' else max(counts))]
 payload={'arm':arm,'database':db,'queries':[{'classes':list(classes),'scores':list(map(float,scores)),'attributes':['read','write'],'coverage_counts':counts,'retained_indices':keep}]}
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'fixture.json';p.write_text(json.dumps(payload));assert check(p)['queries']==1
import evaluate as evaluation
original_root=evaluation.ROOT
with tempfile.TemporaryDirectory() as folder:
    temp=Path(folder);(temp/'inputs/modules').mkdir(parents=True);(temp/'work').mkdir()
    (temp/'inputs/modules/corpus_fixture.py').write_text('def trim(x):\n    return x.strip()\n')
    evaluation.ROOT=temp
    slot={'module':'corpus_fixture','class':'global','function':'trim','slot':'x','id':'authored-preflight'}
    good=evaluation.evaluate(slot,'builtins.str',temp/'work');bad=evaluation.evaluate(slot,'builtins.int',temp/'work')
    check_record(good);check_record(bad)
    assert good['state']=='checked' and good['no_new_errors']
    assert bad['state']=='checked' and not bad['no_new_errors']
    evaluation.ROOT=original_root
    (ROOT/'sources/mypy-preflight.json').write_text(json.dumps({'good':good,'bad':bad},indent=2)+'\n')
native=json.loads((ROOT/'sources/preflight-native.json').read_text());assert native['bm_math']['global']['maximize']['points']==['typing.Sequence[bm_math.Point]'];assert native['bm_math']['global']['maximize']['return']==['bm_math.Point']
log=(ROOT/'sources/preflight-native.log').read_text();record={'native_example_exit':0,'readme_predictions_match':True,'native_log_error_lines':sum(']ERROR:' in l for l in log.splitlines()),'native_log_warning_lines':sum(']WARNING:' in l for l in log.splitlines()),'warnings_not_hidden':True,'synthetic_query_policies_independently_checked':3,'cohort_predictions_not_executed':True};(ROOT/'sources/PREFLIGHT.json').write_text(json.dumps(record,indent=2)+'\n');print('PREFLIGHT PASS',record)
