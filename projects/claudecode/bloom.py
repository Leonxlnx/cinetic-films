"""Independent rising-tip velocities under the first moving insertion point."""
from proofs import *
import opening

PEAKS=np.asarray(readjson('wave/record.json')['peaks'])
CELLS=162.5+np.arange(320)*5.
CHOICES=(False,(.215,9),(.304,13),(.388,17))

def measure(f,profile=None):
    b,fade,shift=opening.bloom_profile(f,profile)
    head=opening.catch(f)+shift
    progress=np.clip((b-np.abs(CELLS-head))/fade,.0,1.)
    live=progress*progress*(3.-2.*progress)
    height=live+np.sin(pi*live)*.15
    return PEAKS*np.expand_dims(height*201.,axis=1)

def fastest(f):
    velocity=(measure(f+.125)-measure(f-.125))/.25
    row,column=np.unravel_index(abs(velocity).argmax(),velocity.shape)
    sign=1 if column else -1
    x=CELLS[row]
    y=553.6+measure(f)[row,column]*sign
    return float(velocity[row,column]*sign),float(x),float(y),int(row)

def compare(tag):
    data=[]
    for f in np.arange(300.,325.,.125):
        data.append((f,*fastest(f)))
    v=np.asarray(data)
    np.savetxt('test/'+tag+'.csv',v,delimiter=',',fmt='%.5f',header='f,velocity,x,y,column')
    print('peak',v[np.argmax(abs(v[:,1]))].round(1))
    c=Canvas(W)
    a=Spectrum(c)
    crops=[]
    whole=[]
    estimates=[]
    for f in (304,309,313,318):
        guard.budget(ROOT,10)
        value,xx,yy,j=fastest(f)
        x=int(round(clamp(xx,171.,W-171.)))
        y=int(round(clamp(yy,90.,H-90.)))
        print('art position',f,'study point',x,y,'motion',round(value,2))
        for setpoint in CHOICES:
            c.start(f)
            opening.request(c,a,f,study=setpoint)
            img=c.image()
            piece=img.crop((x-171,y-90,x+171,y+90))
            crops.append(piece)
            levels=np.asarray(piece.convert('L'),dtype='f4')
            work=np.gradient(levels,axis=0)
            estimates.append(dict(f=f,q=setpoint,value=value,y=yy,x=xx,
                energy=round(float(np.mean(abs(work))),3),
                peak=round(float(np.quantile(abs(work),.997)),3)))
            whole.append(img.resize((336,189),Image.Resampling.LANCZOS))
    exportjson('test/'+tag+'.json',estimates)
    make_grid(crops,4).save('proof/'+tag+'-native.png',compress_level=2)
    make_grid(whole,4).save('proof/'+tag+'-screen.jpg',quality=97,subsampling=0)
    c.gpu()
    c.release()
if __name__=='__main__':compare(sys.argv[1])

