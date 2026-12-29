"""Manually selected, thematically matched follow-up books from repository search."""
import json,sys
from pathlib import Path
from collect import api, collect, RAW
def follow(label,query,ids):
    index=Path('results')/(label+'.json')
    if index.exists(): rows=json.loads(index.read_text())
    else:
        cached=RAW/(label+'.json')
        if not cached.exists():
            cached.write_text(json.dumps(api('search/repositories','-f','q='+query,'-f','per_page=100')))
        items=json.loads(cached.read_text())['items']
        rows=[dict(repo=i['full_name'],id=i['name'].split('_')[-1],branch=i['default_branch']) for i in items if i['name'].split('_')[-1] in ids.split()]
        if len(rows)!=len(ids.split()): raise ValueError(label)
    result=collect(rows)
    if not index.exists(): index.write_text(json.dumps(result,indent=2)+'\n')
    if any('error' in r for r in result): sys.exit(1)
if __name__=='__main__':
    follow('steam','org:GITenberg steam in:name','7886 72045 22657 70176 10998 25104 35916 72847 54136 58849 69084 56776 27687')
    follow('french','org:GITenberg merveilles in:name','41968')
