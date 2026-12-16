"""Compare icon speed, ink clearance and centered type on the closing chord."""
from interface import *
from dataclasses import replace
from types import SimpleNamespace
import signature as sig
import replay

A=sig.Landing()
B=replace(A,depart=2519.,settle=2548.,field_in=2540.,field_up=2554.,margin=26.)
C=replace(A,depart=2519.,settle=2551.,pace=.479,rate=2.69,field_in=2539.,field_up=2557.,margin=28.)
D=replace(A,depart=2521.,settle=2547.,pace=.504,rate=2.245,field_in=2540.,field_up=2555.,margin=28.)
styles=(A,B,C,D)

def measure():
    c=SimpleNamespace(atlas=Atlas())
    w=sig.width(c)
    print('ink',w,sig.position(w,2598.))
    for k,item in enumerate(styles):
        sig.STYLE=item
        print(chr(65+k))
        gaps=[]
        speeds=[]
        for f in range(2500,2571):
            x,s,txt,a=sig.position(w,f)
            gap=txt-.5*w-x-.5*s
            speed=velocity(lambda t:sig.center(w,t),f,1.)
            speeds.append(abs(speed))
            if a>.009:gaps.append(gap)
            if f in (2502,2515,2525,2532,2537,2541,2543,2546,2549,2557):
                print(f,*(round(q,2) for q in (x,s,txt,a,gap,speed)))
        print('min gap',round(min(gaps),2),'speed',round(max(speeds),2))
    logo=svg_mask('asterisk.svg',2048)
    mark=logo.crop(logo.getbbox())
    img=np.asarray(mark)
    rows,cols=img.shape
    yy,xx=np.nonzero(img<252)
    xx=(xx+.5)/cols-.5
    yy=(yy+.5)/rows-.5
    print('safe extent for initial mask',1./max(1e-5,float(np.min(np.maximum(abs(xx)/X,abs(yy)/Y)))))

def compare(tag,letters='ABCD',frames=(2529,2538,2544,2557)):
    c=Canvas(1280)
    a=Spectrum(c)
    pics=[]
    for ch in letters:
        sig.STYLE=styles[ord(ch)-65]
        guard.budget(ROOT,10)
        for t in frames:
            c.start(t)
            replay.show(c,a,t)
            pics.append(c.image().crop((295,235,985,485)))
    from proofs import make_grid
    make_grid(pics,len(frames)).save('proof/'+tag+'.png',compress_level=2)
    c.gpu()
    c.release()

if __name__=='__main__':
    if len(sys.argv)>1:compare(*sys.argv[1:])
    else:measure()

