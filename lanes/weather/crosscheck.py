"""Recompute warm-hour windows with pure-water EOS and with the EPW dew point."""
import csv,functools,math
import CoolProp
from CoolProp.CoolProp import PropsSI
from screen import HERE,MANIFEST,series,threshold

@functools.cache
def sat(t):
    return PropsSI('P','T',t+273.15,'Q',0,'Water')

def compare():
    assert CoolProp.__version__=='7.2.0'
    with (HERE/'check.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('station edition delta_K hot available_dew estimated_RH eos_RH eos_dew'.split())
        for item in MANIFEST['files']:
            key,data=series(item)
            from get import load
            dew=[float(r[7]) for r in list(csv.reader(load(item).decode('latin1').splitlines()))[8:]]
            for dt in [-5,0,5]:
                rows=[(t,r,h) for (_,t,r),h in zip(data,dew,strict=True) if t>=27]
                # Exclude subzero dewpoints from the liquid-only dewpoint cross-check.
                wet=[(t,r,h) for t,r,h in rows if h>=0.02]
                orig=sum(r<threshold(t,.75,dt) for t,r,h in rows)
                exact=sum(r/100*sat(t)<.75*sat(t+dt) for t,r,h in rows)
                dpsum=sum(sat(h)<.75*sat(t+dt) for t,r,h in wet)
                if dt==0: assert orig==exact
                w.writerow([*key[:2],dt,len(rows),len(wet),orig,exact,dpsum])

if __name__=='__main__':compare()
