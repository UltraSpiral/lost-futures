"""Search within organization, keeping distinct phases as candidate relationships."""
import csv, math, re
from collections import Counter, defaultdict
from datetime import date
from match import HERE, PATTERN, connect, norm, supplement


def shingles(s):
    words=norm(s).split()
    return set(zip(words,words[1:]))


def search():
    db=connect()
    rows={}
    df=Counter()
    for key,title,aim,outcome,h in db.execute(
        'select id,title,aim,outcome,digest from awards order by id'):
        m=PATTERN.fullmatch(title)
        if not m: continue
        s=norm(m[3])
        phrases=shingles(s) | shingles(aim)
        df.update(phrases)
        rows[key]=(m[1].upper(),m[2].upper(),s,phrases,bool(outcome),h)
    meta=supplement({k:r[-1] for k,r in rows.items()})
    by_org=defaultdict(list)
    for k,r in rows.items():
        if r[1]=='I' and norm(meta[k]['org']):
            by_org[(r[0],norm(meta[k]['org']))].append(k)
    def weight(x):return math.log(len(rows)/df[x])**2
    def length(ps):return sum(weight(x) for x in sorted(ps))
    found=[]
    for b,y in rows.items():
        if y[1]!='II' or not meta[b]['start']:continue
        for a in by_org[(y[0],norm(meta[b]['org']))]:
            if not meta[a]['start']:continue
            lag=(date.fromisoformat(meta[b]['start'])-date.fromisoformat(meta[a]['start'])).days
            if not 0<lag<=4*365+1:continue
            x=rows[a]
            common=x[3]&y[3]
            if not common:continue
            rare=[p for p in sorted(common) if df[p]<=10]
            coef=length(common)/math.sqrt(length(x[3])*length(y[3]))
            found.append(dict(first=a,second=b,days=lag,both=int(x[4] and y[4]),
                              exact=int(x[2]==y[2]),similarity=round(coef,5),rare=len(rare)))
    found.sort(key=lambda r:(-r['similarity'],r['second'],r['first']))
    return found


if __name__=='__main__':
    rows=search()
    with (HERE/'near.csv').open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('All pairs',len(rows))
    for min_sim in [.05,.10,.2]:
        print(min_sim,Counter((r['exact'],r['both']) for r in rows if r['rare']>=3 and r['similarity']>=min_sim))
    setback=re.compile(r'\b(pivot(?:s|ing|ed)?|abandon\w*|halted|not to pursue|terminated|acqui(?:sition|red)|ceased operations|discontinued)\b',re.I)
    db=connect()
    for r in rows:
        if r['exact'] or not r['both'] or r['similarity']<.05 or r['rare']<3:continue
        report=db.execute('select outcome from awards where id=?',(r['second'],)).fetchone()[0]
        if m:=setback.search(report):
            print(r['first'],r['second'],m.group(),m.start())
