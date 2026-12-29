"""Conditional pressures and lost-work screen. Run after tools/cycle.py."""
from pathlib import Path
import json

import CoolProp
from CoolProp.CoolProp import PropsSI

data = json.loads((Path(__file__).resolve().parents[2] / 'results/cycle.json').read_text())
assert data['CoolProp'] == CoolProp.__version__
p = 101325 * (1 - 22 * 25.4 / 760)  # 760 mmHg per atmosphere
pe = 101325 + 15 * .45359237 * 9.80665 / .0254**2
assert abs(p - data['base']['steam_Pa']) < .1
assert abs(pe - data['base']['ether_Pa']) < .1
te = PropsSI('T', 'P', pe, 'Q', 1, 'DiethylEther')
tw = PropsSI('T', 'P', p, 'Q', 1, 'Water')
assert abs(tw-te-data['base']['gap_K']) < .001

# Fixed total pressure and ideal partial pressures, no boiling-point alteration.
for approach in [0, 5, 10]:
    pw = PropsSI('P','T',te+approach,'Q',1,'Water')
    print(f'Approach {approach} K, allowable noncondensable pressure {(p-pw)/1000:.3f} kPa')

for tc in [20, 30, 40]:
    # Assume a kilogram of saturated dry steam arrives at the reported pressure.
    # Compare latent heat fed to an ether engine with a further isentropic
    # expansion of that steam to the saturation pressure of the same cold end.
    T = tc + 273.15
    h = lambda t,q: PropsSI('H','T',t,'Q',q,'Water')
    s = lambda t,q: PropsSI('S','T',t,'Q',q,'Water')
    x = (s(tw,1)-s(T,0))/(s(T,1)-s(T,0))
    assert 0 < x < 1
    water_work = h(tw,1) - x*h(T,1) - (1-x)*h(T,0)
    vapor = next(r for r in data['comparison'] if r['condense_C']==tc and r['fluid']=='DiethylEther')
    ether_work = (h(tw,1)-h(tw,0))*vapor['ideal_net_fraction']
    emax = (h(tw,1)-h(tw,0))*(1-T/te)
    assert 0 < ether_work < emax
    print(f'{tc} C: steam quality {x:.4f}, steam additional gross {water_work/1000:.2f}, '
          f'ether net {ether_work/1000:.2f}, ether Carnot {emax/1000:.2f} kJ/kg steam')
    # The difference includes the value of a warmer liquid return in the
    # ether arrangement. Value liquid stream availability relative to T.
    delta_return = h(tw,0) - h(T,0) - T*(s(tw,0)-s(T,0))
    latent_exergy = (h(tw,1)-h(tw,0))*(1-T/tw)
    assert abs(water_work-delta_return-latent_exergy) < .1
    print(f'Return availability difference {delta_return/1000:.2f}, latent '
          f'exergy {latent_exergy/1000:.2f}, thermal approach loss at least '
          f'{(latent_exergy-emax)/1000:.2f} kJ/kg steam')
