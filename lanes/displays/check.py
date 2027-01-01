"""Check issuer text, the segment collision and the lead's provenance."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'raw/displays'
BASE = 'chiefofbrief/green_lumber/b5121e6a11a73ab2c7f40cab02c6fd313f3351c4/AI%20Watchlist%202.0/'
ANNUAL = ('fabianslo108/manager_sentiment/1a8f6a6095780c9bfc1f5282327491cf3b41893f/'
          'batch_work/batch_008/input/2023/11/10-K/20231116_10-K_edgar_data_56978_0000056978-23-000172.txt')


def read(path, digest):
    CACHE.mkdir(exist_ok=True, parents=True)
    dest = CACHE / path.split('/')[-1]
    local = ROOT / 'lanes/led/raw' / dest.name
    if dest.exists():
        data = dest.read_bytes()
    elif local.exists():
        data = local.read_bytes()
    else:
        with urlopen('https://raw.githubusercontent.com/' + path, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    if not dest.exists():
        dest.write_bytes(data)
    return [''] + data.decode().split('\n')


if __name__ == '__main__':
    yr = read(ANNUAL, '5e0043895ea2fedb9ac0368780ebd60eb00bd67fae7b86587f4d83511e8f4e60')
    assert 'PIXALUX' in yr[180] and 'LUMINEX' in yr[181]
    assert 'laser-based' in yr[181] and 'Taiwan Surface Mounting' in yr[181]
    assert 'Advanced Solutions' in yr[1231] and 'All Others' in yr[1233]
    assert all('certain advanced display' in yr[i] for i in (1231,1233))
    assert 'mini LED transfer solutions' in yr[640] and 'All Others' in yr[640]
    code = read(BASE + 'growth_sources.py', 'd72a04911e05817ad64f47d03f81d8f26c4febd71231c593f8775f8c802131c4')
    assert 'def passages(' in code[173] and 'def filing_section(' in code[572]
    filing = read(BASE + 'output/part3_growth/growth_sources/KLIC_growth_sources.md',
                  '96fc3a9944cc344bb1479f81dde09bd659e0ac9ce2c038dbfe827654c2e52943')
    assert '10-Q, period ended 2026-07-04' in filing[248]
    assert 'reimbursement from the cancellation of Project W' in filing[248]
    assert not any(name.lower() in filing[248].lower() for name in
                   ('LUMINEX', 'PIXALUX', 'LEAP', 'TSMT', 'Taiwan Surface Mounting'))
    print('PASS two display categories, Project W excerpt, no model named in excerpt')
    metadata = read('eladyesh/stock-brain/ac8445b1e25fa8885f7e417a7ed9a02fb69c93a3/'
                    'sectors/information-technology/facts/KLIC/README.md',
                    '4db252de8304b5c3862ab9d0a6cc977d48cc6ce28f9a50ad41bb6f77f178d11c')
    assert '0000056978-26-000032' in metadata[158] and '10-Q' in metadata[160]
    for date, line in [('2026-08-06', 159), ('2026-07-04', 161)]:
        assert date in metadata[line] and date in filing[236]
    print('PASS dates and accession metadata')
