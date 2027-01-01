"""Test hand-map geometry. See plan.md. Run from repository root."""
import collections, csv, itertools, json, math, random, re
from gather import HERE, drawing
from collect import read

def pairs(text):
    counts = collections.Counter()
    total = 0
    for word in re.findall('[a-zA-Z]+',text):
        for a,b in itertools.pairwise(word.upper()):
            if a!=b:
                total += 1
                if max(a,b)<='X':
                    counts[''.join(sorted([a,b]))] += 1
    return counts,total

def body(row):
    text=read(row)
    if row['id'] in ('1489','1490'):
        return text.split('*Ver.04.29.93*END*')[1].split('End Project Gutenberg')[0]
    return re.split(r'(?m)^\*\*\* START OF .*$',text)[1].split('End of the Project Gutenberg')[0]

def geometry():
    with open(HERE/'points.csv') as f:
        pts={r['letter']:(int(r['x']),int(r['y'])) for r in csv.DictReader(f)}
    assert ''.join(pts)=='ABCDEFGHIJKLMNOPQRSTUVWX'
    return [[math.dist(a,b) for b in pts.values()] for a in pts.values()]

def score(counts,dist,simulate=False):
    edges=[(ord(a)-65,ord(b)-65,n) for (a,b),n in sorted(counts.items())]
    size=sum(counts.values())
    idx=list(range(len(dist)))
    def mean(p):
        return sum(n*dist[p[a]][p[b]] for a,b,n in edges)/size
    actual=mean(idx)
    null=sum(map(sum,dist))/(len(idx)*(len(idx)-1))
    res=dict(mapped=size,observed_px=round(actual,4),null_px=round(null,4),
             change_pct=round(100*(actual/null-1),3))
    if simulate:
        vowels=[0,4,8,14,20]
        for name,groups in [('all',[idx]),('by_class',[vowels,[i for i in idx if i not in vowels]])]:
            rng=random.Random(1886)
            sample=[]
            for _ in range(10000):
                p=idx.copy()
                for g in groups:
                    q=g.copy()
                    rng.shuffle(q)
                    for i,j in zip(g,q):p[i]=j
                sample.append(mean(p))
            sample.sort()
            res[name]=dict(n=len(sample),at_or_below=sum(v<=actual for v in sample),
                           percentiles_px=[round(sample[k],3) for k in (249,4999,9749)])
    return res

def run():
    drawing()
    assert pairs('ab aa BYa b.CA')==({'AB':1,'AC':1},4)
    assert score({'AB':1},[[0,1,3],[1,0,2],[3,2,0]])['change_pct']==-50
    docs=json.loads((HERE/'books.json').read_text())
    dist=geometry()
    primer=next(d for d in docs if d['id']=='14642')
    c,total=pairs(body(primer))
    result={'primer':dict(total=total,**score(c,dist,True))}
    pooled=collections.Counter()
    readers={}
    denom=0
    for d in docs:
        if '-Reader' in d['repo'] and d['id']!='15577':
            c,total=pairs(body(d))
            pooled.update(c)
            denom+=total
            readers[d['id']]=dict(total=total,**score(c,dist))
    assert len(readers)==8
    result.update(readers=readers,pooled=dict(total=denom,**score(pooled,dist,True)))
    return result

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
