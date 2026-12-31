"""Recheck the grant chain, issuer text and placement arithmetic. No contact data."""
import hashlib, json, re, sqlite3, urllib.request
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PINS={
    'K23': ('fabianslo108/manager_sentiment/1a8f6a6095780c9bfc1f5282327491cf3b41893f/batch_work/batch_008/input/2023/11/10-K/20231116_10-K_edgar_data_56978_0000056978-23-000172.txt','5e0043895ea2fedb9ac0368780ebd60eb00bd67fae7b86587f4d83511e8f4e60'),
    'Q': ('fabianslo108/manager_sentiment/1a8f6a6095780c9bfc1f5282327491cf3b41893f/batch_work/batch_004/input/2021/02/10-Q/20210205_10-Q_edgar_data_56978_0000056978-21-000028.txt','2fe5357977e807bf6cfd0a2836762db7a97c300dbf990f42bc37f02bb670a2d3'),
    'K': ('n3wang/ranw_custom/cb5017c751e21d8931c40bddaa98015fca11e16d/TKzip/Q4/20211118_10-K_edgar_data_56978_0000056978-21-000153.txt','279842c731cc6bcfa57dca662051ef76c12286b4042a64778674d6bd47f3681d')
}
def filing(key):
    path,sha=PINS[key]
    cache=HERE/'raw'/Path(path).name
    if cache.exists():b=cache.read_bytes()
    else:
        with urllib.request.urlopen('https://raw.githubusercontent.com/'+path,timeout=25) as r:b=r.read()
    assert hashlib.sha256(b).hexdigest()==sha
    if not cache.exists():
        cache.parent.mkdir(exist_ok=True)
        cache.write_bytes(b)
    return b.decode('utf8').split('\n')

def main():
    db=sqlite3.connect((ROOT/'raw/award.db').as_uri()+'?mode=ro',uri=True)
    q='"Kulicke" OR "Uniqarta" OR "SelfArray" OR "Laser Enabled Advanced Placement" OR "laser enabled advanced packaging"'
    records={}
    for k,y,t,a,o,h in db.execute('select id,yr,a.title,a.aim,a.outcome,digest from ft join awards a on a.rowid=ft.rowid where ft match ? order by id',(q,)):
        records[k]=dict(path=f'{y}/{k}.json',digest=h,title=t)
        if k=='1745903':
            assert '>50M units/hour' in a and '85 million units/hour' in o and 'four thousand pixel' in a
        if k=='1926881':
            assert '100 M units per hour' in a and 'January 19, 2021' in o and 'terminated' in o
        if k=='1632387':
            assert '1000 die/second' in o
    assert set(records)=={'1519514','1621960','1632387','1745903','1758627','1926881'}
    def norm(k):return re.findall('[a-z0-9]+',records[k]['title'].lower().split(':',1)[1])
    assert norm('1621960')==norm('1758627')
    assert norm('1745903')!=norm('1926881')
    assert ['microled' if x=='led' else x for x in norm('1745903')]==norm('1926881')
    annual=filing('K')
    for line in (annual[162],filing('Q')[385]):
        assert 'January 19, 2021' in line and 'wholly-owned subsidiary' in line and 'Uniqarta' in line
    assert 'LUMINEX' in annual[204] and 'fiscal 2019' in annual[204]
    later=filing('K23')[180]
    assert all(k in later for k in ['LUMINEX', 'August 8, 2023', 'Taiwan Surface Mounting Technology'])
    # Per-die placement alone, no rework, no overhead.
    rates=[]
    for n in [1,3]:
        per_hour=85_000_000
        rate=dict(dies_per_pixel=n,seconds_4000=4000*n*3600/per_hour,
                  seconds_FHD=1920*1080*n*3600/per_hour,
                  required_rate_FHD_one_minute=1920*1080*n*60)
        assert rate['seconds_4000']<1 and rate['seconds_FHD']>60
        rates.append(rate)
    data=dict(query=q,records=records,rate_85M_h=rates,mini_per_hour=1000*3600)
    (HERE/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(rates)
if __name__=='__main__':main()
