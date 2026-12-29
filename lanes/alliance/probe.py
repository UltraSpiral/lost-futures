"""Inspect indexed public award narratives without modifying the database."""
import sqlite3
from pathlib import Path

queries = (
    '"Council of Data Facilities" OR "shared infrastructure pilot" OR "Interdisciplinary Earth Data Alliance"',
    'outcome:("Council of Data Facilities" OR "shared infrastructure pilot" OR "IEDA2")',
    '"Council of Data" OR "CDF" AND "EarthCube" OR "IEDA2" OR "GeoCODES"',
    'outcome:("IEDA" OR "alliance testbed" OR "GeoCODES" OR "Data Discovery Studio")',
)
evidence = {
    '1541022': 'this alliance model did not find',
    '1540945': 'The data discovery prototype',
    '1541017': 'This has been accomplished',
    '1636653': 'This grant provided funding',
    '1639719': 'The cloud-based systems',
    '1948813': 'This information was then added',
    '1948838': 'During this grant period',
    '2148939': 'three data systems',
    '2148957': 'IEDA2',
    '2148966': 'IEDA2',
    '2148990': 'IEDA2',
}
path = Path(__file__).resolve().parents[2] / 'raw/award.db'
db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
matches = set()
for q in queries:
    ids = [row[0] for row in db.execute(
        'SELECT id FROM ft JOIN awards a ON a.rowid=ft.rowid WHERE ft MATCH ? ORDER BY id', (q,))]
    print(q, len(ids), *ids)
    matches.update(ids)
assert set(evidence) <= matches
for key, needle in evidence.items():
    yr, aim, report, digest = db.execute(
        'SELECT yr,aim,outcome,digest FROM awards WHERE id=?', (key,)).fetchone()
    assert bool(report) == (yr != '2022')
    txt = report or aim
    idx = txt.index(needle)
    print(yr+'/'+key+'.json', digest, 'outcome' if report else 'aim',
          idx, txt[idx:idx+450])
