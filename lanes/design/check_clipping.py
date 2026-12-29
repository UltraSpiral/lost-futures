"""Exploratory transfer check on the three largest other drawing groups by count.
Before examining group results, fix 25-character titles vs lengths 23,24,26,27.
Proxy: final ASCII token (>=3 chars) is a strict prefix of a token in that
record's inscription, with no exact token there. A higher rate in at least
two of three nonempty groups supports prioritizing these for manual review.
No claim that a lexical extension proves clipping.
"""
import collections
import re
import sqlite3
from mine import DATABASE

db=sqlite3.connect(DATABASE)
groups=['1938-88','1973-7','1901-39','1988-101']
counts=collections.Counter()
examples=[]
for oid,acc,title,ins in db.execute("""select id,json_extract(body,'$.accession_number'),
    json_extract(body,'$.title_raw'),json_extract(body,'$.inscribed')
    from obj where json_extract(body,'$.type')='Drawing' order by id"""):
    g='-'.join((acc or '').split('-')[:2])
    if g not in groups or not title or not ins or len(title) not in range(23,28): continue
    tok=re.search(r'([a-zA-Z]{3,})$',title)
    if not tok: continue
    term=tok.group(1).lower()
    tokens=set(re.findall(r'[a-z]+',ins.lower()))
    k='target' if len(title)==25 else 'control'
    counts[g,k,'n']+=1
    longer=sorted(t for t in tokens if t.startswith(term) and t!=term)
    if term not in tokens and longer:
        counts[g,k,'match']+=1
        examples.append((g,k,oid,title,longer[:3]))
for g in groups:
    print(g, '25 vs adjacent',[(counts[g,k,'match'],counts[g,k,'n']) for k in ['target','control']])
for e in examples: print(e)
