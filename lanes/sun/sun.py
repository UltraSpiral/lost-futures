"""Reproduce the solar case. Python 3.12+. No network or nonstandard packages."""
import argparse, json, math, re, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import awards
import collect

QUERIES = {
    'context': 'solar AND (distill* OR desalina* OR "water purification") AND (portable OR offgrid OR modular OR "off grid" OR small OR remote OR rural)',
    'reported': 'outcome:solar AND outcome:(distillation OR desalination OR "water purification")',
    'related': 'SolarMEMD OR SolMem OR NESMD OR "multi effects membrane distillation" OR "multi effect membrane distillation"',
    'unit': 'outcome: (("one sun" OR "1 sun") AND ("solar" OR sunlight))',
    'gain': 'outcome:(solar AND (GOR OR "gain output ratio" OR "gained output ratio"))',
    'portable': '((portable OR "suitcase" OR lightweight OR "backpack" OR "back pack") AND (desalin* OR "solar still" OR "water distillation" OR "solar purification"))',
    'field': '"field portable" AND ("drinking water" OR "water purification")',
    'still': '"Sunny Clean Water" OR "solar still" OR "solar stills" OR "solar water distillation"',
}
HIST = r"\b(?:pifre|mouchot|mouchou|mouchon|rougaumond|soleil journal|solar (?:motor|still|engine|heat)|sun motor)\b"

def coverage():
    assert Path.cwd() == ROOT, 'Run --scan from repository root'
    rows=json.loads(Path('results/corpus.json').read_text())
    hits={}
    for row in rows:
        lines=collect.read(row).split('\n')
        if row['id']=='8559':
            text=' '.join(lines[3416:3419])
            assert 'two and one-half quarts an hour' in ' '.join(text.split())
            assert 'four gallons a day' in text and 'distillation or ebullition' in text
        found=[i for i,line in enumerate(lines,1) if re.search(HIST,line,re.I)]
        if found: hits[row['id']]=found
    assert 3412 in hits['8559'] and 448 in hits['11647']
    db=sqlite3.connect('file:raw/award.db?mode=ro', uri=True)
    results={q:[oid for oid,_,_,_ in awards.query(db,v)] for q,v in QUERIES.items()}
    assert '2036470' in results['reported'] and '1745846' in results['still']
    assert '1932968' in results['unit']
    assert '1640226' in results['portable']
    sources={}
    for oid,year,sha in db.execute("select id,yr,digest from awards where id in ('2036470','1745846','1932968','1929972','1640226','2524306') order by id"):
        sources[oid]=dict(sha256=sha,url=f'https://github.com/siwelwerd/NSF-Awards/blob/{awards.REV}/{year}/{oid}.json')
    for oid, marker in [('2036470','0.746'),('1745846','Aquamate'),('1929972','219 customer interviews'),('1640226','110 customer discovery interviews')]:
        report=db.execute('select outcome from awards where id=?',(oid,)).fetchone()[0]
        assert marker in report
    aim,outcome=db.execute("select aim,outcome from awards where id='2036470'").fetchone()
    assert 'factor of 5' in aim
    assert all(s in outcome for s in ('at least a 300% increase','ratio of 2.5','3.42','0.746'))
    assert len(sources)==6
    return dict(history=dict(n=len(rows),line_hits=hits),awards=dict(
        n=db.execute('select count(*) from awards').fetchone()[0], hits=results,sources=sources))

def physical():
    # Water density 1 kg/L. Approximate heat capacity and vaporization at 100 C.
    cp=4.18  # kJ/kg/K
    latent=2257  # kJ/kg
    qph=2.5
    daily=4
    size=[]
    for label,gallon in [('US liquid',3.785411784),('imperial',4.54609)]:
        mass=qph/4*gallon
        hours=daily*gallon/mass
        assert math.isclose(hours,6.4)
        for t in (10,20,30):
            sensible=cp*(100-t)
            for mode,energy in [('reach boiling point',sensible),('vaporize',sensible+latent)]:
                kw=mass*energy/3600
                assert math.isclose(kw*hours,daily*gallon*energy/3600)
                size.append(dict(gallon=label,temperature_C=t,mode=mode,
                    kg_per_hour=round(mass,5),useful_kW=round(kw,5),
                    useful_kWh_day=round(kw*hours,5),
                    aperture_m2_at_1kW_m2_no_losses=round(kw,5),
                    aperture_m2_at_0_8kW_m2_and_50_percent_net=round(kw/0.4,5)))
    ratio=1+latent/(80*cp)
    # Historical cross-check, Fahrenheit rise and latent heat in Btu/lb.
    assert abs(ratio/(1+970.4/(212-68))-1)<0.002
    assert abs(ratio/(1+537/80)-1)<0.01
    gain=3.42/0.746
    lo,hi=3.415/0.7465,3.425/0.7455
    assert 4<lo<gain<hi<5
    beam=3130*(0.0254**2)
    assert math.isclose(32.61*96,3130.56)  # printed 3130, keep both readings
    return dict(reference_from_parts_m2=round(32.61*96*0.0254**2,6),reference_beam_m2=round(beam,6),hours=hours,energy_ratio_20C=round(ratio,5),cases=size,
                award_2036470=dict(ratio=round(gain,5),increase_percent=round(100*(gain-1),3),
                    rounding_envelope=[round(lo,6),round(hi,6)],
                    assumed_target_on_same_baseline=round(5*0.746,3),
                    reference_needed_for_5x_at_3_42=round(3.42/5,3)))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--scan',action='store_true',help='requires local caches in raw/')
    args=parser.parse_args()
    print(json.dumps(coverage() if args.scan else physical(),indent=2))
