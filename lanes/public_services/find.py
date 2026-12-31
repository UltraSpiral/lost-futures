"""Search pinned historical archives for civic uses without writing bulk data."""
import sys
from pathlib import Path
import re,zipfile,hashlib,argparse
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'challenge'))
import awards
sys.path.insert(0,str(ROOT/'standards'))
import mine

def grants():
    with awards.ARCHIVE.open('rb') as archive:
        if hashlib.file_digest(archive,'sha256').hexdigest()!=awards.SHA256:
            raise ValueError('Check the Part1 digest')
    with zipfile.ZipFile(awards.ARCHIVE) as archive:
        for path in archive.namelist():
            if not path.endswith('.txt'): continue
            key=Path(path).stem.removeprefix('a')
            yield key,archive.read(path).decode('latin-1')

def rfcs():
    if not mine.ARCHIVE.exists():raise FileNotFoundError(mine.ARCHIVE)
    for key,blob in mine.corpus():
        yield str(key),blob.decode('utf-8',errors='replace')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--rfc',action='store_true')
    p.add_argument('--until',type=int,default=99999999)
    p.add_argument('--ids',nargs='+')
    p.add_argument('--pattern',action='append',default=[])
    args=p.parse_args()
    filters=[re.compile(x,re.I) for x in args.pattern]
    total=hits=0
    corpus=rfcs if args.rfc else grants
    for key,text in corpus():
        if key.isdecimal() and int(key)>args.until:continue
        total+=1
        if args.ids and key not in args.ids:continue
        compact=' '.join(text.split())
        if not all(f.search(compact) for f in filters):continue
        hits+=1
        if args.ids:
            for i,line in enumerate(text.split('\n'),1):
                if not args.rfc and 3<=i<=25:continue
                print(key,i,line)
        else:
            m=filters[0].search(compact)
            print(key,compact[max(m.start()-60,0):m.end()+88])
    print('records',total,'hits',hits,file=sys.stderr)
