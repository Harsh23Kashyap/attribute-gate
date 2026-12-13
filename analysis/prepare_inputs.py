"""Pin standard-library sources and select typing slots before inference."""
import ast
import hashlib
import json
import shutil
import sys
import sysconfig
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODULES=('textwrap','shlex','colorsys','quopri','difflib','statistics')
class Untype(ast.NodeTransformer):
    def visit_arg(self,node):
        node.annotation=None;node.type_comment=None;return node
    def visit_FunctionDef(self,node):
        self.generic_visit(node);node.returns=None;node.type_comment=None;return node
    visit_AsyncFunctionDef=visit_FunctionDef
    def visit_AnnAssign(self,node):
        self.generic_visit(node)
        return ast.copy_location(ast.Assign(targets=[node.target],value=node.value),node) if node.value is not None else ast.copy_location(ast.Pass(),node)
    def visit_Assign(self,node):
        self.generic_visit(node);node.type_comment=None;return node

def args(fn):
    a=fn.args
    return a.posonlyargs+a.args+([a.vararg] if a.vararg else [])+a.kwonlyargs+([a.kwarg] if a.kwarg else [])

def slots(module,tree):
    for top in tree.body:
        pairs=[('global',top)] if isinstance(top,(ast.FunctionDef,ast.AsyncFunctionDef)) else [(top.name,n) for n in top.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))] if isinstance(top,ast.ClassDef) else []
        for cls,fn in pairs:
            for arg in [x.arg for x in args(fn)]+['return']:
                if cls!='global' and (arg in ('self','cls') or (fn.name in ('__init__','__new__') and arg=='return')):continue
                key='|'.join((module,cls,fn.name,arg))
                yield {'module':module,'class':cls,'function':fn.name,'slot':arg,'line':fn.lineno,'id':key,'selection_hash':hashlib.sha256(('quac-slot-v1|'+key).encode()).hexdigest()}

if __name__=='__main__':
    assert sys.version_info[:2]==(3,12)
    dest=ROOT/'inputs';assert not (dest/'INPUT_FREEZE.json').exists()
    std=Path(sysconfig.get_path('stdlib'));inventory=[];all_slots=[]
    for name in MODULES:
        raw=(std/f'{name}.py').read_bytes();(dest/'raw'/f'{name}.py').write_bytes(raw)
        tree=Untype().visit(ast.parse(raw));ast.fix_missing_locations(tree)
        module='corpus_'+name;text=ast.unparse(tree)+'\n';(dest/'modules'/f'{module}.py').write_text(text)
        all_slots.extend(slots(module,ast.parse(text)))
        inventory.append({'original_module':name,'analysis_module':module,'raw_sha256':hashlib.sha256(raw).hexdigest(),'untyped_sha256':hashlib.sha256(text.encode()).hexdigest(),'raw_bytes':len(raw)})
    ordered=sorted(all_slots,key=lambda x:x['selection_hash']);selected=ordered[:192]
    (dest/'slots.json').write_text(json.dumps({'eligible':len(ordered),'selected':len(selected),'selection':'first192sha256quac-slot-v1; no predictions or checker outcomes inspected','slots':selected},indent=2)+'\n')
    license_path=std/'LICENSE.txt'
    if license_path.exists():shutil.copy2(license_path,dest/'PYTHON_LICENSE.txt')
    record={'python':sys.version,'modules':inventory,'all_eligible_slots':len(ordered),'selected_slots':len(selected),'excluded_authors_example':'bm_math used only for compatibility preflight','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}}
    (dest/'INPUT_FREEZE.json').write_text(json.dumps(record,indent=2)+'\n');print('INPUTS ONLY',len(inventory),'modules',len(ordered),'eligible',len(selected),'selected; no inference')
