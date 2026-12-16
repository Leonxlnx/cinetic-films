"""Read the actual ink of each line over the exact substrate that carries it.

Each drawing is paired with an otherwise identical drawing without that text.
Nothing is sampled from a video. These are isolated typography choices.
"""
from proofs import *
from story import edit
import replay
import gc

class Witness(Canvas):
    target=None
    active=None
    def type(self,text,*args,**kwargs):
        self.active=text
        try:return super().type(text,*args,**kwargs)
        finally:self.active=None
    def _add(self,sprite,*args,**kwargs):
        if sprite and self.active and self.active==self.target:return
        return super()._add(sprite,*args,**kwargs)

def ordinates(pic):
    return np.asarray(pic,dtype='f4')@np.asarray((.2126,.7152,.0722),dtype='f4')

def energy(rgb):
    s=np.asarray(rgb,dtype='f4')/255.
    w=np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)
    return w@np.asarray((.2126,.7152,.0722),dtype='f4')

def measure(plate,base):
    # This ratio is only a studio aid for comparing the middle of the ink to
    # its substrate across several optical sizes. It is not a compliance test.
    width,height=plate.size
    delta=np.abs(ordinates(plate)-ordinates(base))
    top=np.max(delta)
    vis=delta>max(12.,top*.121)
    ys,xs=np.where(vis)
    assertion=int(vis.sum())
    if assertion<6:return dict(ink=assertion)
    x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
    strongest=delta>=max(18.,np.quantile(delta[vis],.68))
    foreground=energy(np.asarray(plate)[strongest])
    background=energy(np.asarray(base)[strongest])
    ratio=(np.maximum(foreground,background)+.05)/(np.minimum(foreground,background)+.05)
    horizontal=np.max(delta[y0:y1,x0:x1],axis=0)
    # A thin stem that lands on the boundary of two pixels has a weaker
    # maximum than a normally abutting stem. We want no whole weak word.
    ink_bearing=horizontal[horizontal>12.]
    report=dict(box=[x0,y0,x1,y1],width=x1-x0,height=y1-y0,
        centre=[round((x1+x0)*.5/width,4),round((y0+y1)*.5/height,4)],
        peak=round(float(top),2),median=round(float(np.median(delta[strongest])),1),
        weak=round(float(np.quantile(ink_bearing,.17)),1),
        contrast=[round(float(m),2) for m in np.quantile(ratio,(.1,.5,.9))],
        ink=assertion)
    return report

def position(plate,report,palette_w,palette_h,dim=1.):
    if 'box' not in report:return Image.new('RGB',(palette_w,palette_h))
    x0,y0,x1,y1=report['box']
    cx=.5*(x0+x1)
    cy=.5*(y0+y1)
    half=palette_w/(2.*dim)
    tall=palette_h/(2.*dim)
    area=plate.crop((round(cx-half),round(cy-tall),round(cx+half),round(cy+tall)))
    return area.resize((palette_w,palette_h),Image.Resampling.LANCZOS)

def read_line(c,a,t,target):
    pair=[]
    for item in (None,target):
        c.target=item
        c.start(t)
        replay.show(c,a,t)
        pair.append(c.image())
    c.target=None
    return pair

def scales(pair):
    made={}
    direct=measure(*pair)
    made[W]=direct
    signal=[limited(plate) for plate in pair]
    boards={}
    for width in (320,390,540):
        scaled=[pic.resize((width,round(width*9/16)),Image.Resampling.LANCZOS) for pic in signal]
        made[width]=measure(*scaled)
        boards[width]=scaled
    return made,boards

def run(tag='letters',selection='full'):
    data=[item for item in edit() if 'line' in item]
    indices=[28,116,262,476,786,1274,1686,1774,2640]
    if selection=='early':indices=[item['readable'] for item in data]
    if selection=='late':indices=[item['read_until']-1 for item in data]
    c=Witness(W)
    a=Spectrum(c)
    results=[]
    page=[]
    pocket=[]
    printbox=[]
    for item,frame in zip(data,indices):
        target=item['line']
        assert item['readable']<=frame<item['read_until']
        guard.budget(ROOT,10)
        pair=read_line(c,a,frame,target)
        report,boards=scales(pair)
        results.append(dict(f=frame,ink=target,metrics=report))
        print(frame,target,'native',report[W].get('box'),end=' ')
        phone=report[390]
        print('390',phone.get('height'),phone.get('weak'),phone.get('contrast'),
              '320',report[320].get('height'),report[320].get('contrast'),flush=True)
        page.append(boards[390][0])
        base=boards[320][0]
        if 'box' in report[320]:
            x0,y0,x1,y1=report[320]['box']
            top=int(clamp(round(.5*(y0+y1)-28),0,124))
            pocket.append(base.crop((0,top,320,top+56)))
        else:pocket.append(Image.new('RGB',(320,56)))
        printbox.append(position(pair[0],report[W],575,111))
    c.gpu()
    c.release()
    del c,a
    gc.collect()
    exportjson('test/'+tag+'.json',results)
    make_grid(page,3).save('proof/'+tag+'.png',compress_level=2)
    make_grid(pocket,3).save('proof/'+tag+'-pocket.png',compress_level=2)
    make_grid(printbox,1).save('proof/'+tag+'-native.png',compress_level=2)
    size()

if __name__=='__main__':run(*sys.argv[1:])

