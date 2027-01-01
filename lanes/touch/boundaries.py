"""Find alternate segmentations in the same textbook, with no invented dictionary words."""
import collections, json, re
from gather import HERE
from collect import read
from measure import body

def find(text):
    forms=collections.defaultdict(collections.Counter)
    # Count single words and adjacent pairs separated only by whitespace.
    # Both parts must have at least two letters. Omit Y/Z as in the map study.
    word=re.compile(r'\b[A-Xa-x]{2,}\b',re.ASCII)
    prev=None
    for m in word.finditer(text):
        s=m[0].upper()
        if len(s)>=5:
            forms[s][s]+=1
        if prev and text[prev.end():m.start()].isspace():
            a=prev[0].upper()
            if len(a+s)>=5:
                forms[a+s][a+' '+s]+=1
        prev=m
    return {k:dict(v) for k,v in sorted(forms.items()) if len(v)>1}

def examples():
    assert find('not able, notable.')=={'NOTABLE':{'NOT ABLE':1,'NOTABLE':1}}
    assert not find('not, able. notable. not you able. not-able')
    assert find('times he. time she.')=={'TIMESHE':{'TIMES HE':1,'TIME SHE':1}}

def run():
    examples()
    ids=set(json.loads((HERE/'geometry.json').read_text())['readers'])|{'14642'}
    result={}
    for r in json.loads((HERE/'books.json').read_text()):
        if r['id'] in ids:
            f=find(body(r))
            result[r['id']]={'types':len(f),'repeated':{k:v for k,v in f.items() if min(v.values())>=2}}
            if r['id']=='14880':
                for n,s in [(2870,'most notable species'),(4386,'she was not able'),
                            (3296,'time she'),(7549,'times he')]:
                    assert s in read(r).splitlines()[n-1]
    return result

if __name__=='__main__':print(json.dumps(run(),indent=2))
