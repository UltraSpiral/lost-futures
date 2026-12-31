"""Retest the seed set after changing scoring. Store concise derived traces."""
from trace import trace
from pathlib import Path
import json
seeds=['2151454','1758627','2223197','1534668','2036470']
runs=[]
for baseline in [True,False]:
    for seed in seeds:
        g=trace(seed,baseline=baseline)
        g['query_count']=sum(len(row) for row in g.pop('queries').values())
        g['nodes']={k:{i:row[i] for i in ['sha256','year','level']} for k,row in g['nodes'].items()}
        assert len(g['nodes'])<=21 and len(g['edges'])<=20
        assert all(e['src']!=e['dst'] and e['terms'] for e in g['edges'])
        print(seed,baseline,g['query_count'],[(e['dst'],e['terms'][:2]) for e in g['edges'] if e['src']==seed],flush=True)
        runs.append(g)
for r in runs:
    immediate={e['dst'] for e in r['edges'] if e['src']==r['seed']}
    if r['seed']=='2151454':
        assert len(immediate & {'2301488','2335500','2325126'})==(0 if r['baseline'] else 3)
    if r['seed']=='1758627':
        assert '1621960' in immediate
        assert ('1745903' in immediate) != r['baseline']
Path('results/trace.json').write_text(json.dumps(runs,indent=1)+'\n')
