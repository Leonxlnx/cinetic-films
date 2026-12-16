"""Clock cost of isolated, unrelated key poses. This script never emits sequences."""
from touch import *
def bench(width,scale,sub,detail=1):
    samples0=[17,36,74,92,124,187,209,279,316,374,418,467,547,613,627,663,705,748,808,885,927,948,966,1014,1059,1118,1240,1311,1440,1543,1641,1745,1837,1920,1945,1978,2030,2090,2146,2181,2219]
    l=Test(width,scale,detail)
    l.cut=portrait
    # Compile before measuring key positions.
    for f in (2030,1837,707,945):
        room()
        l.frame(samples(f,1))
    costs={}
    for f in samples0:
        room()
        start=time.perf_counter()
        buf=l.frame(samples(f,sub))
        elapsed=time.perf_counter()-start
        costs[f]=elapsed
    d=np.array(list(costs.values()))
    print('key poses',width,scale,sub,len(d),'sec/projected',round(d.mean()*2700,1),'sec mean p50 p90 max',*[round(float(x),4)for x in [d.mean(),*np.percentile(d,[50,90,100])]])
    print('top',[(f,round(dt,4))for f,dt in sorted(costs.items(), key=lambda x:-x[1])[:9]])
    print('memory',l.alloc,'bytes')
    save(SEE/f'positions-{width}-{sub}.json',dict(width=width,scale=scale,count=sub,cost=costs,budget=l.alloc))
    l.gl.finish()
    l.gl.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--scale',type=float,default=1.15)
    p.add_argument('--sub',type=int,default=3)
    p.add_argument('--detail',type=int,default=1)
    args=p.parse_args()
    bench(args.width,args.scale,args.sub,args.detail)
