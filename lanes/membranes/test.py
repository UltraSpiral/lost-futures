"""Independent cross-check, no solver or third-party packages. See report.md."""
import csv
import hashlib
import json
from math import isclose, isfinite
from pathlib import Path
import sqlite3
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = HERE / 'raw'
REV = 'dabc1edbc93115f7aa901a7fea27bcefb65c4894'
FLOWSHEET = 'watertap/flowsheets/lsrro/'
BASE = FLOWSHEET + 'tests/paper_analysis_baselines/10_nodes_A_5LMHbar_optimize_Bmax_nomax_'
URL = f'https://raw.githubusercontent.com/watertap-org/watertap/{REV}/'
DIGESTS = {
    'docs/technical_reference/flowsheets/lsrro.rst': '3efdb655d69f1648966a2aaf0648d45ce68a0e06f7e2fc5432632d5b78516bf3',
    FLOWSHEET + 'lsrro.py': '77c9b929f54ab873ddde88d9f57a581ed7b28b9ff3e7aa7016a8a7f4bc2eab0f',
    FLOWSHEET + 'tests/test_lssro_paper_analysis.py': '489996d678854d9f0aedb082afd46413a9dc3a862b681c6d5f63837be2f89286',
    BASE + '125gL_35.0pct.csv': '07c3aa52deeaa062239aebc14974d5f7712c3870e3cf5127cd17ebdff0f978c5',
    BASE + '35gL_70.0pct.csv': '396d3e1d285724d9b30563f0fe45da1864048e9ba5126828893131596c92335c',
    BASE + '70gL_55.00000000000001pct.csv': 'e1c2633e7477da5a66d6258adce7f7ff7f70abc74e8380d0b8d4748141fb860d'
}

def fetch(path):
    local = CACHE / Path(path).name
    if not local.exists():
        CACHE.mkdir(exist_ok=True)
        with urllib.request.urlopen(URL + path, timeout=30) as r:
            raw = r.read()
        if hashlib.sha256(raw).hexdigest() != DIGESTS[path]:
            raise ValueError(path)
        local.write_bytes(raw)
    raw = local.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[path]:
        raise ValueError(path)
    return raw.decode('utf8')

def salt_loss(x, water=1000):
    if not 0 <= x < 1:
        raise ValueError('permeate salt mass fraction out of range')
    return water * x / (1 - x)

def threshold(max_loss, water=1000):
    return max_loss / (water + max_loss)

def compare():
    assert salt_loss(0) == 0 and salt_loss(0.5) == 1000
    assert isclose(salt_loss(threshold(0.5)), 0.5)
    docs = {name: fetch(name) for name in DIGESTS}
    rows = []
    for path, text in docs.items():
        if not path.endswith('.csv'):
            continue
        for line, r in enumerate(csv.DictReader(text.splitlines()), 2):
            key = (int(r['cin (kg/m3)']), float(r['recovery (-)']), int(r['num_stages']))
            x, e, c = (float(r[h]) for h in ['final perm (ppm)', 'SEC', 'LCOW'])
            assert isfinite(x) == isfinite(e) == isfinite(c)
            row = {'source': path, 'line': line, 'input_kg_m3_recovery_stage': key}
            if isfinite(x):
                assert 0 < x <= .001000001
                assert e > 0 and c > 0 and isclose(c*key[1], float(r['LCOW_feed']), rel_tol=1e-5)
                row.update(mass_ppm=x*1e6, kg_salt_per_tonne_water=salt_loss(x),
                           sec=e, lcow=c)
            rows.append(row)
    assert len({r['input_kg_m3_recovery_stage'] for r in rows}) == len(rows) == 15
    checks = []
    for feed in [35, 70, 125]:
        valid = [r for r in rows if r['input_kg_m3_recovery_stage'][0] == feed and 'sec' in r]
        checks.append(dict(kg_m3=feed, finite=len(valid),
                           min_sec_stage=min(valid, key=lambda r: r['sec'])['input_kg_m3_recovery_stage'][2],
                           min_lcow_stage=min(valid, key=lambda r: r['lcow'])['input_kg_m3_recovery_stage'][2]))
    finite = [r['kg_salt_per_tonne_water'] for r in rows if 'sec' in r]
    budget = 0.5
    correct = sum(v <= budget for v in finite)
    wrong = sum(salt_loss(r['mass_ppm'] * 1e-12) <= budget for r in rows if 'sec' in r)
    assert correct == 0 and wrong == len(finite) == 11
    return dict(source=URL, docs=DIGESTS, rows=rows, by_feed=checks,
                kg_t_range=[min(finite),max(finite)],
                passes_with_actual_units=correct, passes_treating_header_as_literal=wrong,
                max_ppm_for_half_kg_per_tonne=threshold(.5)*1e6)

def search():
    db=sqlite3.connect((ROOT / 'raw/award.db').as_uri()+'?mode=ro',uri=True)
    queries = ['"hollow fiber" OR "hollow fibres" OR "hollow fibers" OR "hollow fibre"',
               '"osmotically assisted" OR OARO OR "osmotically enhanced" OR "osmotically balanced" OR "pressure assisted osmosis" OR "low salt rejection"',
               '"membrane" AND (dehumidif* OR "air conditioner" OR "air conditioning")',
               '"Pasqualin" OR "Low Salt Rejection"', '"high salinity" AND "membrane"',
               '"Pasqualin" AND Davies', '"hollow fiber" AND (desiccant OR dehumidif* OR cooling)']
    ids = {q: [k for k, in db.execute("select id from ft join awards a on a.rowid=ft.rowid where ft match ? order by id", (q,))] for q in queries}
    assert '2151454' in ids[queries[0]] and '2335500' in ids[queries[-2]]
    return ids

if __name__ == '__main__':
    output = compare()
    output['nsf_ids'] = search()
    (HERE / 'results.json').write_text(json.dumps(output, indent=2, allow_nan=False)+'\n')
    print(output['by_feed'], output['max_ppm_for_half_kg_per_tonne'])
    print(output['nsf_ids'])
