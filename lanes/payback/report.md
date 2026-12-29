# Air Squared • would one year test the solar promise?

**Contradicted as a like-for-like reading.** The 4.5 years in the aim concern distributed solar thermal generation without government incentives. The later “around a year” applies to an application that needs no heat-source hardware, such as waste heat recovery. It follows estimates at hypothetical production volumes. The report does not describe a 3.5-year reduction in observed payback for the same installation. Different hours of operation and thermal credits could matter as much as the change in capital cost.

**Evidence.** On 2026-12-29 UTC I reopened [2016/1534668.json](https://github.com/siwelwerd/NSF-Awards/blob/eae892b6fa615e80842f6383742b3920517db4af/2016/1534668.json) inside the pinned archive and queried the cleaned text via `tools/awards.py`'s index. SHA-256 and regression phrases are in `check.py`. The opening sentences of `awd_abstract_narration` discuss solar, heat and hot water. In `por.por_cntn`, find “design point conditions”, “It was predicted”, “limited funding”, “Costing analysis” and “around a year”. These are **one reporting chain**, NSF-1534668. The photograph caption in that field calls a scroll expander “2 KW”. This is a component designation, insufficient to establish delivered system power or refute a design goal. The same report identifies mechanical and volumetric losses. Its 62% expander and 75% exchanger figures do not measure system efficiency.

## Test P1 • necessary conditions

Run `python3 lanes/payback/check.py` after indexing the awards. **Verified arithmetic conditional on these assumptions.** Use a 365-day year, 2.5 kW as a constant full-load delivered electric output, at most 8,760 equivalent full-load hours, no incentives, no heating credit, no financing, no additional installation or running costs and dollar-for-dollar displacement. These are hypothetical inputs. The report labels 2.5 kW and 7.5% as design/model figures. If 7.5% is net electric power divided by heat input, delivering 2.5 kW would require about 33.3 kW thermal at that condition.

For exact one-year recovery, annual electricity value must cover the unit cost. Divide cost by 21,900 kWh for the lowest break-even price under full utilization. Independently divide cost by 2.5 kW times a hypothetical $0.20/kWh for required full-load hours.

| Units manufactured | Estimate excluding heat source | Break-even $/kWh | Hours at $0.20/kWh |
|---:|---:|---:|---:|
| 1,000 | $4,000 | 0.18265 | 8,000 |
| 5,000 | $3,300 | 0.15068 | 6,600 |
| 10,000 | $2,800 | 0.12785 | 5,600 |

At $0.10/kWh even 8,760 hours earn only $2,190. At $0.20 all three cases can clear the electricity-only threshold on paper. Prices and hours are sensitivities, not observed tariffs or utilization. The threshold for exactly one year does not define “around a year”.

As a separate stress test at 20% utilization and $0.15/kWh, 4.5 years of electric output are worth $2,956.50. That leaves $156.50 after the lowest modeled unit cost. This deliberately applies the later cost schedule to a hypothetical solar case. It cannot establish the proposal's original assumptions. Useful heating may materially change the result if it actually replaces a household expense.

**Unresolved — actual economics.** The strongest challenge to the low-cost case would be metered annual net output including auxiliaries, installed cost and available waste heat hours at the stated temperature. The strongest challenge to the skeptical case would be paired avoided electric and useful heat bills without double counting. Require both before ranking solar and waste heat. A 2015–25 index search via SQLite FTS5 for `"Air Squared" OR "compact organic rankine" OR "organic ranking"` returned this record. `"organic rankine" AND (payback OR "waste heat" OR "scroll")` also matched 1722127, whose title concerns thermoelectric LNG energy recovery. These retrievals do not establish absence of a follow-on product or novelty.
