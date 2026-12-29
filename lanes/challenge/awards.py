"""Scan the pinned archive without extracting files or retaining personal fields."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "raw/Part1.zip"
REV = "1803f0a11f69e4c46ec4c4991d0c867328d12142"
URL = f"https://raw.githubusercontent.com/fsaudm/NSF_Research_Awards_Abstracts/{REV}/Part1.zip"
SHA256 = "eae8fb3427de3ba3c73eab7835511def703f73e2c21a3247fc9dd01190409e38"
PATTERNS = {
    "access": r"\b(?:internet|nsf[ -]?net|nren|nysernet|midnet|backbone|inter[ -]?regional connectivity)\b|NSF Program : 409[01]\b",
    "voucher": r"\bvouch(?:er|ers|ering)\b",
    "related": r"\b(?:food[ -]?stamps?|redeem\w*|redemption|coupons?|reimburs\w*|discounts?|credits?)\b",
    "solicitation": r"\b93[ -]52\b",
    "handover": r"\b(?:full cost|subsid\w*|self[ -]?sustain\w*|start[ -]?up fees?|long[ -]?term maintenance costs|dues structure|taper\w*|phase[ -]?out)\b",
}
FOCUS = {"9020774", "9109359", "9321082", "9402568", "9407795", "9320649", "9413333"}

def main():
    if not ARCHIVE.exists():
        ARCHIVE.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(URL, timeout=90) as response:
            archive = response.read(68040343)
        if hashlib.sha256(archive).hexdigest() != SHA256:
            raise ValueError("unexpected response")
        ARCHIVE.write_bytes(archive)
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != SHA256:
        raise ValueError("wrong input")
    partitions, suffix, counts, programs, tags, focus = Counter(), Counter(), Counter(), Counter(), {}, {}
    ids = set()
    flagged, agreements, sunset = {}, [], []
    patterns = {k: re.compile(v, re.I) for k,v in PATTERNS.items()}
    with zipfile.ZipFile(ARCHIVE) as z:
        for entry in z.infolist():
            path = entry.filename
            suffix['dir' if entry.is_dir() else Path(path).suffix] += 1
            if not path.endswith('.txt'):
                continue
            name = Path(path).stem
            key = name.removeprefix('a')
            if key in ids:
                raise ValueError('duplicate file ID '+key)
            ids.add(key)
            partitions[path.split('/')[1]] += 1
            text = ' '.join(z.read(entry).decode('latin-1').split())
            counts["all"] += 1
            if f'Award Number: {key} ' not in text:
                counts['number_mismatch_or_missing'] += 1
                flagged.setdefault(key, []).append('number')
            if not text.partition("Abstract :")[2].strip():
                counts['no_parseable_abstract'] += 1
                flagged.setdefault(key, []).append('abstract')
            hits = [k for k, p in patterns.items() if p.search(text)]
            counts.update(hits)
            if 'solicitation' in hits and "Award Instr.: Cooperative Agreement" in text:
                agreements.append(key)
                if re.search(r"anticipated duration.{0,24}\b(?:four|4) years", text, re.I):
                    sunset.append(key)
            if 'access' in hits:
                if key in flagged:
                    flagged[key].append('access')
                counts.update('access+'+k for k in hits if k!='access')
                programs[text.partition("NSF Program : ")[2][:4]] += 1
                if len(hits)>1:
                    tags[key] = hits
            if key in FOCUS:
                focus[key] = {"path": path, "tags": hits}
    # Control cases selected after pilot. Regression guards, not independent labels.
    assert 'voucher' in focus['9320649']['tags'] and 'access' not in focus['9320649']['tags']
    assert 'voucher' in tags['9407795']  # known false positive in joint retrieval
    assert all('handover' in tags[key] for key in ['9020774','9109359','9402568'])
    assert 'solicitation' in tags['9321082']
    result = dict(url=URL, sha256=SHA256, entries=suffix, partitions=partitions, counts=counts,
                  access_program=programs, cases=focus, candidate_tags=tags, patterns=PATTERNS,
                  flag_ids=flagged, flagged_multi_hits=[k for k in flagged if k in tags],
                  solicitation_agreements=agreements, anticipated_four_years=sunset)
    (ROOT / 'scan.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(partitions, suffix, counts)
    for k in patterns:
        if k!='access': print(k,sorted(key for key, hit in tags.items() if k in hit))

if __name__ == '__main__':
    main()
