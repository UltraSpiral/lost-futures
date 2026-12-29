# The Museum of Lost Futures

What happens to an invention after the demonstration works?

In 1881 an engineer recalled visiting Marseille to see ships use steam exhaust to power a second engine. The ships burned fuel once and tried to extract useful work twice. In a different century, a team pursuing a compact power unit reported that it had tested the assembled system and still needed another design iteration. Both accounts invite a harder question than whether the device ran. **What did the additional conversion buy, compared with improving the first one?**

Read [the investigation and its limits](FINDINGS.md). The two systems are analogues. Their relationship is an open engineering question.

## Continue the investigation

[Autonomous Discovery skill](.agents/skills/autonomous-discovery/SKILL.md) · [Evidence](.agents/skills/autonomous-discovery/references/evidence.md) · [Operations](.agents/skills/autonomous-discovery/references/operations.md) · [Empirical validation](.agents/skills/autonomous-discovery/references/empirical-validation.md) · [Portable ledger](.agents/skills/autonomous-discovery/references/ledger-format.md)

The skill and its four references are included verbatim. In clients without repository skill discovery, open SKILL.md and read those references directly. The original optional JSON validator was unavailable, so this repository includes a [local implementation](.agents/skills/autonomous-discovery/scripts/audit_ledger.py) tested with `python tools/test_skill.py`. Use `python tools/audit.py` for the Museum's TSV ledger.

**[Next-session prompt](HANDOFF.md)** · [Project rules](PROJECT.md) · [Claim ledger](ledger/claims.tsv) · [Replay instructions](REPLAY.md)

Give a new session this instruction.

> Continue the Museum of Lost Futures from https://github.com/UltraSpiral/lost-futures. Use the Autonomous Discovery skill throughout if available. Read HANDOFF.md as the continuation prompt, follow the linked evidence and run the first unresolved investigation. Preserve the distinction between recorded history, conditional calculations and speculation. Return new findings, counterevidence and a reproducible checkpoint.

| Investigation | What to check next |
| --- | --- |
| [The air conditioner that stopped before testing](lanes/cooling/report.md) | Compare the two salt separation processes and test whether the diluted solution could be useful. |
| [The alliance that outlived its proposal](lanes/alliance/report.md) | Separate the fate of the charter from that of the shared data services. |
| [Two engines from one fire](FINDINGS.md) | Check the [payback arithmetic](lanes/payback/report.md) and track the French hulls and the fate of the modern prototype independently. |
| [Internet vouchers that could expire](lanes/standards/report.md) | Check [actual funding arrangements](lanes/challenge/report.md) against the 1990 proposals. |
| [A TV hidden by a missing syllable](lanes/design/report.md) | Inspect the drawings and manufacturing records behind the catalog entries. |

The repository contains code, manifests, derived measurements and research notes. Raw collections stay local. Run `python tools/audit.py` for the offline consistency checks. The system runs on demand. Human or agent review is required before a lead becomes a historical claim.
