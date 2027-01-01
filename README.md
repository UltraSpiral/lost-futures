# The Museum of Lost Futures

What happens to an invention after the demonstration works?

In 1881 an engineer recalled visiting Marseille to see ships use steam exhaust to power a second engine. The ships burned fuel once and tried to extract useful work twice. In a different century, a team pursuing a compact power unit reported that it had tested the assembled system and still needed another design iteration. Both accounts invite a harder question than whether the device ran. **What did the additional conversion buy, compared with improving the first one?**

Read [the investigation and its limits](FINDINGS.md). The two systems are analogues. Their relationship is an open engineering question.

## New investigations

**[The classroom wired for touch](lanes/touch/report.md)** An 1886 article proposed sending the same letter to every pupil’s palm. We recovered the diagram and tested its arrangement on eight school readers. What separates “time she” from “times he” when all you feel is seven letters?

**[What survived the grant?](lanes/road/report.md)** A federal maintenance description offers a clue that a package imager reached customers. A [cancellation in a display equipment filing](lanes/displays/report.md) shows why a product name matters.

**[Could broadband be painted onto a road?](lanes/fiber/report.md)** A raised strip of fiber, a shallow cut and a replaceable cable all appear in the history of the same grant program. The distinction matters when a road is resurfaced.

**[A one-minute display](lanes/led/report.md)** One team switched from magnets to an elastic stamp. Another had its laser-transfer grant terminated after a sale. Follow the [search that connected them](lanes/turns/report.md).

**[The address that moved twice](lanes/fax_move/report.md)** A 1994 office move left two versions of an Internet fax address circulating for months. A [fax cooperative](lanes/public_services/report.md) had proposed paying for calls with ads on the cover sheet.

## Continue the investigation

[Autonomous Discovery skill](.agents/skills/autonomous-discovery/SKILL.md) · [Evidence](.agents/skills/autonomous-discovery/references/evidence.md) · [Operations](.agents/skills/autonomous-discovery/references/operations.md) · [Empirical validation](.agents/skills/autonomous-discovery/references/empirical-validation.md) · [Portable ledger](.agents/skills/autonomous-discovery/references/ledger-format.md)

The skill and its four references are included verbatim. In clients without repository skill discovery, open SKILL.md and read those references directly. The original optional JSON validator was unavailable, so this repository includes a [local implementation](.agents/skills/autonomous-discovery/scripts/audit_ledger.py) tested with `python tools/test_skill.py`. Use `python tools/audit.py` for the Museum's TSV ledger.

**[Next-session prompt](HANDOFF.md)** · [Project rules](PROJECT.md) · [Claim ledger](ledger/claims.tsv) · [Replay instructions](REPLAY.md)

Give a new session this instruction.

> Continue the Museum of Lost Futures from https://github.com/UltraSpiral/lost-futures. Use the Autonomous Discovery skill throughout if available. Read HANDOFF.md as the continuation prompt, follow the linked evidence and run the first unresolved investigation. Preserve the distinction between recorded history, conditional calculations and speculation. Return new findings, counterevidence and a reproducible checkpoint.

| Investigation | What to check next |
| --- | --- |
| [Portable water from a solar press](lanes/sun/report.md) | Find measured condensate output for the proposed backpack apparatus. |
| [When can outdoor air recharge a cooling system?](lanes/weather/report.md) | Match hourly solution temperature and humidity to actual cooling demand. |
| [How much salt goes with the water?](lanes/membranes/report.md) | Identify the product stream, units and recycle paths. |
| [The air conditioner that stopped before testing](lanes/cooling/report.md) | Compare the two salt separation processes and test whether the diluted solution could be useful. |
| [The alliance that outlived its proposal](lanes/alliance/report.md) | Separate the fate of the charter from that of the shared data services. |
| [Two engines from one fire](FINDINGS.md) | Check the [payback arithmetic](lanes/payback/report.md) and track the French hulls and the fate of the modern prototype independently. |
| [Internet vouchers that could expire](lanes/standards/report.md) | Check [actual funding arrangements](lanes/challenge/report.md) against the 1990 proposals. |
| [A TV hidden by a missing syllable](lanes/design/report.md) | Inspect the drawings and manufacturing records behind the catalog entries. |

After [building the award index](REPLAY.md), run `python tools/trace.py 1758627` to follow uncommon phrases into related projects. The repository contains code, manifests, derived measurements and research notes. Raw collections stay local. Run `python tools/audit.py` for the offline consistency checks. The system runs on demand. Human or agent review is required before a lead becomes a historical claim.
