"""Validate the sole inserted annotation and retained raw checker differences."""
import ast
import hashlib
import json
import re
from pathlib import Path

def check_record(r):
    if r['state']!='checked':assert r['state'] in ('abstained','unrepresentable');return
    base=ast.parse(r['baseline_source']);typed=ast.parse(r['annotated_source']);slot=r['slot'];body=typed.body
    if slot['class']!='global':body=next(n for n in body if isinstance(n,ast.ClassDef) and n.name==slot['class']).body
    fn=next(n for n in body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==slot['function'])
    if slot['slot']=='return':annotation=fn.returns;fn.returns=None
    else:
        a=fn.args;params=[*a.posonlyargs,*a.args,*a.kwonlyargs]+([a.vararg] if a.vararg else [])+([a.kwarg] if a.kwarg else [])
        arg=next(a for a in params if a.arg==slot['slot']);annotation=arg.annotation;arg.annotation=None
    assert ast.dump(annotation)==ast.dump(ast.parse(r['prediction'],mode='eval').body)
    assert ast.dump(base)==ast.dump(typed),'More than one annotation/statement changed'
    for label in ('baseline','annotated'):
        assert hashlib.sha256(r[label+'_source'].encode()).hexdigest()==r[label+'_source_sha256']
        errors=[]
        for line in r[label]['stdout'].splitlines():
            parts=re.fullmatch(r'<module\.py>:(\d+):(?:\d+:)? error: (.*)',line)
            if parts:
                rest=parts[2];code=re.search(r'  \[([^\]]+)\]$',rest)
                errors.append({'line':int(parts[1]),'message':rest[:code.start()] if code else rest,'code':code[1] if code else ''})
        assert errors==r[label]['diagnostics']
    old={(e['line'],e['message'],e['code']) for e in r['baseline']['diagnostics']}
    new=[e for e in r['annotated']['diagnostics'] if (e['line'],e['message'],e['code']) not in old]
    assert new==r['new_diagnostics'];assert r['no_new_errors']==(not new);assert r['zero_errors']==(not r['annotated']['diagnostics'])

if __name__=='__main__':
    import sys
    d=json.loads(Path(sys.argv[1]).read_text())
    for r in d['results']:check_record(r)
    print('ANNOTATION CHECK PASS',len(d['results']))
