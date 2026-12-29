"""Surface truncated titles without silently repairing any record."""
import collections, csv, re, sqlite3, json
from pathlib import Path
INPUT='file:lanes/design/raw/fast.db?mode=ro'
def words(s):
    return set(re.findall('[a-zA-Z]{4,}',s.lower()))
def scan():
    db=sqlite3.connect(INPUT,uri=True,timeout=90)
    lengths=collections.defaultdict(collections.Counter)
    vocab=collections.Counter()
    candidates=[]
    for oid,body in db.execute('select id,body from obj order by rowid'):
        d=json.loads(body)
        title=d.get('title_raw') or ''
        acc=d.get('accession_number') or ''
        group='-'.join(acc.split('-')[:2])
        lengths[group][len(title)]+=1
        if len(title)!=25:
            vocab.update(words(title))
        elif re.search('[A-Za-z]{4,}$',title):
            desc=words(' '.join(d.get(k) or '' for k in ['inscribed','description','label_text','justification']))
            candidates.append((oid,acc,group,title,desc))
    peaks={g:[sum(c.values()),c[24],c[25],c[26]] for g,c in lengths.items()
           if c[25]>=20 and c[25]>=3*(c[24]+c[26]+1)/2}
    prefixes=collections.defaultdict(set)
    for w,n in vocab.items():
        if n>=2:
            for i in range(4,len(w)): prefixes[w[:i]].add(w)
    rows=[]
    for oid,acc,g,t,desc in candidates:
        frag=re.search('[A-Za-z]+$',t)[0].lower()
        if g not in peaks or vocab[frag] or not prefixes[frag]: continue
        opts=sorted(prefixes[frag])
        rows.append((oid,acc,t,','.join(opts),','.join(sorted(desc.intersection(opts)))))
    with Path('results/clips.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['id','accession','raw_title','candidate_terms','also_in_other_fields'])
        w.writerows(sorted(rows))
    print('peaks [total,24,25,26]',peaks,'candidates',len(rows),'overlap',sum(bool(r[4]) for r in rows))
    assert any(r[0]=='18624647' for r in rows)
if __name__=='__main__':scan()
