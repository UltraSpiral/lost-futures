# Replay and inspect

Use Python 3.12, SQLite with FTS5, curl and the repository root as working directory. The first command needs no downloads. All other groups are optional and independent unless noted. Allow several GB of local disk for all caches. GitHub mirrors supply the bytes, not extra evidence. No secrets are required for the pinned public files. A fresh GitHub repository survey uses an authenticated gh CLI. Preserve original manifests, work in a copy for new snapshots and investigate changed hashes. No downloaded source code is executed by the miners.

```sh
python tools/audit.py
```

## Award narratives

```sh
python tools/awards.py index
python tools/awards.py show 1534668 1541022
python tools/awards.py '"organic rankine"'
python tools/awards.py '"Air Squared" OR "CORC" OR "organic ranking" OR "organic rankine"'
python tools/awards.py 'aim:(prototype OR pilot) AND outcome:("not commercially" OR "not economically" OR "not viable" OR abandoned OR "proved infeasible")'
```

Skip index if raw/award.db already exists and matches results/awards.json. Fields are title, aim, outcome. The parser strips HTML from the public narratives and never extracts archive members to arbitrary paths. Open source JSON to check details. `show` includes the SHA-256 of each source record. Directory years and missing narratives are unreliable as lifecycle evidence.

## Engineering texts and physical checks

```sh
python tools/collect.py
python tools/follow.py
python tools/mine.py
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/cycle.py
python lanes/challenge/countercheck.py
```

Read cached raw/<ebook>.txt using tools/collect.py read(), UTF-8 then Latin-1. Git blob and SHA-256 checks apply. The 90-issue manifest fixes the study sample. The search flag survey only refreshes raw/search1.json when the manifest exists. Rank and preview windows go to ignored results/leads.csv. The original cloud run used PYTHONPATH=raw/lib for CoolProp.

## Standards, independent challenge and design

```sh
python lanes/challenge/awards.py
(cd lanes/standards && mkdir -p raw && python mine.py && python check.py > raw/check.new && diff -u check.json raw/check.new && python traffic.py > raw/traffic.new && diff -u traffic.csv raw/traffic.new)
(cd lanes/design && python mine.py index && python study.py && python check_clipping.py)
python tools/clips.py
python tools/audit.py
```

Read lane reports for full query families, controls and exceptions. Rebuilding indexes replaces derived tables. Avoid running writers concurrently on the same database. A passing audit guards structure, arithmetic and snapshot invariants. It cannot establish historical truth.

## Second cycle

After building raw/award.db and retaining raw/nsf.tar.gz, run the following from the repository root.

```sh
python tools/sponsor.py
python lanes/payback/check.py
python lanes/alliance/probe.py
python lanes/cooling/probe.py
python tools/test_skill.py
```

The sponsor scan checks all JSON fields for spelling and equipment variants, including fields outside the original text index. The output records only matched terms and field names. The cooling probe downloads four pinned JSON files once to verify the metadata and compares investigator IDs without exporting them.
