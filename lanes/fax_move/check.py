"""Offline comparison of institutional contact notices. No contact data exported."""
import csv, hashlib, json, re, urllib.request
from pathlib import Path
from email.utils import parsedate_to_datetime
from datetime import date

HERE=Path(__file__).resolve().parent
SOURCES=json.loads((HERE/'sources.json').read_text())
def read(name):
    d=SOURCES[name]
    p=HERE/'raw'/name
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(d['url'],timeout=40) as r: b=r.read()
        if hashlib.sha256(b).hexdigest()!=d['sha256']:raise ValueError(name)
        p.write_bytes(b)
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=d['sha256']:raise ValueError(name)
    return b.decode('latin-1').split('\n')

def gate(line):
    m=re.search(r'remote-printer\.EFF@([\d.]+)\.tpc\.int',line)
    parts=m[1].split('.')
    assert len(parts)==11 and all(len(x)==1 for x in parts)
    return ''.join(parts[::-1])

def fax(line):
    assert '(fax)' in line
    return ''.join(re.findall('[0-9]',line))

def check():
    move=read('effector.c70')
    old,new=fax(move[362]),fax(move[367])
    assert old!=new and gate(move[371])==old and old[::-1]!=old
    assert new==''.join(re.findall('[0-9]',move[36]))
    jan=read('cos.a71')
    assert fax(jan[88])==new==gate(jan[92]) and new!=new[::-1]
    assert '23 Jan 1995' in jan[3]
    rows=[]
    for name in SOURCES:
        if not name.endswith(('1994','1995')):continue
        lines=read(name)
        for j,line in enumerate(lines):
            if 'Internet fax gate: remote-printer.EFF@' not in line: continue
            def previous(prefix): return next(i for i in range(j-1,-1,-1) if lines[i].startswith(prefix))
            a=previous('Subject:')
            b=previous('Date:')
            u=previous('Updated:')
            assert a<b<u<j
            published=parsedate_to_datetime(lines[b][5:].strip()).date()
            assert gate(line)==fax(lines[j-3])==old
            key='outposts' if 'ONLINE OUTPOSTS' in lines[a] else 'activism'
            assert key=='outposts' or 'Online Activism' in lines[a]
            rows.append([name,key,b+1,published.isoformat(),u+1,lines[u][8:].strip(),j+1,'pre-move'])
    assert len(rows)==12
    assert sum(r[3]>'1994-12-17' for r in rows)==8
    assert (date.fromisoformat(max(r[3] for r in rows))-date(1994,12,17)).days==95
    with (HERE/'notices.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('file guide posted_line posted revision_line revision gateway_line match'.split())
        w.writerows(sorted(rows,key=lambda r:(r[3],r[1])))

if __name__=='__main__':check()
