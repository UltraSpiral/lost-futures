"""Check lineage examples and anchors in pinned public texts. No calls, mail or DNS."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
from find import rfcs

LDAP = 'aabe2f244457f2ae67c91a51333afa3ffd897bb6'
ROOT = Path(__file__).parent
PINS = {
    'README': '11d9306f9e8fdd57bc243cbf5f13d612af2770824ae51666a9790c196fd711f5',
    'faxtotpc.c': '43b5df4506a38dc38cd0ad24f8aeb5bb8cedbc1753e154533076db3d32aae092',
    'main.c': '40c28c88f5b747543fb7c60d83fc1e89c0f664a263a62777afcc2d4e46322f35',
}
ANCHORS = {
    '1486': (521, 'prototype implementation'),
    '9121': (159, 'IANA has removed'),
    '1528': (96, 'reversing the telephone number'),
    '1529': (123, 'one-third'),
    '1530': (219, 'publish a determination'),
    '2116': (6041, 'fax500'),
    '2916': (88, 'e164.arpa'),
    '4237': (581, 'TPC.INT'),
    '6950': (364, 'borrowed'),
    'README': (72, 'not yet complete'),
    'faxtotpc.c': (218, 'remote-printer'),
    'main.c': (556, 'faxtotpc'),
}

def software():
    for name, expected in PINS.items():
        path = ROOT/'raw'/'fax'/name
        if not path.exists():
            path.parent.mkdir(exist_ok=True,parents=True)
            url=f'https://raw.githubusercontent.com/openldap/openldap/{LDAP}/clients/fax500/{name}'
            buf=subprocess.check_output(['curl','-fsSL',url])
            if hashlib.sha256(buf).hexdigest()!=expected:
                raise ValueError(name)
            path.write_bytes(buf)
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError(name)
        yield name, data.decode('ascii')

def run():
    records={}
    cases={}
    scanned=0
    for key, text in rfcs():
        scanned+=1
        if key in ANCHORS:
            records[key]=text
        body=' '.join(text.lower().split())
        if 'tpc.int' in body or 'remote printing' in body:
            cases[int(key)]=[x for x in ('community library model', 'neighborhood grocery model',
                'local newspaper model', 'paid advertisement','marketing purposes','arbitration and conciliation') if x in body]
    assert scanned==9770 and 1529 in cases and cases[1529] and 1530 in cases
    records.update(software())
    for key,(line,anchor) in ANCHORS.items():
        assert anchor in records[key].split('\n')[line-1], key
    checked={}
    for key,start,end,suffix in [('1528',77,88,'tpc.int'),('2916',75,88,'e164.arpa'),
                                 ('6950',368,369,'tpc.int'),('README',56,57,'tpc.int')]:
        lines=records[key].split('\n')
        raw=re.search(r'\+[\d -]+',lines[start-1])[0]
        digits=re.sub(r'\D','',raw)
        expected='.'.join(digits[::-1])+'.'+suffix
        forward='.'.join(digits)+'.'+suffix
        assert expected in lines[end-1]
        assert forward not in lines[end-1]
        checked[key]=dict(lines=[start,end],labels=len(digits),suffix=suffix)
    return dict(scanned=scanned, mentions=cases, examples=checked,pins=PINS,revision=LDAP,anchors=ANCHORS)

if __name__=='__main__':
    print(json.dumps(run(),sort_keys=True,indent=2))
