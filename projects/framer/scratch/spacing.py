"""Optical margins through the publication's final responsive change."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wrap import *
from proof import board
def screen(p,w,items):
    # The stamp group insets match the actual paths.
    x,y,a,b=items[5]
    items[5]=(x+a*150./1920.,y+a*76./1920.,a*1639./1920.,a*924./1920.)
    return np.array([(x,y,x+a,y+b) for x,y,a,b in items])
def run(stem):
    folder=S/stem
    folder.mkdir(exist_ok=True)
    stats=[]
    # Intersect 2,001 positions and their neighbors across a .49 frame shutter.
    for p in np.linspace(0.,1.,2001):
        w=spine_size(p);top=mix(142.,113.,p);bot=mix(956.,998.,p)
        rects=rectangles(p)
        items=screen(p,w,rects)
        worst=float('inf');pair=[]
        for j,(x,y,r,b) in enumerate(items):
            for k,(x1,y1,r1,b1) in enumerate(items):
                if k<=j:continue
                gap=max(x-r1,y-b1,x1-r,y1-b)
                if gap<worst:worst=gap;pair=[j,k]
        left=items[:,0].min()
        right=w-items[:,2].max()
        hi=items[:,1].min()-top
        low=bot-items[:,3].max()
        x,y,a,b=rects[6]
        stamp=rects[5][2]*71./1920.
        stats.append([float(p),float(worst),pair,float(left),float(right),float(hi),float(low),float(a),float(b),float(stamp)])
    print('minimums',flush=True)
    for k,name in zip([1,*range(3,10)],('inner','left','right','cap','footer','image width','image height','I to did')):
        row=min(stats,key=lambda s:s[k])
        print(name,round(row[0],4),round(row[k],2),row[2])
    pairs={}
    for s in stats:pairs[tuple(s[2])]=min(pairs.get(tuple(s[2]),1000.),s[1])
    print('gap by pair',[(k,round(v,1)) for k,v in pairs.items()],flush=True)
    shots=[]
    seq=[None]*2400
    for f in range(2253,2309,2):
        t=f/60
        x,y,z,p=proof_time(t)
        pic,c=sheet(400)
        phone(c,t)
        seq[f]=pixels(pic)
        shots.append(f)
    encode(folder/'reflow.jpg',board(seq,shots,4,392))
    (folder/'distances.json').write_text(json.dumps(stats))
if __name__=='__main__':run(sys.argv[1])
