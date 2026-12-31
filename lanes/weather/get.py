"""Pin the EnergyPlus example weather selection without redistributing raw data."""
import concurrent.futures, hashlib, json, urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
MANIFEST=json.loads((HERE/'inputs.json').read_text())
BASE="https://raw.githubusercontent.com/NatLabRockies/EnergyPlus/"+MANIFEST['revision']+"/weather/"
def load(item):
    name=item['name']
    path=HERE/'raw'/name
    if path.exists():b=path.read_bytes()
    else:
        with urllib.request.urlopen(BASE+name,timeout=35) as r:b=r.read()
    if len(b)!=item['bytes'] or hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=item['sha']:
        raise ValueError(name)
    if not path.exists(): path.write_bytes(b)
    return b
if __name__=='__main__':
    (HERE/'raw').mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for i,b in zip(MANIFEST['files'],pool.map(load,MANIFEST['files'])):print(i['name'],len(b))
