"""Run from lanes/design. Python 3.11+, curl and sqlite3 with FTS5."""
import gzip, hashlib, json, re, sqlite3, subprocess, sys, tarfile
from pathlib import Path

RAW = Path('raw')
RAW.mkdir(exist_ok=True)
REV = '4272b8fa73697845507ff40cafeb19310218c896'
ARCHIVE = RAW/'objects.tar.gz'
DATABASE = RAW/'fast.db'
FIELDS = ('title','description','justification','label_text','gallery_text','inscribed','provenance','signed')
def fetch():
    url = f'https://codeload.github.com/cooperhewitt/collection/tar.gz/{REV}'
    if not ARCHIVE.exists():
        temp = ARCHIVE.with_suffix('.tmp')
        subprocess.run(['curl','-fsSL',url,'-o',temp],check=True)
        temp.replace(ARCHIVE)
    print('local archive SHA256',hashlib.file_digest(ARCHIVE.open('rb'),'sha256').hexdigest(),flush=True)

def index(db):
    h = hashlib.sha256()
    with db:
        db.execute('create table if not exists obj (id text primary key, sha text, body text, txt text)')
        db.execute('delete from obj')
        with gzip.open(ARCHIVE,'rb') as f, tarfile.open(fileobj=f, mode='r|') as tar:
            n = 0
            for m in tar:
                if not m.isfile() or '/objects/' not in m.name or not m.name.endswith('.json'): continue
                payload = tar.extractfile(m).read()
                d = json.loads(payload)
                oid = d['id']
                assert m.name.endswith('/'+oid+'.json')
                txt = '\n'.join(str(d.get(k) or '') for k in FIELDS)
                digest = hashlib.sha256(payload)
                h.update(digest.digest())
                db.execute('insert into obj values (?,?,?,?)',(oid,digest.hexdigest(),payload.decode('utf8'),txt))
                n += 1
                if n % 50000 == 0: print(n,flush=True)
        print(n, h.hexdigest())
        assert n==194330 and h.hexdigest()=="50f758aa7660cb597a434b6ebbef9ac1020edd0a91c4c614a79e502c9e0527df"
        assert 'Roomba' in db.execute("select txt from obj where id='18704235'").fetchone()[0]
        db.execute('drop table if exists search')
        db.execute('create virtual table search using fts5(txt, content=obj, content_rowid=rowid)')
        db.execute("insert into search(search) values ('rebuild')")

CANCEL = ('unbuilt OR unrealized OR "unexecuted" OR "never built" OR "never produced" OR "never constructed" OR "never realized" OR "never implemented" OR "never manufactured" OR "never made" OR "not built" OR "not constructed" OR "not realized" OR "not produced" OR "never went" OR "never came" OR "abandoned" OR "scrapped" OR "cancelled" OR "canceled" OR "not executed" OR "never completed"')
FUTURE = 'utopia* OR futur* OR "project for" OR propos* OR experiment* OR prototype* OR concept*'
INFRA = 'road* OR transport* OR bridge* OR tunnel* OR ship* OR flight OR airport* OR highway* OR train* OR railroad* OR rail* OR housing OR city OR cities OR canal* OR sewage OR sewer* OR water* OR electric* OR telephone* OR gas OR car OR automobile* OR communica* OR omnibus* OR bus OR machine* OR mail OR postal OR traffic OR street* OR aerial OR vertical OR skyscraper*'
def search(db,q):
    yield from db.execute("select id, json_extract(body,'$.title'), snippet(search,0,'[',']','...',22) from search join obj on search.rowid=obj.rowid where search match ? order by rank,id",(q,))
def show(db,oid):
    row = db.execute('select sha, body from obj where id=?',(oid,)).fetchone()
    d = json.loads(row[1])
    print(oid, row[0])
    for k,v in d.items():
        if v and k not in ('images','dimensions_raw','videos','exhibitions','related','woe:country'): print(k,v)
if __name__ == '__main__':
    db=sqlite3.connect(DATABASE)
    if len(sys.argv)<2 or sys.argv[1]=='index':
        fetch()
        index(db)
    elif sys.argv[1]=='show':
        for oid in sys.argv[2:]: show(db,oid)
    else:
        q={'cancel':CANCEL,'near':f'({INFRA}) AND ({FUTURE})'}.get(sys.argv[1],sys.argv[1])
        rows=list(search(db,q))
        print(len(rows))
        for oid,title,snip in rows[:int(sys.argv[2]) if len(sys.argv)>2 else len(rows)]: print(oid,title,snip.replace('\n',' '))
