"""Fetch fixed illustrated 1886 reprint and public transcriptions. Run from repo root."""
import hashlib, json, subprocess, sys
from pathlib import Path
sys.path.insert(0,'tools')
from collect import collect, api

HERE = Path(__file__).parent
CACHE = Path('raw/touch')
BOOKS = HERE/'books.json'
PREFIX = 'https://raw.githubusercontent.com/GITenberg/Scientific-American-Supplement-No.-531-March-6-1886_11383/2870d43f79bc137fbbfffef815ff7537fbf45389/11383-h/'
IMAGES = {
    '11383-h.htm': ('book.htm','694e6fe8fb6da9b0da4f234d2d7d72d03fcdf60ad26b8d5ca9e3b463d1069677'),
    'illustrations/10a.png': ('10a.png','30730933dc71379b1f87c5147182bf769b83f828d29cd4ae50d0018a505cdc28')
}

def drawing():
    CACHE.mkdir(exist_ok=True,parents=True)
    for path,(name,digest) in IMAGES.items():
        f = CACHE/name
        if not f.exists():
            subprocess.run(['curl','-fsSL',PREFIX+path,'-o',f],check=True)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
    assert 'illustrations/10a.png' in (CACHE/'book.htm').read_bytes().decode('latin1').splitlines()[2531]

def survey():
    items=[]
    for term in ['McGuffey','deaf']:
        page=api('search/repositories','-f',f'q=org:GITenberg {term} in:name','-f','per_page=80')
        assert not page['incomplete_results'] and page['total_count']==len(page['items'])
        for v in page['items']:
            items.append(dict(repo=v['full_name'],id=v['name'].split('_')[-1],branch=v['default_branch']))
    return sorted(items,key=lambda d:int(d['id']))

if __name__=='__main__':
    drawing()
    docs=collect(json.loads(BOOKS.read_text()) if BOOKS.exists() else survey())
    assert not any('error' in d for d in docs)
    if not BOOKS.exists(): BOOKS.write_text(json.dumps(docs,indent=2)+'\n')
    print(len(docs),'texts and illustrated edition checked')
