"""Offline guards for this checkpoint. No downloaded data needed."""
import csv, json, math, re, subprocess, sys
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text())
def tab(path,delimiter=','):
    with open(path,newline='') as f:
        return list(csv.DictReader(f,delimiter=delimiter))
def audit():
    rows=tab('ledger/claims.tsv','\t')
    rank={'verified':3,'probable':2,'possible':1,'speculative':0,'contradicted':0,'unresolved':0}
    done={}
    for r in rows:
        key=r['id']
        assert key not in done and all(r.values()) and r['grade'] in rank
        if r['depends']!='-':
            for d in r['depends'].split(','):
                assert d in done and rank[r['grade']]<=rank[done[d]]
        if r['grade']=='verified':
            assert r['chain']=='model' and Path(r['locator'].split()[0]).exists()
        done[key]=r['grade']
    docs=sum([read('results/'+n+'.json') for n in ('corpus','steam','french')],[])
    assert len({d['id'] for d in docs})==len(docs)==104
    assert all(re.fullmatch('[0-9a-f]{64}',d['sha256']) for d in docs)
    assert sum(d['bytes'] for d in docs[:90])==22951840
    stats=read('results/awards.json')['years']
    assert [sum(r[k] for r in stats.values()) for k in ['records','both']]==[125999,69941]
    cycle=read('results/cycle.json')
    assert len(cycle['scenarios'])==27 and cycle['controls']['reversed_gap_K']<0
    assert math.isclose(cycle['base']['gap_K'],10.67681921,abs_tol=.00001)
    assert all(0<r['ideal_net_fraction']<r['carnot'] for r in cycle['comparison'])
    clips=tab('results/clips.csv')
    assert len(clips)==222 and sum(bool(r['also_in_other_fields']) for r in clips)==11
    assert any(r['id']=='18624647' and 'television' in r['candidate_terms'] for r in clips)
    assert len(read('lanes/design/rail.json'))==7
    assert read('lanes/challenge/scan.json')['counts']['all']==51760
    check=read('lanes/standards/check.json')
    assert len(tab('lanes/standards/counts.csv'))==check['corpus']['documents']==9770
    assert [r['actual'] for r in check['simulation']]==[100,140,180]
    td=Path('lanes/standards')
    assert subprocess.check_output([sys.executable,td/'traffic.py'],text=True)==(td/'traffic.csv').read_text()
    for f in Path('.').glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text()):
            if not link.startswith('https://'): assert Path(link).is_file(),link
    print('PASS',len(rows),'claims, dependency order, references, snapshot and model checks')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without optimization')
    audit()
