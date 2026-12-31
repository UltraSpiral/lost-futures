"""Compare character offsets in NSF's cleaned text, pin a second export and regress queries."""
from pathlib import Path
import hashlib, json, sqlite3, urllib.request, xml.etree.ElementTree as ET
here = Path(__file__).resolve().parent
root = here.parents[1]
db = sqlite3.connect((root/'raw/award.db').as_uri()+'?mode=ro',uri=True)
queries = [
    'FiberTRAX OR DuctTRAX OR TRAXyL OR TRAXtor',
    '(pavement OR asphalt OR "road surface") AND ("optical fiber" OR "fiber optic" OR "fiber optics")',
    '(paving OR pavement OR asphalt OR street* OR trench* OR buried) AND ("internet access" OR "last mile" OR broadband OR "optical cable" OR "telecom infrastructure")'
]
for q in queries:
    ids = sorted(a[0] for a in db.execute('select id from ft join awards a on a.rowid=ft.rowid where ft match ?', (q,)))
    print(q,len(ids),*ids)
    assert {'1819964','2025972'}<=set(ids)
    if q!=queries[-1]: assert len(ids)==2
    else: assert {'1843462','2311803'}<=set(ids)
anchors={
    '1819964':('protective coatings','3/16','survived all tests'),
    '2025972':('without cutting into the surface','fingernail','DuctTRAX','65,000'),
    '1843462':('cost of trenching','two-hundred test nodes')
}
nsf='https://raw.githubusercontent.com/siwelwerd/NSF-Awards/eae892b6fa615e80842f6383742b3920517db4af/'
xml='https://raw.githubusercontent.com/eduardomtz20171/GlobantChallenge/1a95e928e989ca0174242163760821bee2c7c05b/data/raw/2025972.xml'
def fetch(url,name,sha):
    path=here/'raw'/name
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with urllib.request.urlopen(url,timeout=20) as response:
            b=response.read()
        if hashlib.sha256(b).hexdigest()!=sha: raise ValueError(name)
        path.write_bytes(b)
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=sha: raise ValueError(name)
    return data
x=ET.fromstring(fetch(xml,'older.xml','b4c78ebaded7966e0182056fbaa0f0ba3e72057a98ff1ecf29b250ddc62e8c43'))
for k,terms in anchors.items():
    yr,aim,report,sha=db.execute("SELECT yr,aim,outcome,digest FROM awards WHERE id=?",(k,)).fetchone()
    d=json.loads(fetch(nsf+yr+'/'+k+'.json',k+'.json',sha))
    if k!='1843462':assert d['inst']['inst_name']=='TRAXyL, Inc.'
    assert terms[0] in aim and all(t in report for t in terms[1:])
    if k=='2025972':
        assert x.find('.//AbstractNarration').text.replace('<br/>',' ').split()==aim.split()
        assert all(t in x.find('.//DRECONTENT').text for t in terms[1:])
    print(k,yr,sha,aim.index(terms[0]),[report.index(t) for t in terms[1:]])
