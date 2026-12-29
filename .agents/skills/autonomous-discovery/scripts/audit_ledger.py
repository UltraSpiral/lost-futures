"""Museum implementation of the optional JSON format. Structural checks only."""
import json
import sys
from pathlib import Path

GRADES = dict(verified=3, probable=2, possible=1, speculative=0, contradicted=0, unresolved=0)
DIRECT = {'original', 'original_image', 'original_text', 'measurement'}
READINGS = DIRECT | set('official_extract transcription ocr index snippet summary testimony unknown derived'.split())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def field(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and value.strip(), f"Missing {key} in {obj.get('id','entry')}")
    return value.strip()


def index(data, key):
    rows = data[key]
    require(isinstance(rows, list), key + ' must be a list')
    result = {field(row, 'id'):row for row in rows}
    require(len(result) == len(rows), 'Duplicate ID in '+key)
    return result


def audit(data):
    artifacts = index(data, 'artifacts')
    claims = index(data, 'claims')
    searches = index(data, 'searches')
    require(claims, 'No claims')
    for key, row in artifacts.items():
        field(row, 'locator')
        require(field(row, 'reading') in READINGS, key + ' invalid reading')
    for key, row in searches.items():
        field(row, 'scope')
        status = field(row, 'status')
        require(status in 'hit not_found partial blocked invalid not_run'.split(), key + ' invalid status')
        if status == 'not_found':
            require(all(row.get(k) is True for k in ('control_passed','coverage_verified','expected_visible')),
                    key+' unsupported negative')
    visiting, done = set(), set()

    def visit(key):
        if key in done:
            return
        require(key in claims and key not in visiting, 'Missing or cyclic dependency '+key)
        visiting.add(key)
        c = claims[key]
        grade = field(c, 'grade')
        require(grade in GRADES, key+' invalid grade')
        field(c, 'statement')
        field(c, 'rationale')
        require(isinstance(c['dependencies'], list) and isinstance(c['evidence'], list), key+' invalid lists')
        for dep in c['dependencies']:
            visit(dep)
            require(GRADES[claims[dep]['grade']] >= GRADES[grade], key+' overgraded dependency')
        groups = set()
        direct = False
        for e in c['evidence']:
            a = artifacts[field(e,'artifact_id')]
            field(e,'detail')
            role = field(e,'role')
            require(role in ['support','contradict','contextual','lead'], key+' invalid role')
            g = e.get('independence_group', a.get('independence_group'))
            if role == 'support' and isinstance(g,str) and g.strip().lower() not in ('','unknown','?','n/a'):
                groups.add(g.strip())
                direct |= a['reading'] in DIRECT
        if grade == 'verified':
            if c.get('proof_type') == 'rigorous':
                field(c, 'proof_locator')
            else:
                require(len(groups)>=2 and direct, key+' insufficient independent support')
        visiting.remove(key)
        done.add(key)

    for key in claims:
        visit(key)
    return len(done)


if __name__ == '__main__':
    if len(sys.argv)!=2:
        sys.exit('Usage: python3 scripts/audit_ledger.py ledger.json')
    try:
        print('Structural checks passed for', audit(json.loads(Path(sys.argv[1]).read_text())), 'claims')
    except (ValueError, OSError, KeyError, AttributeError, TypeError, RecursionError) as error:
        sys.exit('Invalid ledger: '+str(error))
