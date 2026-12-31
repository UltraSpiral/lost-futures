"""Score two review batches assigned by ID with method rank withheld."""
import collections, csv, hashlib, json, math, re
from match import HERE, connect


def read_labels(filename, expected, db):
    with (HERE.parent/'labels'/filename).open() as f:
        labels=list(csv.DictReader(f,delimiter='\t'))
    assert [r['id'] for r in labels]==sorted(r['second'] for r in expected)
    for row in labels:
        s=db.execute("select outcome from awards where id=?",(row['id'],)).fetchone()[0]
        assert re.search('“(.*?)”',row['reason'])[1].lower() in s.lower(),row['id']
        assert row['label'] in {'yes','no','unclear'}
    return {r['id']:r['label'] for r in labels}


def evaluate():
    db=connect()
    with (HERE/'ranking.csv').open() as f:
        pool=[r for r in csv.DictReader(f) if r['pilot']=='0']
    first=pool[:10]
    sample=sorted(pool[10:],key=lambda r:hashlib.sha256(('museum-v1'+r['second']).encode()).digest())[:10]
    labels=read_labels('review.tsv',first+sample,db)
    unused=[r for r in pool if r['second'] not in labels]
    extra=[r for r in unused if r['cues']]
    drift=[r for r in unused if not r['cues']][:9]
    labels.update(read_labels('second.tsv',extra+drift,db))
    cue=[r for r in pool if r['cues']]
    assert all(r['cues'] for r in first)
    pivot=[]
    for r in cue:
        s=db.execute('select outcome from awards where id=?',(r['second'],)).fetchone()[0]
        if re.search(r'\bpivot(?:ed|ing|s)?\b',s.partition('Last Modified:')[0],re.I):
            pivot.append(r)
    result=dict(outside_pilot=len(pool),reviewed=len(labels))
    for group,rows in [('first',first),('sample',sample),('remaining_cues',cue[10:]),
                       ('drift',drift),('all_cues',cue),('pivot',pivot)]:
        result[group]=dict(labels=dict(collections.Counter(labels[r['second']] for r in rows)),
                           ids=[r['second'] for r in rows],with_cue=sum(bool(r['cues']) for r in rows))
    # Descriptive finite-set benchmark: uniform sampling from the 22 cue hits.
    n,k=len(cue),result['all_cues']['labels']['yes']
    size=len(first)
    result['cue_random_top10_expected_yes']=size*k/n
    result['cue_random_top10_at_least_observed_fraction']=sum(
        math.comb(k,i)*math.comb(n-k,size-i)
        for i in range(result['first']['labels']['yes'],min(k,size)+1))/math.comb(n,size)
    return result


if __name__=='__main__':
    result=evaluate()
    print(result)
    (HERE/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n')
