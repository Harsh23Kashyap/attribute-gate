"""Evaluate each frozen slot independently; checker is not a selection policy."""
import ast
import copy
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PYTHON=ROOT/'.venv/bin/python'
ARGS=['--python-version','3.12','--check-untyped-defs','--ignore-missing-imports','--no-incremental','--show-error-codes','--no-error-summary','--no-pretty']

def function(tree,slot):
    body=tree.body
    if slot['class']!='global':body=next(n for n in body if isinstance(n,ast.ClassDef) and n.name==slot['class']).body
    return next(n for n in body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==slot['function'])

def add_imports(tree,annotation):
    names=sorted({n.id for n in ast.walk(ast.parse(annotation,mode='eval')) if isinstance(n,ast.Name) and n.id not in ('None','True','False')})
    header=[ast.Import(names=[ast.alias(name=n)]) for n in names]
    # Keep docstring and any future imports first.
    i=1 if tree.body and isinstance(tree.body[0],ast.Expr) and isinstance(tree.body[0].value,ast.Constant) and isinstance(tree.body[0].value.value,str) else 0
    while i<len(tree.body) and isinstance(tree.body[i],ast.ImportFrom) and tree.body[i].module=='__future__':i+=1
    tree.body[i:i]=header;ast.fix_missing_locations(tree)
    return names

def diagnostics(text):
    result=[]
    for line in text.splitlines():
        m=re.match(r'^.*?\.py:(\d+):(?:\d+:)? error: (.*?)(?:  \[([^\]]+)\])?$',line)
        if m:result.append({'line':int(m[1]),'message':m[2],'code':m[3] or ''})
    return result

def invoke(path):
    env=os.environ.copy();env['MYPYPATH']=str(ROOT/'inputs/modules');env['PYTHONHASHSEED']='0'
    p=subprocess.run([str(PYTHON),'-m','mypy',*ARGS,str(path)],text=True,capture_output=True,env=env,timeout=120)
    if p.returncode not in (0,1):raise RuntimeError(f'Checker infrastructure failure {p.returncode}: {p.stdout}\n{p.stderr}')
    text=p.stdout.replace(str(path),'<module.py>');errors=diagnostics(p.stdout)
    if p.returncode==1 and not errors:raise RuntimeError('Nonzero checker without parseable diagnostics: '+p.stdout)
    return {'exit_status':p.returncode,'stdout':text,'stderr':p.stderr,'diagnostics':errors}

def evaluate(slot,prediction,work):
    base={'slot':slot,'prediction':prediction,'state':'abstained','new_diagnostics':[]}
    if prediction in ('','None','typing.Any','Any','types.NoneType'):return base
    try:
        tree=ast.parse((ROOT/'inputs/modules'/f'{slot["module"]}.py').read_text());names=add_imports(tree,prediction);node=function(tree,slot)
        baseline=ast.unparse(tree)+'\n'
        if slot['slot']=='return':node.returns=ast.parse(prediction,mode='eval').body
        else:
            args=node.args.posonlyargs+node.args.args+([node.args.vararg] if node.args.vararg else [])+node.args.kwonlyargs+([node.args.kwarg] if node.args.kwarg else [])
            arg=next(a for a in args if a.arg==slot['slot']);arg.annotation=ast.parse(prediction,mode='eval').body
        ast.fix_missing_locations(tree);annotated=ast.unparse(tree)+'\n';compile(annotated,'<annotation>','exec',dont_inherit=True)
    except (SyntaxError,StopIteration,ValueError) as e:return {**base,'state':'unrepresentable','reason':type(e).__name__+': '+str(e)}
    path=work/f'{slot["module"]}.py';path.write_text(baseline);b=invoke(path);path.write_text(annotated);a=invoke(path)
    keys=lambda rows:{(x['line'],x['message'],x['code']) for x in rows}
    existing=keys(b['diagnostics']);new=[x for x in a['diagnostics'] if (x['line'],x['message'],x['code']) not in existing]
    return {**base,'state':'checked','imports':names,'baseline':b,'annotated':a,'new_diagnostics':new,'no_new_errors':not new,'zero_errors':not a['diagnostics'],'baseline_source':baseline,'annotated_source':annotated,'baseline_source_sha256':hashlib.sha256(baseline.encode()).hexdigest(),'annotated_source_sha256':hashlib.sha256(annotated.encode()).hexdigest(),'nested_any':'Any' in prediction}
