"""Build phase-pair candidates. Read metadata from the original bytes, not inferred years."""
import collections, hashlib, json, re, sqlite3, tarfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/'raw'
PATTERN=re.compile(r'^(SBIR|STTR)\s+Phase\s+(I{1,2})\b\s*[:\-]?\s*(.*)$',re.I)
def connect():
    return sqlite3.connect((RAW/'award.db').as_uri()+'?mode=ro',uri=True)

def norm(s):
    return ' '.join(re.findall('[a-z0-9]+',s.lower()))

def supplement(ids):
    cache=RAW/'phase-meta.json'
    if cache.exists():
        data=json.loads(cache.read_text())
        if set(data)==set(ids) and all(ids[k]==v['digest'] for k,v in data.items()):return data
    src=RAW/'nsf.tar.gz'
    with src.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads((ROOT/'results/awards.json').read_text())['sha256']
    data={}
    with tarfile.open(src,'r|gz') as tar:
        for m in tar:
            k=Path(m.name).stem
            if k not in ids:continue
            b=tar.extractfile(m).read()
            assert hashlib.sha256(b).hexdigest()==ids[k]
            d=json.loads(b)
            data[k]=dict(org=d['inst']['inst_name'],start=d['awd_eff_date'],digest=ids[k])
    assert set(data)==set(ids)
    cache.write_text(json.dumps(data))
    return data

def match():
    db=connect()
    by_title=collections.defaultdict(list)
    ids={}
    for k,t,h,o in db.execute('select id,title,digest,length(outcome) from awards order by id'):
        if m:=PATTERN.fullmatch(t):
            by_title[norm(m[3])].append((m[2].upper(),k,m[1].upper(),o))
            ids[k]=h
    data=supplement(ids)
    pairs=[]
    counts=collections.Counter(titles=len(by_title),records=len(ids))
    for title,rows in by_title.items():
        if len(rows)!=2 or len({r[0] for r in rows})!=2: continue
        (_,k1,p1,o1),(_,k2,p2,o2)=sorted(rows)
        a,b=data[k1],data[k2]
        checks=dict(both=bool(o1 and o2),same_program=p1==p2,
                    same_name=bool(norm(a['org'])) and norm(a['org'])==norm(b['org']),
                    ordered=bool(a['start'] and b['start']) and a['start']<b['start'])
        counts.update({'pairs':1,**checks,'eligible':all(checks.values())})
        pairs.append(dict(first=k1,second=k2,**checks))
    print(dict(counts))
    (HERE/'pairs.json').write_text(json.dumps(dict(counts=counts,pairs=pairs),indent=1)+'\n')

if __name__=='__main__': match()
