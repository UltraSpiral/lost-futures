"""Second exploratory search. Save only IDs, source hashes and comparison metadata."""
import hashlib,json,sqlite3,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[2]
db=sqlite3.connect((root/'raw/award.db').as_uri()+'?mode=ro',uri=True)
rev=json.loads((root/'results/awards.json').read_text())['url'].split('/')[-1]
queries={
 'setbacks':'outcome:("stalled" OR "shelved" OR "not commercially viable" OR "discontinued" OR "not to pursue" OR "halted" OR "not to commercialize" OR "no longer pursuing" OR "ceased operations" OR "terminated") AND (title:(SBIR OR STTR OR "I Corps") OR aim:(prototype OR pilot))',
 'membranes':'"liquid desiccant" AND (membrane* OR fiber* OR fibre*)',
 'broad':'"Liebold" OR "zephyr innovations" OR "liquid desiccant"'
}
hits={k:[r[0] for r in db.execute('select id from ft join awards a on a.rowid=ft.rowid where ft match ? order by id',(q,))] for k,q in queries.items()}
assert len(hits['setbacks'])==50 and {'1534668','2151454','1549602'}<=set(hits['setbacks'])
assert set(hits['membranes'])=={'2151454','2335500','2301488'}
assert set(hits['broad'])-set(hits['membranes'])=={'2325126'}
cache=root/'raw/cooling'
cache.mkdir(exist_ok=True)
meta={}
groups=[]
for k in hits['broad']:
    yr,digest=db.execute('select yr,digest from awards where id=?',(k,)).fetchone()
    path=f'{yr}/{k}.json'
    file=cache/(k+'.json')
    if not file.exists():
        url=f'https://raw.githubusercontent.com/siwelwerd/NSF-Awards/{rev}/{path}'
        with urllib.request.urlopen(url,timeout=30) as r: payload=r.read()
        assert hashlib.sha256(payload).hexdigest()==digest
        file.write_bytes(payload)
    b=file.read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    d=json.loads(b)
    meta[k]=dict(path=path,sha256=digest,institution=d['inst']['inst_name'],effective=d['awd_eff_date'])
    if k in ('2151454','2335500'):
        groups.append({p['nsf_id'] for p in d['pi'] if p.get('nsf_id')})
out=dict(revision=rev,queries=queries,hits=hits,records=meta,listed_id_counts=list(map(len,groups)),
         shared_listed_ids=len(groups[0]&groups[1]))
Path(__file__).with_name('search.json').write_text(json.dumps(out,indent=2)+'\n')
print(meta,out['listed_id_counts'],out['shared_listed_ids'])
