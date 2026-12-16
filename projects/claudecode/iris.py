"""Follow the real outline through the last optical changes, including its tips."""
from proofs import *
from dataclasses import replace
from scipy.ndimage import gaussian_filter
import signature as sig
from types import SimpleNamespace
import replay

LENS=((.0,.0,.0),(5.2,2.4,2.5),(9.3,4.7,3.8),(14.,7.5,5.))
STYLES=tuple(replace(sig.STYLE,aperture=a,shift=b,ease_out=c) for a,b,c in LENS)
TARGETS=(2499,2507,2531,2537)
RATE=8

def contour():
    # Normalized coordinates and local normals of the actual brand silhouette.
    original=svg_mask('asterisk.svg',2048)
    ink=original.crop(original.getbbox())
    w,h=ink.size
    channel=np.asarray(ink,dtype='f4')/255.
    soft=gaussian_filter(channel,2.,mode='constant')
    iy,ix=np.where((soft>.4)&(soft<.6))
    rng=np.random.default_rng(8853)
    keep=rng.choice(len(ix),size=1080,replace=False)
    x,y=ix[keep],iy[keep]
    a=np.pad(soft,1)
    gx=.5*(a[y+1,x+2]-a[y+1,x])
    gy=.5*(a[y+2,x+1]-a[y,x+1])
    norm=np.maximum(.00001,np.hypot(gx,gy))
    return (x+.5)/w-.5,(y+.5)/h-.5,gx/norm,gy/norm

def trace(style,w,points):
    sig.STYLE=style
    u,v,nx,ny=points
    t=np.arange(2437.,2599.,1./RATE)
    xt=np.array([sig.center(w,f) for f in t])
    s=np.array([sig.mark_size(f) for f in t])
    gap=[a[2]-.5*w-a[0]-.5*a[1] for a in [sig.position(w,f) for f in t] if a[3]>.005]
    velocity=np.gradient(xt)*RATE
    slope=np.gradient(s)*RATE
    table=[]
    for f,x,size,dx,ds in zip(t,xt,s,velocity,slope):
        px=x+u*size
        py=540.+v*size
        ok=(px>0.)&(px<W)&(py>.0)&(py<H)
        speed=np.abs((dx+ds*u)*nx+ds*v*ny)
        if ok.any():approach=np.max(speed[ok])
        else:approach=.0
        table.append((f,x,size,dx,ds,approach))
    sheet=np.asarray(table)
    def rate(a,b):
        subset=(t>a)&(t<b)
        i,j=np.flatnonzero(subset)[[0,-1]]
        # Edge velocity in the normal of each contour point appears as blur.
        # Measure changes separately to avoid switching across clipped edges.
        metrics=[]
        for k in range(i+1,j+1):
            segment=s[k-1:k+2]
            px=xt[k]+u*s[k]
            py=540.+v*s[k]
            ok=(px>20.)&(px<W-20.)&(py>20.)&(py<H-20.)
            speed=(velocity[k-1:k+2,None]+slope[k-1:k+2,None]*u)*nx+slope[k-1:k+2,None]*v*ny
            if ok.any():
                acc=(speed[2]-speed[0])*.5*RATE
                jerk=(speed[2]-2.*speed[1]+speed[0])*RATE**2
                metrics.append([np.max(abs(acc[ok])),np.max(abs(jerk[ok]))])
        maxima=np.asarray(metrics).max(axis=0)
        return [round(float(z),3) for z in [sheet[subset,5].max(),*maxima]]
    report=dict(radius=[style.aperture,style.shift,style.ease_out],gap=round(float(min(gap)),3),
        fly=rate(2488.,2513.),depart=rate(2521.,2548.),finish=rate(2563.,2587.),
        spot=[round(float(m),3) for m in sig.position(w,2502.)],final=sig.position(w,2598.))
    return report,sheet

def study(tag):
    saved=sig.STYLE
    data=[]
    table=[]
    try:
        w=sig.width(SimpleNamespace(atlas=Atlas()))
        points=contour()
        for style in STYLES:
            guard.budget(ROOT,10)
            record,chart=trace(style,w,points)
            assert record['final'][1]==sig.STAR
            record['difference']=[round(float(m),3) for m in (np.max(abs(chart[:,1:3]-table[0][:,1:3]),axis=0)
                                  if table else (0.,0.))]
            data.append(record)
            table.append(chart)
            print(record)
        exportjson('test/'+tag+'.json',data)
        np.savez_compressed('test/'+tag+'.npz',positions=np.stack(table))
        c=Canvas(W)
        a=Spectrum(c)
        cells=[]
        for style in STYLES:
            sig.STYLE=style
            guard.budget(ROOT,10)
            for f in TARGETS:
                c.start(f)
                replay.show(c,a,f)
                pic=c.image()
                if f<2520:
                    # Crop through a high-velocity ray at the outer edge.
                    left=round(X+sig.mark_size(f)*.313)
                    left=round(clamp(left,200.,1720.))
                    y=round(Y-.21*sig.mark_size(f))
                    y=round(clamp(y,112.,968.))
                    cells.append(pic.crop((left-200,y-112,left+200,y+112)))
                else:
                    cells.append(pic.crop((625,428,1025,652)))
        make_grid(cells,4).save('proof/'+tag+'.png',compress_level=2)
        c.gpu()
        c.release()
    finally:sig.STYLE=saved
if __name__=='__main__':study(sys.argv[1])
