"""Necessary conditions for simple payback. Python 3 standard library."""
from decimal import Decimal as D
from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parents[2]
db = sqlite3.connect((root / "raw/award.db").as_uri() + "?mode=ro", uri=True)
aim, report, digest = db.execute(
    "SELECT aim, outcome, digest FROM awards WHERE id = '1534668'"
).fetchone()
assert digest == "1e3e621665c6c9436bbfc737811c29eddd7be994dabad01362dab001014485c7"
assert "4.5 year" in aim
for phrase in ["2.5 KW", "7.5 %", "$4000, $3300 and $2800", "excluding the cost of any heat source",
               "around a year", "2 KW orbiting", "internal volumetric and mechanical losses"]:
    assert phrase in report

kwe = D("2.5")  # design case, assume delivered net electric output
hours = D(8760)
costs = {1000: 4000, 5000: 3300, 10000: 2800}
energy = hours*kwe
assert energy == 21900
print("kW heat at predicted efficiency:", kwe/D(".075"))
print("units, cost, min $/kWh for 1 y at full availability, operating hours required at $0.15, at $0.20")
for units, cost in costs.items():
    print(units, cost, round(cost/energy, 6), round(cost/kwe/D(".15"), 1), cost/kwe/D(".20"))
for price in map(D, [".10", ".15", ".20"]):
    print("price", price, "1 y electric value at 100%:", energy*price,
          "4.5 y electric value at illustrative 20%:", energy*price*D(".20")*D("4.5"))
assert energy*D(".10") < min(costs.values())
assert energy*D(".20") > max(costs.values())
assert (D("2800") / (kwe*D(".20"))) == 5600
