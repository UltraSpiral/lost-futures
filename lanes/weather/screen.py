"""Illustrative evaporation-window test. Screening only, no claim of delivered heat."""
import csv, io, math, itertools, datetime
from get import HERE, MANIFEST, load

def threshold(temp,activity,delta):
    # Constant latent heat approximation to Clausius-Clapeyron, ratio in percent
    k=temp+273.15
    return 100*activity*math.exp(2440000/461.5*(1/k-1/(k+delta)))

def series(item):
    rows=csv.reader(io.StringIO(load(item).decode('latin1')))
    h=next(rows)
    for _ in range(7):next(rows)
    data=[]
    for j,row in enumerate(rows):
        date=datetime.date(2001,1,1)+datetime.timedelta(days=j//24)
        assert list(map(int,row[1:4]))==[date.month,date.day,1+j%24]
        t,dew,rh=map(float,row[6:9])
        assert -70<t<70 and -85<dew<70 and 0<=rh<=100
        data.append((date.month,t,rh))
    assert len(data)==8760
    return (h[5],h[4].split('-')[0],h[1]),data

def summary(data,activity,delta,hot=27):
    favorable=simultaneous=hot_count=peak=longest=0
    # No assumed storage level or flow rate. Count hot hours even in
    # interrupted demand, until the next opportunity. Break at month seams.
    for month,block in itertools.groupby(data,key=lambda r:r[0]):
        pending=run=0
        for _,t,rh in block:
            ok=rh<threshold(t,activity,delta)
            demand=t>=hot
            favorable+=ok
            hot_count+=demand
            simultaneous+=ok and demand
            if ok: pending=run=0
            else:
                pending+=demand
                run+=1
            peak=max(peak,pending)
            longest=max(longest,run)
    return favorable,hot_count,simultaneous,peak,longest

def check():
    assert threshold(30,.75,0)==75
    assert threshold(30,.75,-5)<75<threshold(30,.75,5)
    toy=[(1,28,75),(1,10,90),(1,28,80),(1,28,74),(1,28,80),(2,28,80)]
    assert summary(toy,.75,0)==(1,5,1,2,3)
    assert summary([(1,28,20)]*3,.75,0)==(3,3,3,0,0)

if __name__=='__main__':
    check()
    with (HERE/'hours.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('station edition name activity delta_K hot_C favorable hot simultaneous max_hot_gap max_gap'.split())
        for item in MANIFEST['files']:
            key,data=series(item)
            earlier=0
            for aw in [.60,.75,.90]:
                for dt in [-5,0,5]:
                    for hot in [25,27,30]:
                        ans=summary(data,aw,dt,hot)
                        w.writerow([*key,aw,dt,hot,*ans])
                        if dt==0 and hot==27:
                            assert ans[0]>=earlier
                            earlier=ans[0]
                            if aw==.75: print(*key,*ans)
