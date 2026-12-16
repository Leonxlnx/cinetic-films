"""Fast local editorial review at representative moments. No timing data is inferred."""
from camera import *
import time,sys,importlib,argparse
from PIL import Image,ImageDraw,ImageFont
VIOLET_FLOOR='#9C00D8'
BRASS='#B68B58'
screening={
 'lift':(298,315,329,339,348,368,383,391,398,405,413,420,435,451,463,475,484,494,505,523,541,567,572,578,584,591,601,609,618,626,638,650,668,677,686,694,708,727,745,752,758,768,781,800,819,835,851,879),
}
def still(fn,t,w=912,offset=0):
    h=round(w*9/16)
    s,c=canvas(w,h)
    c.clear(argb(VIOLET_FLOOR));c.scale(w/W,h/H)
    fn(c,t+offset)
    return s
def pil(im):
    x=im.makeImageSnapshot()
    a=x.toarray(colorType=sk.kRGBA_8888_ColorType)
    return Image.fromarray(a[:,:,:3])
def proof(scene,times,w,cols,tag=None,out=0,detail=False,debug=False):
    key,_,name=scene.partition(':')
    module=importlib.import_module(key)
    fn=getattr(module,name or 'act')
    rows=math.ceil(len(times)/cols)
    h=round(w*9/16)
    stamp=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    gw=w+4;gh=h+20
    folder=ROOT/'style'
    if cols>0:
        board=Image.new('RGB',(gw*cols-4,gh*rows-1),'#130F1F')
        brush=ImageDraw.Draw(board)
    start=time.monotonic();cpu=time.process_time();last=start
    log=[]
    for i,f in enumerate(times):
        if i%7==0:guard.budget(ROOT,10)
        before=time.monotonic();stamp_cpu=time.process_time()
        s=still(fn,f,out or w)
        end=time.monotonic();cpu_elapsed=time.process_time()-stamp_cpu
        if debug:print(f,'ms',round(1000*(end-before)),round(1000*cpu_elapsed),'cpu',flush=True)
        im=pil(s)
        if detail:
            filename=(tag+'_' if tag else key+'_')+str(f)+'.jpg'
            im.save(folder/filename,quality=97,subsampling=0)
        x=i%cols*gw;y=i//cols*gh
        if out and w!=out:im=im.resize((w,h),Image.Resampling.LANCZOS)
        board.paste(im,(x,y));brush.text((x+4,y+h+2),f'{f}',fill='#D5D0E3',font=stamp)
        log.append((f,end-before,cpu_elapsed))
        if end-last>20:
            print('Frame',f,'complete',i+1,'of',len(times),flush=True)
            last=end
    k=(tag or key+'-seq')
    board.save(folder/(k+'.jpg'),quality=94,subsampling=0)
    print(k,'wall',round(time.monotonic()-start,2),'cpu',round(time.process_time()-cpu,2),'sampled',len(times),flush=True)
    (folder/(k+'.json')).write_text(json.dumps(log))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scene')
    p.add_argument('times',nargs='*')
    p.add_argument('-w',type=int,default=432)
    p.add_argument('-c',type=int,default=4)
    p.add_argument('-s',type=int,default=0)
    p.add_argument('-o')
    p.add_argument('-d',action='store_true')
    p.add_argument('--time',action='store_true')
    a=p.parse_args()
    times=[]
    for k in a.times:
        if ':' in k:times.extend(range(*map(int,k.split(':'))))
        else:times.append(float(k) if '.' in k else int(k))
    proof(a.scene,times or screening[a.scene],a.w,a.c,a.o,a.s,a.d,a.time)

