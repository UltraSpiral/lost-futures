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

## Third cycle • changes after the proposal

Run from the repository root. First complete **Award narratives** above. The initial phase matcher reads raw/nsf.tar.gz once to cache organization names and effective dates in raw/phase-meta.json. The two review files are recorded judgments, so the evaluator checks citations and group counts without regenerating the judgments.

```sh
python lanes/turns/match.py
python lanes/turns/rank.py
python lanes/turns/evaluate.py
python lanes/turns/near.py
python lanes/fiber/check.py
python lanes/led/check.py
python lanes/membranes/test.py
```

Run a fresh investigation with an award ID. The default follows two levels of related awards and selects up to four neighbors at each step. Read the returned reports with `show` before treating an edge as a discovery. The baseline and revised versions use the same local FTS index. Turn up width only if the extra candidates warrant it.

```sh
python tools/trace.py 2151454 --depth 1 --width 4
python tools/awards.py show 2151454 2335500 2301488 2325126
python tools/trace.py 1758627 --depth 2 --width 4
python tools/trace_check.py
```

The CLI stores full runs in raw/trace-<ID>.json and replaces the file for that seed. Copy it before running another configuration if comparing runs. The last command recomputes all ten study graphs and stores the compact results in results/trace.json. Titles, extraction and term matching use the indexed archive. Search costs and failures are discussed in [the comparison](lanes/turns/report.md).

### Physical screens

The solar calculation alone is offline. Its corpus scan needs the engineering texts and award index. The weather replay downloads 28 pinned example files into lanes/weather/raw. The independent saturation calculation requires the CoolProp environment above.

```sh
python lanes/sun/sun.py
python lanes/sun/sun.py --scan
python lanes/weather/get.py
python lanes/weather/screen.py
python lanes/weather/crosscheck.py
```

### Public services

The RFC check needs the standards archive. The fax move check reads ten public archival files, verifies hashes and emits dates and match classes. It never contacts any historical address. See the [search log](lanes/public_services/report.md) for the initial searches. The supplemental results/internet.json records one failed text lookup for ebook 40. The PDF used instead is linked in [the move study](lanes/fax_move/report.md).

```sh
python lanes/public_services/verify.py > raw/fax-replay.json
cmp raw/fax-replay.json lanes/public_services/checks.json
python lanes/fax_move/check.py
python tools/test_skill.py
python tools/audit.py
```

## Fourth cycle

Run from the repository root on Python 3.12. The first check is offline. It reconstructs geometric means and exhaustive frequency swaps from derived pair counts. The full replay requires the 104 engineering texts, award index, network or populated caches. Skip completed prerequisites when reusing the original workspace.

```sh
python lanes/touch/replay.py
# Prerequisites on a fresh checkout
python tools/collect.py
python tools/follow.py
python tools/awards.py index
python lanes/turns/match.py
# Fourth cycle source checks
python lanes/touch/replay.py --full
python lanes/road/check.py
python lanes/displays/check.py
python tools/audit.py
python tools/test_skill.py
```

The full touch check fetches the pinned illustrated edition and 19 additional texts through gather.py. It checks the fixed A–X transcription against the recorded results, recomputes all samples and controls, and compares five award outcomes byte-for-byte with the pinned index via record hashes. Inspect raw/touch/10a.png yourself to challenge the manual reading. The early texts 1489 and 1490 have older end markers. The latter's footer calls it a First Reader even though its title page says Fourth Reader. Both are included as files and never treated as independent samples of readers.

[Search outputs](lanes/touch/search.json) store one-based line positions, zero-based offsets in cleaned grant reports, case IDs and all five query strings. The targeted grant queries use title, proposal and outcome fields. The geometric sample excludes identical adjacent letters and omits transitions touching Y or Z. Stored pair counts preserve no literary passages. The [procurement check](lanes/road/check.py) requires raw/phase-meta.json from match.py. The [filing check](lanes/displays/check.py) reads the cached or pinned extracts as text. It does not execute the downloaded extractor. The offline audit confirms snapshot consistency, not field installation, educational outcomes or corporate product identity.
