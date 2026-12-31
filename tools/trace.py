"""Trace uncommon phrases across award narratives in a bounded search.

Run from the repository root after the award index. A graph edge is a lead,
never a claim of identity, feasibility, descent or corroboration.
"""
import argparse
import collections
import functools
import json
import math
import re
import sqlite3
from pathlib import Path
from awards import DATABASE,REV

SKIP=set("""this that from with were these their through using proposed project research development
on into will the was and for are was under been have made each such use has more our they which
phase sbir sttr small business innovation broader impacts impact intellectual merit program
project support company technology technologies national science foundation report award final
potential based also further commercialization application students university team study data
high low cost work stage design results market awards other both could would can only than
greater first commercial level last modified include includes develop provide applications advanced
showed used novel significantly approach future two also new process product products performance
during system provide several current systems investigating target understanding important""".split())

def extract(title,aim,outcome):
    phrases=collections.defaultdict(collections.Counter)
    for field,s in [('title',title),('aim',aim),('outcome',outcome.partition('Last Modified:')[0])]:
        for fragment in re.split(r'[^a-zA-Z -]+',s.lower()):
            tokens=re.findall('[a-z]+',fragment)
            for size in [2,3]:
                for i in range(len(tokens)-size+1):
                    chunk=tokens[i:i+size]
                    if min(map(len,chunk))<3 or SKIP.intersection(chunk):continue
                    phrases[' '.join(chunk)][field]+=1
    return phrases

def trace(seed,depth=2,width=4,baseline=False):
    db=sqlite3.connect(DATABASE.resolve().as_uri()+'?mode=ro',uri=True)
    @functools.lru_cache(maxsize=256)
    def record(k):
        row=db.execute('select yr,title,aim,outcome,digest from awards where id=?',(k,)).fetchone()
        if not row:raise ValueError('Unknown award '+k)
        return row
    @functools.lru_cache(None)
    def matches(phrase):
        # Fixed order, reject very broad phrases, include the seed in document frequency.
        return tuple(x[0] for x in db.execute(
            'select id from ft join awards a on a.rowid=ft.rowid where ft match ? order by id limit 31',
            ('"'+phrase+'"',)))
    @functools.lru_cache(maxsize=256)
    def context(k):
        return extract(*record(k)[1:4])
    queue=collections.deque([(seed,0)])
    levels={seed:0}
    nodes={}
    edges=[]
    log={}
    while queue:
        k,level=queue.popleft()
        yr,t,a,o,h=record(k)
        nodes[k]=dict(year=yr,title=t,sha256=h,level=level)
        if level>=depth: continue
        weights={}
        for p,fields in extract(t,a,o).items():
            # The baseline requires repeated mentions or a title signal.
            if baseline and 'title' not in fields and sum(fields.values())<2: continue
            hits=matches(p)
            log.setdefault(k,{})[p]=[list(fields),len(hits)]
            if k not in hits or not 2<=len(hits)<=30:continue
            for dst in hits:
                if dst==k:continue
                weight=(len(fields)+int('title' in fields))/math.log2(1+len(hits))
                if not baseline:
                    # Confirm the target phrase is within a clause, reward repetition
                    # on either side and shared technical vocabulary.
                    other=context(dst).get(p)
                    if not other:continue
                    weight=(1+math.log2(sum(fields.values()))+int('title' in fields))
                    weight*=1+math.log2(sum(other.values()))+int('title' in other)
                    weight/=math.log2(1+len(hits))
                weights.setdefault(dst,[]).append((weight,p))
        ranked=[]
        for dst,items in weights.items():
            # Avoid triple-counting nested lexical matches.
            keep=[]
            for w,p in sorted(items,key=lambda x:(-x[0],-len(x[1]),x[1])):
                if not any(p in term or term in p for _,term in keep):
                    keep.append((w,p))
            ranked.append((round(sum(w for w,p in keep),6),dst,[p for w,p in keep]))
        for score,dst,terms in sorted(ranked,key=lambda x:(-x[0],x[1]))[:width]:
            edges.append(dict(src=k,dst=dst,score=score,terms=terms))
            if dst not in levels:
                levels[dst]=level+1
                queue.append((dst,level+1))
    return dict(baseline=baseline,seed=seed,revision=REV,depth=depth,width=width,nodes=nodes,edges=edges,queries=log)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('seed',nargs='+')
    p.add_argument('--depth',type=int,choices=range(1,4),default=2)
    p.add_argument('--width',type=int,choices=range(1,9),default=4)
    p.add_argument('--baseline',action='store_true')
    args=p.parse_args()
    for seed in args.seed:
        result=trace(seed,args.depth,args.width,args.baseline)
        path=Path('raw')/f'trace-{seed}.json'
        path.write_text(json.dumps(result,indent=2)+'\n')
        for e in result['edges']:
            print(e['src'],e['dst'],'/'.join(e['terms']),result['nodes'][e['dst']]['title'][:84])
