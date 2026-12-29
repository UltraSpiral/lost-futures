"""Capture free GITenberg transcriptions. No third-party Python dependencies."""
import concurrent.futures, json, hashlib, re, subprocess, sys, time, urllib.request
from pathlib import Path

RAW=Path('raw')
INDEX=Path('results/corpus.json')
QUERY='org:GITenberg scientific american in:name'

def api(path,*args):
    return json.loads(subprocess.check_output(['gh','api','-X','GET',path,*args]))

def survey():
    page=api('search/repositories','-f','q='+QUERY,'-f','per_page=100')
    if page['incomplete_results'] or len(page['items'])!=page['total_count']:
        raise ValueError("Paginate or repeat incomplete search")
    (RAW/'search1.json').write_text(json.dumps(page))
    print('Survey size',page['total_count'])

def get(row):
    repo=row['repo']
    key=row['id']
    target=RAW/(key+'.txt')
    try:
        if 'revision' not in row:
            tree=api(f'repos/{repo}/git/trees/{row["branch"]}')
            paths=[v['path'] for v in tree['tree'] if v['path'].endswith('.txt')]
            path=next((p for p in [key+'-0.txt',key+'-8.txt',key+'.txt'] if p in paths),None)
            if not path: raise ValueError(paths)
            row.update(revision=tree['sha'],path=path)
            # Verify bytes against the file object as well as our long-term manifest.
            row['blob']=next(v['sha'] for v in tree['tree'] if v['path']==path)
        if target.exists():
            data=target.read_bytes()
        else:
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/{row['revision']}/{row['path']}",timeout=35) as r:
                data=r.read()
        if hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()!=row['blob']:
            raise ValueError("Source changed, retrieve pinned blob via GitHub git/blobs endpoint")
        digest=hashlib.sha256(data).hexdigest()
        if digest!=row.get('sha256',digest): raise ValueError('checksum')
        row.update(sha256=digest,bytes=len(data))
        if not target.exists(): target.write_bytes(data)
        row.pop('error',None)
    except Exception as e:
        row['error']=str(e)
        print(repo,e,flush=True)
    time.sleep(.25)
    return row

def read(row):
    b=(RAW/(row['id']+'.txt')).read_bytes()
    if hashlib.sha256(b).hexdigest()!=row['sha256']: raise ValueError(row['id'])
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode('latin1')

def collect(rows):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        return list(pool.map(get, rows))

if __name__=='__main__':
    RAW.mkdir(exist_ok=True)
    if 'survey' in sys.argv: survey()
    if INDEX.exists():
        rows=json.loads(INDEX.read_text())
    else:
        items=json.loads((RAW/'search1.json').read_text())['items']
        rows=sorted([dict(repo=i['full_name'],id=i['name'].split('_')[-1],branch=i['default_branch']) for i in items if i['name'].startswith('Scientific-American-')],key=lambda r:int(r['id']))
    if 'pilot' in sys.argv:
        rows=rows[::18]
    result=collect(rows)
    print(len(result),sum(r.get('bytes',0) for r in result))
    if 'pilot' not in sys.argv and (not INDEX.exists() or any('error' in r for r in rows)):
        INDEX.write_text(json.dumps(result,indent=2)+'\n')
    if any('error' in r for r in result): sys.exit(1)
