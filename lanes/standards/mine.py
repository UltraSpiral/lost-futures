"""Fetch the pinned RFC corpus once. Search exchanges, rights and civic services."""
from pathlib import Path
import hashlib, tarfile, subprocess, re, csv, argparse
DIGEST="cf3039e708ed43ebeba9ce0ae4b888f2a58bb9eb2011bc60283afb67c2b95b6b"

HERE = Path(__file__).resolve().parent
REV = (HERE/'revision').read_text().strip()
ARCHIVE = HERE/'raw'/'rfcs.tar.gz'
URL = f'https://codeload.github.com/mcpherrinm/rfc-mirror/tar.gz/{REV}'


def corpus():
    if not ARCHIVE.is_file():
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        part = ARCHIVE.with_suffix('.part')
        subprocess.run(['curl', '-fsSL', '--max-filesize','280000000', URL,'-o',part],check=True)
        part.rename(ARCHIVE)
    with ARCHIVE.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest()!=DIGEST:
            raise ValueError("Verify archive revision and checksum")
    with tarfile.open(ARCHIVE,'r|gz') as tar:
        for member in tar:
            if member.isfile() and (m:=re.fullmatch(r'[^/]+/rfc(\d+)\.txt', member.name)):
                yield int(m[1]), tar.extractfile(member).read()

TERMS = {
    'exchange':r'\b(?:barter|auctions?|vouchers?|stipends?|subsid\w+|prices?|currenc(?:y|ies)|dollars?|tolls?|royalties|clearing[ -]?house)\b',
    'rights':r'\b(?:right to|right not|civil libert\w+|guarantees? to|public interest|democra\w+|public good|universal access|citizens?|referend\w+|elections?)\b',
    'civic':r'\b(?:librar(?:y|ies|ian)|postal|postage|teachers?|schools?|hospitals?|public access|municipal|newspapers?|homeless|disabilities|accessibility)\b'
}


def search(ex):
    pattern = re.compile(ex, re.I)
    for n,b in corpus():
        s = b.decode('utf8',errors='replace')
        line, start = 1, 0
        for m in pattern.finditer(s):
            line += s.count('\n', start, m.start())
            start = m.start()
            print(n, line,' '.join(s[max(0,m.start()-68):m.end()+82].split()))


def scan():
    results=[]
    patterns=[re.compile(ex,re.I) for ex in TERMS.values()]
    for n,b in corpus():
        s=' '.join(b.decode('utf8',errors='replace').split())
        hits=[len(p.findall(s)) for p in patterns]
        results.append((n,len(b),*hits))
    tmp = HERE/'raw'/'counts.tmp'
    with tmp.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['rfc','bytes',*TERMS])
        w.writerows(sorted(results))
    tmp.replace(HERE/'counts.csv')

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--grep',metavar='REGEX')
    p.add_argument('--read',type=int,nargs='+')
    args=p.parse_args()
    if args.grep:
        search(args.grep)
    elif args.read:
        for n,b in corpus():
            if n in args.read:
                (HERE/'raw'/f'rfc{n}.txt').write_bytes(b)
                print(n,hashlib.sha256(b).hexdigest())
    else:scan()
