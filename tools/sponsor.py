"""Follow organization and hardware variants outside indexed narratives."""
from awards import ARCHIVE,STATS
import re,json,hashlib,tarfile
from pathlib import Path
with ARCHIVE.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads(STATS.read_text())['sha256']
pattern=re.compile(rb'air[ ._-]*squared|scroll[ -](?:expander|compressor)|organic rankin[eg]|torus.shaped organic',re.I)
rows=[]
n=0
with tarfile.open(ARCHIVE,'r|gz') as tar:
    for obj in tar:
        if not obj.name.endswith('.json'): continue
        n+=1
        b=tar.extractfile(obj).read()
        if not pattern.search(b): continue
        d=json.loads(b)
        fields={k:sorted({m.group().decode() for m in pattern.finditer(json.dumps(v).encode())}) for k,v in d.items()}
        rows.append(dict(path=obj.name.split('/',1)[1],sha256=hashlib.sha256(b).hexdigest(),title=d['awd_titl_txt'],matches={k:v for k,v in fields.items() if v}))
assert n==125999 and any('1534668' in r['path'] for r in rows)
Path('results/sponsor.json').write_text(json.dumps(rows,indent=2)+'\n')
print(n,len(rows))
