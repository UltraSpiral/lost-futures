"""Post-result challenges. Preserve the mapped end-letter mix, or each word's letter bag."""
import collections, itertools, json, math, re
from measure import HERE, body, geometry, pairs

def within_word(s):
    # Each ordered pair of character occurrences has probability 1/len(word)
    # of being adjacent in that order after random reordering.
    counts=collections.Counter()
    for w,num in collections.Counter(re.findall('[a-zA-Z]+',s)).items():
        f=collections.Counter(c for c in w.upper() if c<='X')
        for a,b in itertools.combinations(sorted(f),2):
            counts[a+b]+=2*num*f[a]*f[b]/len(w)
    return counts

def check(c,words,d):
    def mean(q):
        return math.fsum(v*d[ord(a)-65][ord(b)-65] for (a,b),v in q.items())/sum(q.values())
    ends=collections.Counter()
    for (a,b),v in c.items():
        ends[a]+=v
        ends[b]+=v
    # Draw independently from observed transition endpoints, conditional on a != b.
    null={a+b:ends[a]*ends[b] for a,b in itertools.combinations(sorted(ends),2)}
    obs,ind,w=map(mean,(c,null,words))
    # Worst effect of moving each center by at most r pixels on the observed-minus-null
    # difference is 2r times the L1 distance between the normalized edge weights.
    overlap=sum(abs(c[k]/sum(c.values())-1/276) for k in null)
    assert len(null)==276
    return dict(observed=round(obs,4),endpoint_null=round(ind,4),
                word_shuffle=round(w,4),delta_endpoint_pct=round(100*(obs/ind-1),3),
                delta_word_pct=round(100*(obs/w-1),3),bound_px_at_3px=round(6*overlap,4))

def run():
    assert within_word('BAA')=={'AB':4/3}
    assert within_word('AZb B')=={'AB':2/3}
    docs=json.loads((HERE/'books.json').read_text())
    d=geometry()
    result={}
    for name,ids in [('primer',['14642']),('pooled',['1489','1490','14640','14668','14766','14880','15040','16751'])]:
        s=' '.join(body(r) for r in docs if r['id'] in ids)
        result[name]=check(pairs(s)[0],within_word(s),d)
    return result
if __name__=='__main__': print(json.dumps(run(),indent=2))
