"""After seeing the pooled effect, test two exhaustive matched-frequency swap sets."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from math import hypot
from pathlib import Path
import re

src=Path('lanes/touch')
with (src/'points.csv').open() as f:
    point={r['letter']:(int(r['x']),int(r['y'])) for r in csv.DictReader(f)}
assert sorted(point)==list('ABCDEFGHIJKLMNOPQRSTUVWX')
distance={(a,b):hypot(x-u,y-v) for a,(x,y) in point.items() for b,(u,v) in point.items()}

def edges(book):
    data=Path('raw',book['id']+'.txt').read_bytes()
    assert sha256(data).hexdigest()==book['sha256']
    # Preserve ASCII tokens even in Latin-1 texts.
    text=data.decode('latin1')
    if book['id'] in {'1489','1490'}:
        text=text.split('*Ver.04.29.93*END*')[1].split('End Project Gutenberg')[0]
    else:
        text=re.split(r'(?m)^\*\*\* START OF .*$',text)[1].split('End of the Project Gutenberg')[0]
    c=Counter()
    for token in re.findall('[A-Za-z]+',text):
        word=token.upper()
        for a,b in zip(word,word[1:]):
            if a!=b and a in point and b in point:
                c[a,b]+=1
    return c

def review(data,baseline):
    degree=Counter()
    for (a,b),n in data.items():
        degree[a]+=n
        degree[b]+=n
    total=data.total()
    assert total==baseline['mapped'] and degree.total()==2*total
    order=sorted(point,key=lambda c:(-degree[c],c))
    def score(p):
        return sum(n*distance[p[a],p[b]] for (a,b),n in data.items())/total
    observed=score(dict(zip(order,order)))
    assert round(observed,4)==baseline['observed_px']
    out=dict(observed_px=round(observed,4),frequency=dict(degree.most_common()))
    for offset in (0,1):
        swaps=list(zip(order[offset::2],order[offset+1::2]))
        scores=[]
        for bits in product([0,1],repeat=len(swaps)):
            p=dict(zip(order,order))
            for bit,(a,b) in zip(bits,swaps):
                if bit:
                    p[a],p[b]=b,a
            scores.append(score(p))
        assert len(scores)==2**(12-offset) and scores[0]==observed
        out[str(offset)]=dict(pairs=[''.join(s) for s in swaps],layouts=len(scores),
            at_or_below=sum(s<=observed+1e-9 for s in scores),
            min_px=round(min(scores),4),mean_px=round(sum(scores)/len(scores),4),
            max_px=round(max(scores),4))
    return out

if __name__=='__main__':
    books=json.loads((src/'books.json').read_text())
    base=json.loads((src/'geometry.json').read_text())
    pooled=Counter()
    for b in books:
        if b['id']=='14642':
            primer=edges(b)
        elif b['id'] in base['readers']:
            e=edges(b)
            assert e.total()==base['readers'][b['id']]['mapped']
            pooled.update(e)
    print(json.dumps({k:review(c,base[k]) for k,c in [('primer',primer),('pooled',pooled)]},indent=2))
