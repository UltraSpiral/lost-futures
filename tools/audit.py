"""Offline guards for this checkpoint. No downloaded data needed."""
import ast, csv, json, math, re, subprocess, sys
from collections import Counter
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text())
def tab(path,delimiter=','):
    with open(path,newline='') as f:
        return list(csv.DictReader(f,delimiter=delimiter))
def latest():
    heat=read('lanes/sun/heat.json')
    assert heat==json.loads(subprocess.check_output([sys.executable,'lanes/sun/sun.py']))
    assert math.isclose(heat['energy_ratio_20C'],1+2257/(80*4.18),abs_tol=.00001)
    notices=tab('lanes/fax_move/notices.csv')
    assert len(notices)==12 and sum(r['posted']>'1994-12-17' for r in notices)==8
    assert {r['revision'] for r in notices if r['posted']=='1995-03-22'}=={'10/14/94','10/25/94'}
    assert len(read('lanes/public_services/checks.json')['examples'])==4
    membrane=read('lanes/membranes/results.json')
    assert len(membrane['rows'])==15 and sum('sec' in r for r in membrane['rows'])==11
    assert (membrane['passes_with_actual_units'],membrane['passes_treating_header_as_literal'])==(0,11)
    hourly=tab('lanes/weather/hours.csv')
    assert len(hourly)==28*27
    matched={}
    for r in hourly:
        assert 0<=int(r['simultaneous'])<=min(int(r['hot']),int(r['favorable']))<=8760
        if r['activity']=='0.75' and r['hot_C']=='27':
            matched[r['station'],r['edition'],r['delta_K']]=int(r['simultaneous'])
    assert len(matched)==84
    assert [matched['722020','TMY3',delta] for delta in ('-5','0')]==[317,2139]
    for r in tab('lanes/weather/check.csv'):
        assert int(r['eos_RH'])==int(r['estimated_RH'])==matched[r['station'],r['edition'],r['delta_K']]
    assert len(tab('lanes/turns/ranking.csv'))==316
    sample=read('lanes/turns/evaluation.json')
    labels=tab('lanes/labels/review.tsv','\t')+tab('lanes/labels/second.tsv','\t')
    by_id={r['id']:r['label'] for r in labels}
    assert len(by_id)==len(labels)==sample['reviewed']==40
    for group in ['first','sample','drift','all_cues','remaining_cues','pivot']:
        ids=sample[group]['ids']
        assert Counter(by_id[k] for k in ids)==sample[group]['labels']
    assert len(sample['all_cues']['ids'])==22 and sample['all_cues']['labels']['yes']==7
    near=tab('lanes/turns/near.csv')
    assert len(near)==915
    assert any(r['first']=='1745903' and r['second']=='1926881' and .05<=float(r['similarity'])<.1 for r in near)
    rates=read('lanes/led/results.json')['rate_85M_h']
    for r in rates:
        assert math.isclose(r['seconds_FHD'],3600*1920*1080*r['dies_per_pixel']/85e6)
    graphs=read('results/trace.json')
    assert len(graphs)==10
    for g in graphs:
        assert all(e['src'] in g['nodes'] and e['dst'] in g['nodes'] for e in g['edges'])
        if g['seed']=='2151454':
            hits={e['dst'] for e in g['edges'] if e['src']==g['seed']}
            assert len(hits & {'2335500','2301488','2325126'})==(0 if g['baseline'] else 3)


def audit():
    subprocess.run([sys.executable,"lanes/touch/replay.py"],check=True)
    latest()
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
            proof,*entry=r['locator'].split()
            assert proof.endswith('.py') and Path(proof).is_file() and r['chain']
            if entry:
                functions={n.name for n in ast.parse(Path(proof).read_text()).body if isinstance(n,ast.FunctionDef)}
                assert entry[0] in functions, (key,entry)
        if r['locator'].startswith('lanes/'):
            assert Path(r['locator'].split()[0]).is_file()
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
    for f in [*Path('.').glob('*.md'),*Path('lanes').glob('*/*.md')]:
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text()):
            if not link.startswith('https://'): assert (f.parent/link.split('#')[0]).exists(),(f,link)
    print('PASS',len(rows),'claims, dependency order, references, snapshot and model checks')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without optimization')
    audit()
