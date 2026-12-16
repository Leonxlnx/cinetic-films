"""Profile disjoint native stills. Compare representative register and contour samples."""
from film import *
from PIL import Image
def compare():
    groups=[
      (0,78,26),(78,209,152),(209,325,226),(325,387,338),(387,622,581),
      (622,744,697),(744,1036,829),(1036,1118,1093),(1118,1194,1136),(1194,1391,1311),
      (1391,1542,1454),(1542,1718,1673),(1718,1998,1848),(1998,2073,2004),
      (2073,2295,2215),(2295,2362,2315),(2362,2474,2434),(2474,2540,2515),(2540,2700,2603)]
    p=Renderer()
    cv2=cv();a=Image.open(P/'screening-first.jpg')
    old=read(N/'stills-first.json')
    previous={v['frame']:(i,v['duration']) for i,v in enumerate(old)}
    results=[]
    for begin,end,f in groups:
        t=time.monotonic()
        q=p.exposed(f)
        elapsed=time.monotonic()-t
        record=dict(f=f,n=gate(f)[0],duration=round(elapsed,4))
        segment=elapsed/record['n']*sum(gate(k)[0] for k in range(begin,end))
        record.update(model=round(segment,2))
        if f in previous:
            idx,cost=previous[f]
            col,row=idx%4,idx//4
            x=2+388*col;y=2+237*row
            small=cv2.resize(q[:,:,:3],(384,216),interpolation=cv2.INTER_AREA)
            before=np.asarray(a.crop((x,y,x+384,y+216)))
            dist=np.abs(before.astype('i2')-small)
            record.update(before=cost,mae=round(float(dist.mean()),3),largest_difference=int(dist.max()))
        print(record,flush=True)
        results.append(record)
    save(N/'stills-economy.json',results)
    print('Sample estimate, excluding encoding and checks',sum(v['model'] for v in results))
if __name__=='__main__':compare()
