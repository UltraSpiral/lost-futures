"""Run at repository root. By default use only derived pair counts, with --full re-read all sources."""
import collections
import json
import subprocess
import sys
from measure import HERE, body, geometry, pairs, score
from boundaries import examples
sys.path.insert(0,str(HERE.parent/"touch_review"))
from check import review

def load(file):
    return json.loads((HERE/file).read_text())

def counts():
    books=load('books.json')
    groups={'primer':collections.Counter(),'pooled':collections.Counter()}
    for book in books:
        if book['id']=='14642':
            group='primer'
        elif book['id'] in load('geometry.json')['readers']:
            group='pooled'
        else:
            continue
        groups[group].update(pairs(body(book))[0])
    return groups

def offline():
    examples()
    d=geometry()
    base=load('geometry.json')
    assert sum(r['mapped'] for r in base['readers'].values())==base['pooled']['mapped']==1254456
    assert all(r['change_pct']<0 for r in base['readers'].values())
    for group,c in load('pairs.json').items():
        recomputed=score(c,d,False)
        for k,v in recomputed.items():
            assert base[group][k]==v
        match=review(collections.Counter(c),base[group])
        assert match==load('../touch_review/results.json')[group]
        challenge=load('challenge.json')[group]
        assert challenge['observed']==recomputed['observed_px']
        assert challenge['bound_px_at_3px'] < recomputed['null_px']-recomputed['observed_px']
    limits=load('boundaries.json')
    assert sum(r['types'] for r in limits.values())==186
    assert sum(len(r['repeated']) for r in limits.values())==16
    assert limits['14880']['repeated']['TIMESHE']=={'TIMES HE':3,'TIME SHE':2}
    scan=load('search.json')
    assert len(scan['abandonment'])==61 and ['11383',2807,'was abandoned'] in scan['abandonment']
    assert [len(v) for v in scan['matches'].values()]==[24,7,7,3,3]
    print('PASS touch geometry, frequency swaps, boundary examples and search snapshots')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without optimization')
    if sys.argv[1:]==['--full']:
        subprocess.run([sys.executable,HERE/'gather.py'],check=True)
        assert counts()==load('pairs.json')
        for script,output in [('measure','geometry'),('challenge','challenge'),('boundaries','boundaries'),
                              ('search','search'),('../touch_review/check','../touch_review/results')]:
            assert json.loads(subprocess.check_output([sys.executable,HERE/(script+'.py')]))==load(output+'.json'),script
            print('PASS',script,flush=True)
    offline()
