"""Production shutter comparison. Select moving edge intervals, retain their clock."""
from film import *
from masterplan import SETTINGS,save
from collections import defaultdict

# Candidate minima at the native gate. Rapid changes inside a folded face
# use additional samples at identical shutter angles and exposure centres.
TEST=[
    (0,5,8),(15,20,10),(20,28,30),(28,41,46),(41,51,26),(51,80,22),(80,99,14),
    (237,249,9),(249,270,14),(270,281,10),(306,357,12),(357,369,8),
    (476,530,10),(560,601,10),(698,706,12),(706,713,22),(713,726,36),
    (726,745,28),(745,750,14),(787,834,16),(866,906,18),(928,964,22),
    (1007,1037,10),(1037,1093,12),(1093,1250,18),(1250,1304,12),
    (1331,1370,10),(1434,1472,10),(1490,1519,21),
    (1577,1590,22),(1599,1603,40),(1606,1613,26),(1613,1615,45),
    (1615,1619,96),(1619,1621,52),(1621,1624,32),(1624,1627,15),
    (1664,1695,14),(1936,1955,5),(2086,2098,4),(2110,2161,9),(2210,2332,10),
]

def estimate(out='precision',adjustment=NATIVE):
    table={}
    for start,stop,n in adjustment:
        for k in range(start,stop):table[k]=n
    data=json.loads((ROOT/'research/preflight/motion/rulings.json').read_text('utf8'))['samples']
    measured={item['frame']:item for item in data}
    path=ROOT/'research'/out
    path.mkdir(parents=True,exist_ok=True)
    records=[]
    for name,start,stop in PARTS:
        before=after=high_precision=0
        distances=[]
        for k in range(start,stop):
            n=base_samples(k,6)
            m=max(n,table.get(k,1))
            before+=n
            after+=m
            if m>20:high_precision+=m
            if k not in measured:continue
            travel=measured[k]['p95']*shutter(k)
            distances.append((k,round(travel/n,4),round(travel/m,4)))
        old=max(distances,key=lambda x:x[1]) if distances else None
        new=max(distances,key=lambda x:x[2]) if distances else None
        print(name,start,stop,before,after,old,new,flush=True)
        records.append(dict(name=name,start=start,stop=stop,base=before,total=after,fp32=high_precision,
                            old_peak=old,new_peak=new))
    values={name:sum(row[name] for row in records) for name in ('base','total','fp32')}
    print(values,flush=True)
    save(path/'workload.json',dict(units='Temporal samples at the native image size. Peak displacement per sample uses the 95th percentile of the visible positions.',
         shots=records,intervals=adjustment,totals=values))
    return records

def sample_report(out='precision'):
    path=ROOT/'research'/out
    samples=json.loads((path/'sampling.json').read_text('utf8'))
    for row in samples:
        a,b=row['old'],row['trial']
        body=[a['over8'],b['over8'],a['compact_over4'],b['compact_over4'],a['q999'],b['q999']]
        print(row['frame'],row['original'],row['proposed'],'   ',*body,'   ',row.get('storage',{}).get('mae'),flush=True)
    series=[p['seconds']/(p['original']+p['proposed']+p['reference']+p['proposed']*int('storage' in p)) for p in samples]
    return np.percentile(series,[12,50,90]).round(5).tolist()

if __name__=='__main__':
    estimate()
    if (ROOT/'research/precision/sampling.json').exists():print('Seconds / sample',sample_report())
