"""Rerun after mine.py index. All outputs are derived metadata, no images."""
import csv
import hashlib
import json
import re
import sqlite3
import subprocess
import tarfile
from mine import RAW, DATABASE, REV, CANCEL, INFRA, FUTURE, search

MOMA_REV = 'b33e88acf404174d7749c1a1947525681becdeae'
MOMA_HASH = 'fa2aeabc48644f6a0afb3efd1b2e2be93691d80936dc505ed77bec1c87007f34'
MOMA = RAW/'moma.csv'

def fetch_moma():
    archive = RAW/'moma.tar.gz'
    if not MOMA.exists():
        if not archive.exists():
            url = f'https://codeload.github.com/MuseumofModernArt/collection/tar.gz/{MOMA_REV}'
            tmp = archive.with_suffix('.tmp')
            subprocess.run(['curl','-fsSL',url,'-o',tmp],check=True)
            tmp.replace(archive)
        with tarfile.open(archive, 'r:gz') as t:
            data = t.extractfile(f'collection-{MOMA_REV}/Artworks.csv').read()
            assert hashlib.sha256(data).hexdigest() == MOMA_HASH
            MOMA.write_bytes(data)
    with MOMA.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == MOMA_HASH

def tv(source, oid, title, date, medium, w, h, d):
    assert min(w,h,d)>0
    return dict(source=source,id=oid,title=title,date=date,medium=medium,width_cm=w,
                height_cm=h,depth_cm=d,depth_over_width=round(d/w,4))

def summarize(db):
    records = {}
    def get(oid):
        sha,b = db.execute('select sha,body from obj where id=?',(oid,)).fetchone()
        path = '/'.join(re.findall('.{1,3}',oid))
        records[oid] = dict(sha256=sha,url=f'https://github.com/cooperhewitt/collection/blob/{REV}/objects/{path}/{oid}.json')
        return json.loads(b)

    searches = dict(cancel=CANCEL, broad=f'({INFRA}) AND ({FUTURE})',
                    technical='utopia* OR skyway OR transport* OR telepresence OR monorail OR airship* OR commute* OR pneumatic OR zeppelin OR hovercraft OR "mail delivery" OR "shared public" OR "new way of" OR "not put into"',
                    rail='monorail OR "mono rail" OR "Mac Arthur" OR "MacArthur" OR MacAr OR Islip',
                    heater='Moggridge AND heater', predicta='Predicta', fuller='"ten deck"',
                    injection='"injection molded" OR "injection moulded"',
                    molded='televis* AND (mold* OR mould*)',
                    precise='television* AND (mold* OR mould*)',
                    tv='television* OR tv OR CRT OR "cathode ray"')
    hits = {name:[oid for oid,_,_ in search(db,q)] for name,q in searches.items()}
    assert '18794729' in hits['cancel'] and '18715437' not in hits['cancel']
    assert {'18715437','18794729','51589573'} <= set(hits['predicta'])
    assert {'18636587','18636589'} <= set(hits['fuller'])
    assert 'Roomba' in get('18704235')['title']
    for k in ['heater','predicta','fuller','injection','rail','molded']:
        for oid in hits[k]: get(oid)
    with (RAW/'hits.json').open('w') as f: json.dump(dict(queries=searches,ids=hits),f,indent=2)
    print('CH records, null description, null justification:',db.execute(
        "select count(*),sum(json_extract(body,'$.description') is null),sum(json_extract(body,'$.justification') is null) from obj").fetchone())
    print('CH hits:', {k:len(v) for k,v in hits.items()})
    assert set(hits['molded'])=={'18624647','18794729'}
    assert hits['precise']==['18794729']
    assert '18624647' not in hits['tv']
    title_lengths={}
    for oid,title in db.execute("select id,json_extract(body,'$.title_raw') from obj where json_extract(body,'$.accession_number') like '1988-101-%'"):
        n=len(title or '')
        title_lengths[n]=title_lengths.get(n,0)+1
    print('1988-101-* rows',sum(title_lengths.values()),'length 24/25/26', [title_lengths[n] for n in (24,25,26)])
    for oid in ['18624649','18624651','18624655','18624555','18624557']:
        get(oid)
    hoyt=get('18624647')
    assert 'MOLDED T.V. HOUSINGS' in hoyt['inscribed']
    print('Molded records',hits['molded'],'vs literal stem',hits['precise'])
    rail=[]
    for oid in sorted(hits['rail']):
        d=get(oid)
        if 'monorail' not in d['title'].lower(): continue
        roles = [(p['role_name'],p['person_name']) for p in d['participants']]
        rail.append(dict(id=oid,accession=d['accession_number'],title=d['title'],signed=d.get('signed'),
                         attribution=roles,medium=d['medium'],dimensions=d['dimensions']))
    print('Rail titles',len(rail),'found by cancel / broad / technical',
          [sum(r['id'] in hits[k] for r in rail) for k in ['cancel','broad','technical']])
    assert [r['accession'] for r in rail]==[f'1988-101-{n}' for n in range(1508,1515)]
    assert 'Sideboard' in get('18624521')['title']  # adjacent object ID isn't relevant
    tvs=[]
    for oid, in db.execute("select id from obj where lower(json_extract(body,'$.type')) like '%television%' order by id"):
        d = get(oid)
        raw = d.get('dimensions_raw') or {}
        if not all(k in raw for k in ('width','height','depth')):
            print('excluded incomplete dimensions',oid,d['title']);continue
        assert all(raw[k][1]=='centimeters' for k in ('width','height','depth'))
        tvs.append(tv('CH',oid,d['title'],d.get('date'),d['medium'],*[float(raw[k][0]) for k in ('width','height','depth')]))
    counts = dict(rows=0,empty_title=0,airport=0,dymaxion=0,monorail=0,predicta=0,ten_deck=0)
    with MOMA.open(encoding='utf-8-sig',newline='') as f:
        for d in csv.DictReader(f):
            t=d['Title']
            counts['rows']+=1
            counts['empty_title']+=int(not t)
            for key,pat in [('airport',r'airport'),('dymaxion',r'dymaxion'),('monorail',r'mono[ -]?rail|mac[ ]?arthur airport|islip'),('predicta',r'\bpredicta\b|\bphilco\b'),('ten_deck',r'\b(ten|10)[ -]?deck')]:
                if re.search(pat,t,re.I):
                    counts[key]+=1
                    if key!='airport':print(key,d['ObjectID'],t)
            if d['Classification']!='Design' or not re.search(r'\b(television|tv|CRT|Predicta|videosphere|wegavision|Philco)\b',t,re.I):continue
            cols = ['Width (cm)','Height (cm)','Depth (cm)']
            if not all(d[k] and float(d[k])>0 for k in cols):
                print('excluded incomplete dimensions',d['ObjectID'],t);continue
            tvs.append(tv('MoMA',d['ObjectID'],t,d['Date'],d['Medium'],*[float(d[k]) for k in cols]))
    print('MoMA',counts)
    assert {'3941','4112','51589573','18715437','18796291'} <= {t['id'] for t in tvs}
    with open('televisions.csv','w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=tvs[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(tvs)
    for name,data in [('rail',rail),('locators',records)]:
        with open(name+'.json','w') as f:
            print(json.dumps(data,indent=2,ensure_ascii=False,sort_keys=True),file=f)
if __name__=='__main__':
    fetch_moma()
    summarize(sqlite3.connect(DATABASE))
