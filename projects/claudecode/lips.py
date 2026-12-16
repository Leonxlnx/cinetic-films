"""Compare the highlight knee on four of the brightest material samples."""
from negative import *
import ink
import gc
from reader import ordinates

MODES=((1.,1.,.0),(.93,.997,.125),(.89,.989,.215),(.845,.988,.29))
TARGETS=((115,887,277),(319,978,678),(2127,858,486),(2437,606,246))

def inspect(tag):
    crops=[]
    monitors=[]
    examples=[]
    values=[]
    save=ink.SHOULDER
    try:
        for index,light in enumerate(MODES):
            ink.SHOULDER=light
            c=Canvas(W)
            a=Spectrum(c)
            try:
                for j,(f,x,y) in enumerate(TARGETS):
                    guard.budget(ROOT,10)
                    c.start(f)
                    replay.show(c,a,f)
                    pic=c.image()
                    crop=pic.crop((x-168,y-100,x+168,y+100))
                    top=pic.resize((336,189),Image.Resampling.LANCZOS)
                    if index==0:examples.append(crop)
                    old=np.asarray(examples[j])
                    incident=old[:,:,0]>=254
                    rgb=np.asarray(crop)
                    highlights=rgb[incident]
                    red=highlights[:,0]
                    before=ordinates(old)
                    after=ordinates(rgb)
                    d=abs(before-after)
                    view=dict(mode=light,f=f,flat=round(float(100.*np.mean(red>=254)),2),
                        knee=round(float(np.mean(red)),2),range=round(float(np.std(red)),2),
                        level=round(float(np.mean(d)),2),peak=round(float(np.quantile(d,.998)),2))
                    values.append(view)
                    print(index,f,'flat',view['flat'],'level',view['level'],'peak',view['peak'],
                          'depth',view['range'])
                    crops.append(crop)
                    monitors.append(top)
                c.gpu()
            finally:
                c.release()
                del c,a
                gc.collect()
        make_grid(crops,4).save('proof/'+tag+'.png',compress_level=2)
        make_grid(monitors,4).save('proof/'+tag+'-wide.jpg',quality=96,subsampling=0)
        exportjson('test/'+tag+'.json',values)
    finally:
        ink.SHOULDER=save
if __name__=='__main__':inspect(sys.argv[1])
