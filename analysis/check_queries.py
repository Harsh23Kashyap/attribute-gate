"""Independent Decimal scoring and set-based policy validation."""
import json
from decimal import Decimal,localcontext
from pathlib import Path

def check(path):
    d=json.loads(Path(path).read_text());db=d['database'];qs=d['queries'];largest=0.;ties=0
    if db is None:assert not qs;return {'queries':0,'score_values':0,'max_absolute_difference':0}
    sets={c:set(v) for c,v in db['attributes'].items()};N=len(sets);terms=set().union(*sets.values());score_values=0
    with localcontext() as ctx:
        ctx.prec=80
        avg=Decimal(sum(map(len,sets.values())))/N
        assert abs(float(avg)-db['average'])<1e-12
        idf={a:((Decimal(N-sum(a in v for v in sets.values()))+Decimal('.5'))/(Decimal(sum(a in v for v in sets.values()))+Decimal('.5'))+1).ln() for a in terms}
        assert set(idf)==set(db['idfs'])
        for term,value in idf.items():assert abs(float(value)-db['idfs'][term])<1e-12
        for q in qs:
            attrs=set(q['attributes']);assert len(attrs)==len(q['attributes']);scores={}
            for c,v in sets.items():
                normal=Decimal('1.5')*(Decimal('.25')+Decimal('.75')*len(v)/avg)
                scores[c]=sum((idf.get(a,Decimal(0))*Decimal('2.5')/(1+normal) for a in attrs if a in v),Decimal(0))
            assert len(q['classes']) in (0,N)
            if not q['classes']:
                assert max(scores.values(),default=0)==0;assert q['retained_indices']==[];continue
            assert set(q['classes'])==set(sets)
            observed=[]
            for c,s,count in zip(q['classes'],q['scores'],q['coverage_counts']):
                delta=abs(float(scores[c])-s);largest=max(largest,delta);assert delta<1e-10,(c,delta);assert count==len(attrs&sets[c]);observed.append(s);score_values+=1
            assert all(x+1e-10>=y for x,y in zip(observed,observed[1:]));ties+=sum(abs(x-y)<1e-12 for x,y in zip(observed,observed[1:]))
            if d['arm']=='native':expected=set(range(N))
            elif d['arm']=='full-gate':expected={i for i,c in enumerate(q['classes']) if attrs<=sets[c]}
            else:
                maximum=max(len(attrs&v) for v in sets.values());expected={i for i,c in enumerate(q['classes']) if len(attrs&sets[c])==maximum}
            assert set(q['retained_indices'])==expected
    return {'queries':len(qs),'score_values':score_values,'max_absolute_difference':largest,'adjacent_ties_or_near_ties':ties,'precision':80}
if __name__=='__main__':
    import sys
    print(json.dumps(check(sys.argv[1]),indent=2))
