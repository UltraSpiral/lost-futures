"""Compare technical vocabulary continuity and explicit course changes in paired awards."""
import collections, csv, hashlib, json, math, re
from match import HERE,connect

WORDS=re.compile(r'[a-z][a-z0-9-]{3,}')
CUE=re.compile(r'\b(?:pivot(?:ed|ing|s)?|abandon(?:ed|ing)?|instead of|replaced (?:by|with)|shift(?:ed)? (?:our |the )?(?:focus|toward|away|from)|(?:no longer|decided (?:not )?to|rather than) (?:use|pursue|focus|develop|rely)|chang(?:ed|ing) (?:our|the) (?:approach|strategy|direction))\b',re.I)

def terms(s):
    return collections.Counter(WORDS.findall(s.partition('Last Modified:')[0].lower()))

def main():
    db=connect()
    pairs=[(r['first'],r['second']) for r in json.loads((HERE/'pairs.json').read_text())['pairs'] if all(r.values())]
    stop=set(json.loads((HERE.parents[1]/'lanes/cooling/search.json').read_text())['hits']['setbacks'])
    texts={}
    df=collections.Counter()
    for a,b in pairs:
        for key in (a,b):
            yr,aim,report=db.execute('select yr,aim,outcome from awards where id=?',(key,)).fetchone()
            texts[key]=(yr,terms(aim),terms(report),report)
            df.update(set(texts[key][1])|set(texts[key][2]))
    rows=[]
    for first,second in pairs:
        _,_,old,_=texts[first]
        year,plan,new,r=texts[second]
        # Terms used in both the Phase I report and Phase II plan, rare across the set.
        core={w for w in old.keys()&plan.keys() if df[w]<=.10*len(texts) and old[w]+plan[w]>=3}
        weight=lambda w:math.log(len(texts)/df[w])*min(5,old[w]+plan[w])
        lost=core-new.keys()
        shift=sum(map(weight,sorted(lost)))/sum(map(weight,sorted(core))) if core else 0
        cues=list(CUE.finditer(r.partition('Last Modified:')[0]))
        # Penalize short generic reports and weak shared vocabulary. Exploratory only.
        enough=len(core)>=4 and sum(new.values())>=120
        score=int(bool(cues))+shift*enough
        pilot=year=='2018' or second in stop or first in stop
        rows.append(dict(first=first,second=second,pilot=int(pilot),core=len(core),lost=len(lost),
                         score=round(score,5),cues=','.join(str(m.start()) for m in cues)))
    rows.sort(key=lambda r:(-r['score'],r['second']))
    assert len(rows)==316
    with (HERE/'ranking.csv').open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    pool=[r for r in rows if not r['pilot']]
    tail=sorted(pool[10:],key=lambda r:hashlib.sha256(('museum-v1'+r['second']).encode()).digest())[:10]
    selected=sorted(pool[:10]+tail,key=lambda r:r['second'])
    print(len(pool),'eligible outside development cases')
    print(' '.join(r['second'] for r in selected))

if __name__=='__main__':main()
