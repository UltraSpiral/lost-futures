"""Offline tests of the portable validator against the skill's own example."""
import json
import runpy
from pathlib import Path

base=Path('.agents/skills/autonomous-discovery')
audit=runpy.run_path(str(base/'scripts/audit_ledger.py'))['audit']
example=(base/'references/ledger-format.md').read_text().split('```json')[1].split('```')[0]
assert audit(json.loads(example))==1
for case in ('reprint','cycle','no_control','missing','no_direct','overgrade'):
    d=json.loads(example)
    c=d['claims'][0]
    if case=='reprint': d['artifacts'][1]['independence_group']='measurement-42'
    if case=='cycle': c['dependencies']=['c1']
    if case=='no_control': d['searches'][0]['control_passed']=False
    if case=='missing': c['evidence'][0]['artifact_id']='absent'
    if case=='no_direct':
        for a in d['artifacts']: a['reading']='summary'
    if case=='overgrade':
        d['claims'].append(dict(c,id='c2',grade='possible'))
        c['dependencies']=['c2']
    try: audit(d)
    except (KeyError,ValueError): continue
    raise AssertionError(case)
print('PASS example and 6 malformed ledgers')
