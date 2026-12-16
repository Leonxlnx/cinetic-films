"""Calibrate the final spoke edges against integrated vector coverage."""
from proofs import *
import signature as sig
import replay
from PIL import Image
import gc

MODES=((2.,3.),(2.15,4.),(2.4,4.),(2.61,4.),(2.7,5.),(2.9,6.))
def reference(ink,width,centre,size,box,aa=15):
    left,top,right,bottom=box
    w=right-left
    h=bottom-top
    scale=width/W
    ax,ay=centre
    sx,sy=ink.size
    dx=sx/(size*scale*aa)
    dy=sy/(size*scale*aa)
    px=sx*(.5+(left/scale-ax)/size)
    py=sy*(.5+(top/scale-ay)/size)
    area=ink.transform((w*aa,h*aa),Image.Transform.AFFINE,(dx,.0,px,.0,dy,py),
                       Image.Resampling.BILINEAR,fillcolor=0)
    return np.asarray(area.resize((w,h),Image.Resampling.BOX),dtype='f4')/255.

def mask(rgb):
    ui=np.array(rgb,dtype='f4')
    ground=np.frombuffer(bytes.fromhex(PAPER_UI),'u1').astype('f4')
    diff=np.frombuffer(bytes.fromhex(CORAL),'u1').astype('f4')-ground
    return np.clip(((ui-ground)*diff).sum(axis=2)/(diff@diff),.0,1.)

def marks(reference,actual):
    rim=(reference>.01)&(reference<.99)
    err=actual-reference
    area=actual.sum()/reference.sum()
    return dict(edge=round(float(abs(err[rim]).mean())*100.,3),
                high=round(float(np.quantile(abs(err[rim]),.95))*100.,3),
                mass=round(float(area)*100.,3),
                full=round(float(np.mean(abs(err)))*100.,3))

def run(tag):
    star=svg_mask('asterisk.svg',4096)
    ink=star.crop(star.getbbox())
    del star
    data=[]
    columns=[]
    for width in (1920,1280):
        c=Canvas(width)
        a=Spectrum(c)
        try:
            frame=sig.QUIET
            coord=sig.position(sig.width(c),frame)
            x,s=coord[:2]
            scale=width/W
            half=round(58.*scale)
            mx=round(x*scale)
            my=round(540.*scale)
            box=(mx-half,my-half,mx+half,my+half)
            true=reference(ink,width,(x,540.),s,box)
            row=[]
            for item in MODES:
                guard.budget(ROOT,10)
                c.mark_optics=item
                c.start(frame)
                replay.show(c,a,frame)
                pic=c.image()
                detail=pic.crop(box)
                approx=mask(detail)
                compare=marks(true,approx)
                print(width,item,compare,flush=True)
                row.append(detail.resize((202,202),Image.Resampling.NEAREST))
                data.append(dict(width=width,optics=item,error=compare))
            columns.extend(row)
            c.gpu()
        finally:
            c.release()
            del c,a
            gc.collect()
    make_grid(columns,len(MODES)).save('proof/'+tag+'.png',compress_level=2)
    exportjson('test/'+tag+'.json',data)
if __name__=='__main__':run(sys.argv[1])
