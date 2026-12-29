"""Exploratory retrieval, no automatic claims. Offsets are inclusive source lines."""
import csv, json, re
from collect import INDEX, read
CUES={
 'barrier':r'abandon\w*|unsuccessful\w*|impractic\w*|prohibitive|failed|failure|too costly|too expensive|not been adopted|insurmountable|not practicable|serious obstacle|never been (?:tried|used|adopted)|fallen into disuse|no longer (?:used|employed)|not come into (?:general )?use',
 'future':r'propos\w*|scheme|in the future|project(?:ed|s)?|in contemplation|suggested|possible to|would be|patented|prophes\w*',
 'trial':r'experiment\w*|trial\w*|practical|test(?:ed|s)?|actually|constructed|erected|demonstrated|working model|exhibit\w*|in operation',
 'system':r'system\w*|apparatus|rail\w+|carriage\w*|machines?|process|engines?|electric\w*|pneumatic\w*|transmission|station\w*|invent\w*|transport\w*|canal\w*|tunnel\w*|supply|network|motive power|mechanism|install\w*|communication\w*',
 'cost':r'cost\w*|expense|econom\w*|price|cheap\w*|saving|capital|profit\w*',
 'revive':r'reviv\w*|renewed|formerly|once more|hitherto|until recently|heretofore|some years ago|years since|as early as|again tried|at that time'
}
PAT={k:re.compile(r'\b(?:'+v+r')\b',re.I) for k,v in CUES.items()}

def blocks(lines):
    start=1
    for n,line in enumerate(lines+[''],1):
        if not line.strip() or n-start>=28:
            if n>start:
                yield start,n-1,' '.join(' '.join(lines[start-1:n-1]).split())
            start=n if line.strip() else n+1

def candidates(rows):
    for row in rows:
        lines=read(row).splitlines()
        for first,last,t in blocks(lines):
            hits={k:m.group() for k,p in PAT.items() if (m:=p.search(t))}
            if not hits.keys() & {'future','barrier','revive'}: continue
            score=sum(w for k,w in zip(CUES,[3,2,2,2,1,1]) if k in hits)
            yield score,row['id'],first,last,','.join(hits),t

if __name__=='__main__':
    rows=json.loads(INDEX.read_text())
    hits=sorted(candidates(rows),key=lambda h:-h[0])
    with open('results/leads.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['score','ebook','first','last','cues','preview'])
        for *keys,t in hits:
            w.writerow(keys+[t[:95]])
    print(len(rows),len(hits))
