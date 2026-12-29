"""Conditional consistency and sensitivity checks. No vessel performance inferred."""
from itertools import product
import json
from pathlib import Path
import CoolProp
from CoolProp.CoolProp import PropsSI as prop, get_fluid_param_string as param

ATM, INHG, PSI = 101325., 3386.389, 6894.757293168
W, E, R = 'Water','DiethylEther','R134a'

def sat(fluid,p):
    return prop('T','P',p,'Q',0,fluid)

def pressures(vac=22,gauge=15,atm=ATM):
    steam=atm-vac*INHG
    ether=atm+gauge*PSI
    hot,boil=sat(W,steam),sat(E,ether)
    return dict(atm_Pa=atm,vac_inHg=vac,gauge_psi=gauge,steam_Pa=steam,ether_Pa=ether,
                hot_C=hot-273.15,boil_C=boil-273.15,gap_K=hot-boil)

def pressure(f,t):
    return prop('P','T',t,'Q',0,f)

def compare(f,th,tc):
    # Unit mass saturated vapor inlet -> isentropic expander -> saturated
    # liquid after condensation -> isentropic pump. No regeneration.
    assert th>tc
    hi,lo=pressure(f,th),pressure(f,tc)
    h1,s1=(prop(v,'T',th,'Q',1,f) for v in ('H','S'))
    h3,s3=(prop(v,'T',tc,'Q',0,f) for v in ('H','S'))
    h2=prop('H','P',lo,'S',s1,f)
    h4=prop('H','P',hi,'S',s3,f)
    work=h1-h2-(h4-h3)
    heat=h1-h4
    eta=work/heat
    carnot=1-tc/th
    assert 0<eta<carnot and hi>lo and h4>h3
    assert abs(work-(heat-(h2-h3)))<1e-6
    return dict(fluid=f,boil_C=th-273.15,condense_C=tc-273.15,high_Pa=hi,low_Pa=lo,
                net_kJ_kg=work/1000,heat_kJ_kg=heat/1000,ideal_net_fraction=eta,carnot=carnot)

def run():
    base=pressures()
    cases=[pressures(*args) for args in product([21,22,23],[14,15,16],[98000,101325,103000])]
    hot,boil=base['hot_C']+273.15,base['boil_C']+273.15
    controls=dict(water_at_1atm_C=sat(W,ATM)-273.15,ether_at_1atm_C=sat(E,ATM)-273.15,
                  reversed_gap_K=pressures(26)['gap_K'])
    assert abs(controls['water_at_1atm_C']-100)<.1
    assert abs(controls['ether_at_1atm_C']-34.6)<.3
    assert controls['reversed_gap_K']<0
    limit=(ATM-pressure(W,boil))/INHG
    assert abs(pressures(limit)['gap_K'])<1e-6
    return dict(CoolProp=CoolProp.__version__,EOS={f:param(f,'BibTeX-EOS') for f in [W,E,R]},
                R134a_class=param(R,'ASHRAE34'),R134a_GWP100_database=prop('GWP100',R),
                controls=controls,base=base,zero_gap_vacuum_inHg=limit,scenarios=cases,
                comparison=[compare(f,boil,c+273.15) for f,c in product([E,R],[20,30,40])],
                hotter_water_exhaust_limit_30C=1-303.15/hot)

if __name__=='__main__':
    result=run()
    Path('results/cycle.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['base'],result['zero_gap_vacuum_inHg'])
    print('min,max gap',*[f(r['gap_K'] for r in result['scenarios']) for f in [min,max]])
    for row in result['comparison']: print(row)
