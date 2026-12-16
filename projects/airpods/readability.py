"""Measure the background touching each title after the video decode.

Use the actual HarfBuzz paths and positions rather than guessing white text
from a threshold. This diagnostic guides editorial review and does not
claim a conformance ratio for moving pictures or a particular screen.
"""
from cut import *
from vision import sample
import argparse,cv2 as cv,json,skia as sk,ink
cv.setNumThreads(2)

class Sink:
    def __getattr__(self,k):return self
    def __call__(self,*args,**kw):return None
class Titles:
    def __init__(self,width=960):
        self.w=width;self.h=width*9//16
        frame=self.camera=Film.__new__(Film)
        frame.lens=frame.pods=frame.city=frame.lines=frame.scorestage=frame.phone=Sink()
        frame.withdraw=frame.guided=True
        frame.env=None;frame.words=self
        self.finish=None
    def draw(self,k):
        self.list=[]
        self.page=sk.Surface(self.w,self.h)
        self.canvas=self.page.getCanvas();self.canvas.clear(0)
        self.canvas.scale(self.w/1920.,self.h/1080.)
        self.camera.expose(k/60.)
        mask=self.page.makeImageSnapshot().toarray()[:,:,3]
        return ', '.join(self.list),mask
    def show(self,text,x,y,z,opacity=1.,k='Display',tracking=-.033,align=.5,tint=(1.,1.,1.),reveal=1.36,feather=.07):
        if opacity<.935 or reveal<1.035:return
        self.list.append(text)
        if text.startswith('@'):
            text=text[1:]
            span=ink.width(text,z,k,tracking)
            ink.svg(self.canvas,'apple-white',x-span*.5-.12*z,y-z*.066,z*.721)
            x+=.48*z
        ink.txt(self.canvas,text,x,y,z,ink.W,k,tracking,align)
def evaluate(image,mask):
    h,w=mask.shape
    x,y,a,b=cv.boundingRect(mask)
    q=max(5,int(w*.015))
    y0,x0=max(0,y-q),max(0,x-q)
    focus=mask[y0:y+b+q,x0:x+a+q]
    canvas=image[y0:y+b+q,x0:x+a+q]
    outside=cv.distanceTransform((focus<110).astype('u1'),cv.DIST_L2,5)
    inside=cv.distanceTransform((focus>170).astype('u1'),cv.DIST_L2,5)
    inner=inside>max(1.7,w*.002)
    outer=(outside>=max(2.2,w*.0021))&(outside<w*.0095)
    def luminance(rgb):
        srgb=rgb.astype('f4')/255.
        v=np.where(srgb>.04045,((srgb+.055)/1.055)**2.4,srgb/12.92)
        return v@np.array([.2126,.7152,.0722],'f4')
    signal=luminance(canvas[inner])
    bed=luminance(canvas[outer])
    level=np.percentile(signal,10.)
    ratio=(level+.05)/(bed+.05)
    return dict(extent=[x,y,a,b],foreground_p10=round(float(level),3),ratio_p05=round(float(np.percentile(ratio,5)),3),
                ratio_p50=round(float(np.median(ratio)),3),under_three_pct=round(float((ratio<3.).mean()*100.),3),
                under_two_pct=round(float((ratio<2.).mean()*100.),3))
def run(name,folder,width=960):
    camera=Titles(width)
    groups=[[i for i in range(150,216,4)],[i for i in range(795,893,4)],[i for i in range(2020,2146,4)],[i for i in range(2510,2646,10)]]
    wanted=[i for group in groups for i in group]
    values=[]
    if name:
        frames=sample(HERE/(name+'.mp4'),wanted,width)
    else:
        frames=[(k,np.asarray(Image.open(HERE/'street-g'/f'f{k}.png').convert('RGB'))) for k in [152,195]]
    for k,image in frames:
        budget(HERE)
        text,mask=camera.draw(k)
        if not text:continue
        row=dict(frame=k,copy=text,**evaluate(image,mask));values.append(row)
    for copy in sorted(set(r['copy'] for r in values)):
        group=[r for r in values if r['copy']==copy]
        print(copy,'worst',max(group,key=lambda r:r['under_three_pct']),flush=True)
    (folder/'readability.json').write_text(json.dumps(values,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name')
    p.add_argument('--proof',default='street-g')
    p.add_argument('--width',type=int,default=960)
    args=p.parse_args()
    run(args.name,HERE/args.proof,args.width if args.name else 1920)
