"""Rebuild an exploratory awardee/procurement join. No contractor contact data printed."""
import collections, csv, hashlib, io, json, re, sqlite3, urllib.request
from datetime import datetime
from pathlib import Path

raw = Path(__file__).resolve().parents[2]/'raw'
cache = raw/'road'
cache.mkdir(exist_ok=True)

def get(name, locator, digest):
    path = cache/name
    if not path.exists():
        with urllib.request.urlopen('https://raw.githubusercontent.com/'+locator, timeout=45) as response:
            data = response.read()
        assert hashlib.sha256(data).hexdigest() == digest
        path.write_bytes(data)
    b = path.read_bytes()
    assert hashlib.sha256(b).hexdigest() == digest
    return b.decode('utf-8')

def rows(*args):
    return list(csv.DictReader(io.StringIO(get(*args), newline='')))

def key(name):
    return re.sub('[^A-Z0-9]', '', name.upper())

act = rows('daily.csv', 'kennedysessions/DHS-contractors-/430da2eeba5343e2ecab8076936f99b09a82eba4/Documented%20DHS%20Contractors/data/DHS%20Daily%20scrap%20_%20Documented.csv',
           '9919f961bc478230542e89461ea953d812c8f4d5a83f2a5bc02d62b28a969d34')
agg = rows('cbp.csv', 'earth418/immigration-border-misc/330a056b7d177c1c59359eabbc89fd78e3de8344/data/unused/treemap%20-%20cbp.csv',
           '756cd296aa7ef9c466fb2d1007a75f799f2647b68c1dd920c1227ac31498ddf8')
cbp = [r for r in act if r['Contracting Agency']=='U.S. CUSTOMS AND BORDER PROTECTION']
assert (len(act),len(agg),len(cbp)) == (3876,1430,645)
signed = [datetime.strptime(r['Date Signed'],'%m/%d/%Y') for r in cbp]
assert (min(signed),max(signed)) == (datetime(2025,6,11),datetime(2025,11,8))
awards = collections.defaultdict(set)
names = {r['name'] for r in agg}
for r in cbp:
    if r['Contractor'] in names:
        awards[r['Contractor']].add(r['Award Number'])
assert (len(awards),sum(len(a)>1 for a in awards.values())) == (156,49)
meta = json.loads((raw/'phase-meta.json').read_text())
both = {key(n) for n in names} & {key(r['Contractor']) for r in cbp}
hits = {k:key(v['org']) for k,v in meta.items() if key(v['org']) in both}
assert len(meta)==4497 and set(hits)=={'1747275','1951273','1819964','2025972','2136427'}
print('Name candidates only',hits)
db = sqlite3.connect((raw/'award.db').as_uri()+'?mode=ro',uri=True)
for k in ['2025972','1951273']:
    y,h,out = db.execute('select yr,digest,outcome from awards where id=?',(k,)).fetchone()
    d = json.loads(get(k+'.json', f'siwelwerd/NSF-Awards/eae892b6fa615e80842f6383742b3920517db4af/{y}/{k}.json',h))
    assert h==meta[k]['digest'] and hits[k]==key(d['inst']['inst_name'])
    if k=='2025972':
        partner, = [r for r in agg if key(r['name'])==hits[k]]
        assert all(partner[a]==d['inst'][b] for a,b in [('name','org_lgl_bus_name'),('address','inst_street_address'),('zip4','inst_zip_code')])
        assert partner['total_obligated_amount']=='2960700'
        assert 'Fiber to the Home Project in Arkansas' in out
    else:
        assert all(x in out for x in ['24 GHz','60 GHz',"ThruWave's benchtop system"])
    action, = [r for r in cbp if key(r['Contractor'])==hits[k]]
    print(k,action['Award Number'],action['Modification Number'],action['Date Signed'],action['Description'])
    if k=='2025972':
        assert action['Award Number']=='70B03C24D00000026' and action['Contract Value']=='$9,900,000.00'
        assert action['Action Obligation']=='$0.00' and 'REVISE LOCATIONS' in action['Description']
    else:
        assert action['Award Number']=='70B06C23C00000165'
        assert 'EXISTING THRUWAVE BENCHTOP SYSTEMS' in action['Description']
all_dhs = {key(r['Contractor']) for r in act if r['Contractor'] not in {'N/A',''}}
more = {k:key(v['org']) for k,v in meta.items() if key(v['org']) in all_dhs-both}
print('Additional names using daily file alone',len(more),len(set(more.values())),more)
for r in act:
    if key(r['Contractor']) in set(more.values()):
        print(r['Contracting Agency'],r['Contractor'],r['Award Number'],r['Description'][:90])
assert not more
