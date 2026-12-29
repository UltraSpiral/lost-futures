"""Compare funded aims with reported outcomes. Index only titles and public narratives."""
import collections, hashlib, html, json, re, sqlite3, subprocess, sys, tarfile
from pathlib import Path
REV='eae892b6fa615e80842f6383742b3920517db4af'
URL='https://codeload.github.com/siwelwerd/NSF-Awards/tar.gz/'+REV
ARCHIVE=Path('raw/nsf.tar.gz')
DATABASE=Path('raw/award.db')
STATS=Path('results/awards.json')
def clean(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s or '')).split())
def index(db):
    ARCHIVE.parent.mkdir(exist_ok=True)
    if not ARCHIVE.exists():
        temp=ARCHIVE.with_suffix('.tmp')
        subprocess.run(['curl','-fsSL',URL,'-o',temp],check=True)
        temp.rename(ARCHIVE)
    with ARCHIVE.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    prev=json.loads(STATS.read_text()) if STATS.exists() else None
    if prev and prev['sha256']!=sha: raise ValueError('Changed archive, inspect manually')
    stats=collections.defaultdict(collections.Counter)
    dig=hashlib.sha256()
    db.execute('drop table if exists awards')
    db.execute('create table awards(id text primary key,yr text,title text,aim text,outcome text,digest text)')
    with db,tarfile.open(ARCHIVE,'r|gz') as tar:
        for m in tar:
            if not m.isfile() or not m.name.endswith('.json'): continue
            _,year,name=m.name.split('/')
            raw=tar.extractfile(m).read()
            d=json.loads(raw)
            key=str(d['awd_id'])
            if int(key)!=int(name[:-5]): raise ValueError(name)
            aim=clean(d.get('awd_abstract_narration'))
            report=clean((d.get('por') or {}).get('por_cntn'))
            stats[year].update(records=1,aim=bool(aim),report=bool(report),both=bool(aim and report))
            h=hashlib.sha256(raw)
            dig.update(h.digest())
            db.execute('insert into awards values (?,?,?,?,?,?)',(name[:-5],year,clean(d.get('awd_titl_txt')),aim,report,h.hexdigest()))
        db.execute('drop table if exists ft')
        db.execute("create virtual table ft using fts5(title,aim,outcome,content='awards')")
        db.execute("insert into ft(ft) values('rebuild')")
    summary=dict(url=URL,sha256=sha,member_digest=dig.hexdigest(),years=stats)
    if prev and prev!=summary: raise ValueError('Changed counts or data')
    STATS.write_text(json.dumps(summary,indent=2)+'\n')
    print(stats)
def query(db,q):
    yield from db.execute("""select id,yr,title,snippet(ft,-1,'[',']','...',30)
        from ft join awards a on ft.rowid=a.rowid where ft match ? order by rank,id""".replace('yr,title','yr,a.title'),(q,))
if __name__=='__main__':
    db=sqlite3.connect(DATABASE)
    if sys.argv[1]=='index': index(db)
    elif sys.argv[1]=='show':
        for k in sys.argv[2:]:
            for r in db.execute('select * from awards where id=?',(k,)):print(*r,sep='\n')
    else:
        rows=list(query(db,sys.argv[1]))
        print(len(rows))
        for r in rows[:int(sys.argv[2]) if len(sys.argv)>2 else 12]: print(*r)
