"""Run the pinned tool with a transparent class-query policy hook."""
import argparse
import ast
import hashlib
import inspect
import json
import runpy
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--module',required=True);p.add_argument('--arm',choices=('native','coverage-first','full-gate'),required=True);p.add_argument('--out',required=True);a=p.parse_args()
out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(ROOT/'author-code/quac'))
import numpy as np
import type_inference as inference
original=inference.query
calls=[];database=None

def hook(attributes,matrix,idfs,average):
    global database
    classes,scores=original(attributes,matrix,idfs,average)
    if database is None:
        database={'classes':[str(c) for c in matrix.index],'attributes':{str(c):sorted(k for k,v in row.items() if bool(v)) for c,row in matrix.iterrows()},'idfs':{str(k):float(v) for k,v in idfs.items()},'average':float(average)}
    counts=[sum(bool(matrix.loc[c].get(attr,False)) for attr in attributes) for c in classes]
    if a.arm=='native':keep=list(range(len(classes)))
    elif a.arm=='full-gate':keep=[i for i,n in enumerate(counts) if n==len(attributes)]
    else:
        maximum=max(counts,default=0);keep=[i for i,n in enumerate(counts) if n==maximum]
    frame=inspect.currentframe().f_back
    nodes=frame.f_locals.get('augmented_node_set',())
    locations=sorted([list(inference.transform_node(n)) for n in nodes],key=repr)
    calls.append({'query':len(calls),'attributes':sorted(attributes),'locations':locations,'classes':[str(c) for c in classes],'scores':[float(s) for s in scores],'coverage_counts':counts,'retained_indices':keep})
    return classes[keep],scores[keep]

inference.query=hook
sys.argv=[str(ROOT/'author-code/quac/main.py'),'--module-search-path',str(ROOT/'inputs/modules'),'--module-prefix',a.module,'--output-file',str(out/'predictions.json')]
try:
    namespace=runpy.run_path(str(ROOT/'author-code/quac/main.py'),run_name='__main__')
    assert a.module in namespace['module_name_to_module_node'], 'Target module was not analyzed'
    imported=namespace['module_name_to_module'][a.module]
    assert Path(imported.__file__).resolve()==(ROOT/'inputs/modules'/f'{a.module}.py').resolve(), 'Unexpected target import source'
finally:
    (out/'queries.json').write_text(json.dumps({'module':a.module,'arm':a.arm,'database':database,'queries':calls},sort_keys=True,indent=2)+'\n')
if not (out/'predictions.json').exists():raise RuntimeError('Native output missing')
(out/'COMPLETE.json').write_text(json.dumps({'module':a.module,'arm':a.arm,'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.json'))}},indent=2)+'\n')
