"""Reproduce voucher retrieval, validate source pins, check an accounting example."""
from pathlib import Path
import csv, hashlib, json, re, subprocess
from mine import HERE, REV, corpus

RAW = HERE/'raw'
RFC = f'mcpherrinm/rfc-mirror/{REV}'
JS2 = 'jetstream-cloud/js2docs/ff1af4a7b6b3c835bff3d9807524b05c81d1a837/docs'
XRAS = 'access-ci-org/xras-ui/906caa96dc27939009c46532652146ba9f554d47/src'
PINS = {
 f'{RFC}/rfc-index.txt': '78e0e8cbc9863dea215d006fb04f961babc5fba33084b83f8e504e64c175fc4c',
 f'{JS2}/general/access.md':'04a7b90f24762c11e5630a55a4cc23d26af11bbb237dd20271f24150acaa19ce',
 f'{JS2}/alloc/overview.md':'2f538c3293a084cc873dcfaf5964714a9a5385846578311f8633915427686c22',
 f'{XRAS}/projects/helpers/upgrades.ts':'5cfe7930b3cf9892ecb5e22789b8f414e215cbf94ca4aae7a7ec13720070cc05',
 f'{XRAS}/projects/helpers/resources.test.ts':'22da2d2a0e4454ed3dec720056313b6351d22f7c92c9d655c8941474a1de9a96',
 f'{XRAS}/edit-resource/ExchangeRates.tsx':'1bfd32da80d4aad45fbff30fdd1e10b2f42b97c641dc211e111f7dbe12786dd5'
}
def obtain(url,expected):
    p = RAW/Path(url).name
    if not p.exists():
        b = subprocess.check_output(['curl','-fsSL','https://raw.githubusercontent.com/'+url])
        if hashlib.sha256(b).hexdigest()!=expected:
            raise ValueError(url)
        p.write_bytes(b)
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=expected:
        raise ValueError(url)
    return b.decode()

def audit():
    RAW.mkdir(exist_ok=True)
    pins={k:obtain(k,v) for k,v in PINS.items()}
    index=pins[f'{RFC}/rfc-index.txt']
    entries={int(k):' '.join(v.split()) for k,v in re.findall(r'^(\d+) (.+?)(?=\n\n|\Z)',index,re.M|re.S)}
    text={k for k,v in entries.items() if re.search(r'\(Format: [^)]*TXT',v)}
    missing={k for k,v in entries.items() if 'Not Issued' in v}
    observed=set()
    vouchers={}
    hashes={}
    choice=[]
    for n,b in corpus():
        assert n not in observed
        observed.add(n)
        s=b.lower()
        if b'voucher' in s:
            matches=re.findall(rb'\bvouchers?\b',s)
            if matches:
                vouchers[n]=len(matches)
                if re.search(rb'\bnren\b|national research and education network',s):
                    choice.append(n)
        if n in (1167,1192,1207,1273,1291,1527,1672,2235,1295,1355,1430,1943,2218,286,1392):
            hashes[n]=hashlib.sha256(b).hexdigest()
            (RAW/f'rfc{n}.txt').write_bytes(b)
    with (HERE/'counts.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert observed=={int(row['rfc']) for row in rows}
    by_number={int(row['rfc']):row for row in rows}
    assert int(by_number[286]['civic']) and int(by_number[1295]['rights'])
    assert 1672 in vouchers and 1672 not in choice
    assert 1167 in choice and 1192 in choice
    return dict(index_entries=len(entries),unissued=len(missing),without_txt=sorted(entries.keys()-text-missing),
                declared_txt_missing=sorted(text-observed),unlisted_txt=sorted(observed-text),
                documents=len(observed),bytes=sum(int(r['bytes']) for r in rows),
                voucher_index=sorted(k for k,v in entries.items() if re.search(r'\bvouchers?\b',v,re.I)),
                voucher_text=vouchers,with_nren=sorted(choice),sha256=hashes)

def accounting():
    # Given remaining credits, one service balance and a current price, can we
    # uniquely recover the award? No usage, no refunds, all actions approved.
    cases=[]
    for original_price in (1,2,3):
        units,remaining,now=40,60,2
        award=remaining+units*original_price
        history=[('Award',award),('Exchange',-units*original_price)]
        gross=sum(n for action,n in history if action!='Exchange')
        assert gross==award and sum(n for _,n in history)==remaining
        estimate=remaining+now*units
        assert (estimate==award)==(original_price==now)
        cases.append(dict(past=original_price,now=now,remaining=remaining,service_units=units,
                          actual=gross,current_reconstruction=estimate,error=estimate-award))
    return cases

if __name__=='__main__':
    print(json.dumps(dict(corpus=audit(),simulation=accounting()),indent=2,sort_keys=True))
