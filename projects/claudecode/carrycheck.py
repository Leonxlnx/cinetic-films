"""Independent positions of the number, sign and line when the edit goes through."""
from proofs import *
from approval import *
import gc

WIDTHS=(.0,.191,.284,.381)
PICKS=(1115,1121,1127,1136)

def ink(t,fraction):
    x,y,em,_=part(t,'call')
    return x+em*UNIT*32.*fraction,y

def travel(tag):
    rows=[]
    for f in np.arange(1109.,1146.,.125):
        bed=part(f,'bed')
        stamp=part(f,'call')
        sign=part(f,'sign')
        letter=printed_advance(f,'call')
        distances=[]
        for i in (.125,.33,.68,.94):
            world=ink(f,i)
            target=letter.at(*world)
            actual=movement(lambda q:ink(q,i),f,WINDOW)
            difference=hypot(actual[0]-target[0],actual[1]-target[1])
            assert difference<1.e-5
            distances.append(target)
        first,last=distances[0],distances[-1]
        discrepancy=abs(last[0]-first[0])
        which=velocity(stripe_y,f,1.)
        # Estimate un-inked margin under the title of the following receipt.
        h=bed[3]
        band=velocity(stripe_y,f,WINDOW)
        head=stamp[1]-.5*(h+abs(band))
        pl=updated_pose(f)
        gap=head-pl(.0,472.5)[1]
        shadow=sign[0]-bed[0]
        rows.append((f,which,first[0],last[0],first[1],discrepancy,shadow,gap))
    data=np.asarray(rows)
    np.savetxt('test/'+tag+'.csv',data,delimiter=',',fmt='%.4f',
        header='f,speed_y,left_dx,right_dx,dy,spread,plus_inset,remaining')
    for idx in (1,5):
        peak=data[data[:,idx].argmax()]
        print('fastest',peak.round(2).tolist())

def check(tag):
    travel(tag)
    c=Canvas(W)
    paper=[]
    cards=[]
    data=[]
    for f in PICKS:
        guard.budget(ROOT,10)
        x,y=ink(f,.77 if f!=1136 else .29)
        x,y=int(round(x)),int(round(y))
        for window in WIDTHS:
            c.start(f)
            follow(c,None,f,window)
            img=c.image()
            swatch=img.crop((x-182,y-70,x+182,y+70))
            cards.append(swatch)
            paper.append(img.resize((352,198),Image.Resampling.LANCZOS))
            levels=np.asarray(swatch.convert('L'),dtype='f4')
            dx=np.mean(abs(np.diff(levels,axis=1)))
            dy=np.mean(abs(np.diff(levels,axis=0)))
            data.append(dict(f=f,x=x,y=y,window=window,mean=round(float(levels.mean()),2),
                high=int(np.quantile(levels,.995)),gradient=[round(float(t),3) for t in (dx,dy)]))
    exportjson('test/'+tag+'.json',data)
    make_grid(cards,4).save('proof/'+tag+'-native.png',compress_level=2)
    make_grid(paper,4).save('proof/'+tag+'-screen.png',compress_level=2)
    print([round(q['high']) for q in data])
    c.gpu()
    c.release()
    del c
    gc.collect()

if __name__=='__main__':check(sys.argv[1])

