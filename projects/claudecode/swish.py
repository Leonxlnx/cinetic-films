"""Choose the shutter handoff between the contact and the turn into text."""
from proofs import *
from reader import ordinates
from turn import Approach
import turn

MODES=(None,Approach(.221,.351,394.,86.,3),turn.APPROACH,Approach(.166,.324,367.,131.,1))
CUTS=((397,1640,154),(404,510,490),(412,424,410),(420,1584,682))

def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    crops=[]
    screen=[]
    info=[]
    try:
        for i,k in enumerate(MODES):
            for f,x,y in CUTS:
                guard.budget(ROOT,10)
                c.start(f)
                turn.exposed_player(c,a,f,k)
                pic=c.image()
                detail=pic.crop((x-166,y-92,x+166,y+92))
                mobile=pic.resize((332,187),Image.Resampling.LANCZOS)
                crops.append(detail)
                screen.append(mobile)
                sample=ordinates(detail)
                gy,gx=np.gradient(sample)
                edges=np.hypot(gx,gy)
                info.append(dict(f=f,choice=i,aperture=k,
                    energy=round(float(edges.mean()),2),peak=round(float(np.quantile(edges,.99)),2)))
        for row in info:print(row['f'],row['choice'],row['energy'],row['peak'])
        make_grid(crops,4).save('proof/'+tag+'-native.png',compress_level=2)
        make_grid(screen,4).save('proof/'+tag+'-small.png',compress_level=2)
        exportjson('test/'+tag+'.json',info)
        c.gpu()
    finally:c.release()
if __name__=='__main__':study(sys.argv[1])
