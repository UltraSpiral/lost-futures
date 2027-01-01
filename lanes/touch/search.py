"""Recreate the narrow abandonment sweep, prior-art checks and mechanism follow-up."""
import hashlib,json,re,sqlite3,subprocess
from gather import HERE,CACHE
from collect import read
from awards import DATABASE, query, REV, clean

LOST=re.compile(r'never (?:been )?(?:adopted|realized|carried|introduced|put into|came into)|fell into disuse|was abandoned|been abandoned|long since abandoned|have been given up|proved (?:a failure|impracticable)|again revived'.replace(' ',r'\s+'),re.I)
QUERIES=[
    '"deafblind" OR "deaf blind" OR "tactile communication"',
    '(tactile OR haptic) AND (alphabet OR fingerspelling OR "finger spelling" OR lipreading OR "lip reading")',
    'electrotactile OR "electro tactile" OR somatogram*',
    '"touch transmission" OR "Tefft Walker" OR "Dalgarno"',
    '("visual fatigue" OR "eye strain" OR "ocular strain" OR lipreading) AND (haptic OR tactile OR touch)',
]
TARGETS={
    '2112296':['physical pressure prototypes','proved slow','skin conductance','prototype these devices'],
    '1954886':['24-channel','83.5%','effective communication rate','37 to 53','aid to lipreading'],
    '1909121':['visual fatigue','HapConnect system'],
    '2212930':['fingerspelled alphabet','45 DeafBlind testers'],
    '1843966':['prosthetic socket','home trial']
}
def history():
    hits=[]
    subjects={}
    for name in ['corpus','steam','french']:
        for d in json.loads((HERE.parents[1]/'results'/(name+'.json')).read_text()):
            t=read(d)
            if d['id']=='11383':
                for n,phrase in [(2158,'whole class'),(2211,'twenty-six holes'),(2248,'was abandoned'),
                                 (2463,'speech-reading'),(2483,'TEFFT WALKER')]:
                    assert phrase in t.splitlines()[n-1]
            for m in LOST.finditer(t):
                hits.append([d['id'],t.count('\n',0,m.start())+1,' '.join(m.group().split())])
            subjects[d['id']]=t
    assert len(subjects)==104 and ['11383',2248,'was abandoned'] in hits
    terms=['tefft walker','touch transmission','dalgarno','touch alphabet']
    for d in json.loads((HERE/'books.json').read_text()):
        subjects[d['id']]=read(d)
    mentions={term:{} for term in terms}
    for i,s in subjects.items():
        for term in terms:
            for m in re.finditer(term.replace(' ',r'\s+'),s,re.I):
                mentions[term].setdefault(i,[]).append(s.count('\n',0,m.start())+1)
    return {'abandonment':hits,'prior_art':mentions}

def modern():
    db=sqlite3.connect(DATABASE.resolve().as_uri()+'?mode=ro',uri=True)
    assert db.execute('select count(*) from awards').fetchone()[0]==125999
    matches={q:[r[0] for r in query(db,q)] for q in QUERIES}
    assert set(TARGETS)<=set().union(*matches.values())
    evidence={}
    CACHE.mkdir(exist_ok=True,parents=True)
    for k,terms in TARGETS.items():
        year,digest,out=db.execute('select yr,digest,outcome from awards where id=?',(k,)).fetchone()
        path=CACHE/(k+'.json')
        if not path.exists():
            url=f'https://raw.githubusercontent.com/siwelwerd/NSF-Awards/{REV}/{year}/{k}.json'
            subprocess.run(['curl','-fsSL',url,'-o',path],check=True)
        b=path.read_bytes()
        assert hashlib.sha256(b).hexdigest()==digest
        assert clean(json.loads(b)['por']['por_cntn'])==out
        evidence[k]=dict(year=year,sha256=digest,offsets={s:out.index(s) for s in terms})
    return dict(matches=matches,evidence=evidence)

if __name__=='__main__':
    print(json.dumps({**history(),**modern()},indent=2))
