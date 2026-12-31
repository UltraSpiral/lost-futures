# How much does a five-degree difference matter?

A proposed refrigeration system would let the weather recharge a liquid that dries air. A design decision hidden inside that idea is how much of the heat lost during evaporation the outdoor equipment can replace. In a Miami weather file, lowering the assumed solution surface temperature 5 °C below the surrounding air cuts the number of favorable hot hours from **2,139 to 317**. In Phoenix the corresponding drop is from **3,558 to 3,510**. A design useful in one city could require a different heat source or storage strategy in another.

## A refrigeration project changed direction

**W1 · probable as project history.** [NSF 2223197](https://github.com/siwelwerd/NSF-Awards/blob/eae892b6fa615e80842f6383742b3920517db4af/2023/2223197.json) in the 2015–25 archive, abstract and outcome `por.por_cntn`, from “Our initial approach” to “off-the-shelf sorption-based cooling”. The team describes moving from direct cooling between saline pools to regenerating a sorbent for existing cooling technology. Its second accomplishment describes outdoor evaporation, passive heat recovery and a maximum evaporative wattage of 2,800 W with 96 W of driving energy. That ratio does not measure delivered refrigeration. The 1.5–5 °C chamber and 10% power targets in the abstract cannot be inferred from regenerator tests. Project self-report only. The Zephyr and Liebold membrane records concern separate projects.

## W2 · verified counts for conditional inputs

The first test asks only whether water has a vapor pressure gradient outward. Assume the ambient air in the file reaches the device unchanged and the liquid surface is in local equilibrium. With water activity a and pure-water saturation pressure p, the inequality is

    (relative humidity / 100) × p(air temperature) < a × p(surface temperature).

Equal pressures provide no driving force. A lower liquid temperature or activity can make evaporation impossible in this model. Activity 0.75 is a synthetic sensitivity point, not a claim about this apparatus or any specific salt. For equal temperatures the test reduces to RH below 75%. At 30 °C with a 25 °C surface the threshold is about 56%. We chose ≥27 °C as an illustrative hot hour, not a measured refrigeration load. A supermarket could need cooling at every hour. Both the annual and hot-hour calculations are included.

| Airport and file | Hot hours | Favorable hot hours at equal temperature | Favorable hot hours at −5 °C | Most hot hours in one unfavorable interval, equal → −5 °C |
| --- | ---: | ---: | ---: | ---: |
| Miami TMY3 | 2,670 | 2,139 | 317 | 16 → 161 |
| Miami TMY2 | 2,379 | 1,962 | 206 | 11 → 340 |
| Phoenix TMY3 | 3,558 | 3,558 | 3,510 | 0 → 13 |
| Phoenix TMY2 | 3,150 | 3,150 | 3,089 | 0 → 8 |
| Tampa TMY3 | 2,132 | 1,747 | 568 | 18 → 158 |
| Tampa TMY2 | 1,992 | 1,810 | 634 | 7 → 124 |

The last column counts hot hours even if cooler hours intervene, provided there is no favorable hour between them. Reset at month boundaries to avoid stitching weather from different years. This can truncate real intervals. An hour with even a tiny positive gradient resets the count. It cannot be assumed to refill a reservoir. Changing the activity to 0.90 or 0.60 at −5 °C changes Miami TMY3 from 317 favorable hot hours to 1,371 or 42 respectively. The temperature result does not identify actual performance.

## Reproduction, counterchecks and limits

Exploratory screen, 2026-12-31 UTC. We inspected station coverage before choosing the comparison, then selected cities for contrast. The [input manifest](inputs.json) pins all 28 files ending in TMY2.epw or TMY3.epw under [EnergyPlus weather](https://github.com/NatLabRockies/EnergyPlus/tree/cd2c04f320c500e46111da858d6a1f99deeeff6c/weather). This is an example library, not a representative US sample. The 245,280 rows are constructed typical years. TMY editions can share source observations. Compare by station code rather than a city name. Boulder, for instance, has different codes. No trend, present weather or population inference.

[screen.py](screen.py) checks month, day, hour order, missing sentinels and 8,760 records per file. Uses EPW columns 7–9 counting from 1, dry bulb °C, dew point °C and RH percent. [hours.csv](hours.csv) contains 27 scenarios per file. For off-ambient temperatures approximate the pressure ratio by integrating Clausius–Clapeyron at fixed latent heat 2.44 MJ/kg and vapor gas constant 461.5 J/(kg K). The exact equal-temperature case and constructed threshold, boundary and all-dry examples guard direction, equality and timing.

[crosscheck.py](crosscheck.py) recomputes all 84 comparisons at 27 °C threshold and activity 0.75 with CoolProp 7.2.0 water saturation properties. All RH-based hot counts agree. Substituting vapor pressure from EPW dew point changes Miami TMY3 from 2,139 to 2,173 for equal temperatures and leaves 317 at −5 °C. Dew point below 0.02 °C excluded only from that alternate calculation. Temperature, humidity and dew point can be rounded or derived from the same record. This tests internal sensitivity, not independent field replication.

**W3 · unresolved** whether passive recovery holds the liquid near air temperature and meets a given load. Cooling of a wet surface and flux are coupled. Forced offsets cannot settle the real energy balance. Seek synchronized inlet humidity, surface temperature, water activity, mass loss, recovered heat and parasitic power through a humid spell. Match those against actual hourly refrigerating demand and storage. Strong counterexample to any blanket dismissal of humid sites would be an observed warmer surface or dilute operating solution during peak hours. The mechanism merits that test even if formal project goals changed.
