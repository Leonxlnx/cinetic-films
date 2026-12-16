"""Static calibration of the Bash prompt against the published screenshot.

Private reference only. The reference pixels are never read by the film camera.
"""
from bounds import *
from proofs import make_grid
SECTION={
    'heading':(42,27,394,71),'description':(45,76,635,119),
    'dash':(16,123,1494,142),'command':(47,146,304,193),
    'ask':(48,219,664,264),'chevron':(50,265,80,303),
    'yes':(138,265,220,303),'session':(86,304,908,341),
    'other':(86,342,669,379),'no':(86,380,246,417),
    'footer':(48,448,655,496)}
REF=(27,27,26)
def ink(pic,rect):
    x,y,r,b=rect
    arr=np.asarray(pic.crop(rect),dtype='f')
    diff=np.max(arr-np.asarray(REF,dtype='f'),axis=2)
    cut=diff>max(12.,np.max(diff)*.30)
    sy,sx=np.where(cut)
    if not len(sy):return {}
    mark=arr[diff>np.max(diff)*.94]
    edge=(int(sx.min()+x),int(sy.min()+y),int(sx.max()+1+x),int(sy.max()+1+y))
    return dict(box=edge,w=edge[2]-edge[0],h=edge[3]-edge[1],tint=list(map(int,np.median(mark,axis=0))),
                area=round(float(np.sum(np.clip(diff/np.max(diff),.0,1.))),1))

def pair(first,second,k):
    src=ink(first,SECTION[k]);comp=ink(second,SECTION[k])
    if not src or not comp:return
    q=comp['area']/src['area']
    d=tuple(right-left for left,right in zip(src['box'],comp['box']))
    print(k,'ref',src['w'],src['h'],src['tint'],'drawn',comp['tint'],'delta',d,'relative weight',round(q,3))
    return dict(source=src,drawn=comp,error=d,weight=q)

def registration(c):
    # The lower command separator is the first line of the visual test.
    # Check only that sampled action. No other positions are drawn here.
    s=Spectrum(c)
    trays=[]
    for f in (1397,1398):
        c.start(f)
        show(c,s,f)
        pic=c.image()
        trays.append(np.asarray(pic.crop((0,411,W,510)),dtype='f'))
    stats=[]
    for tray in trays:
        l=tray.mean(axis=(1,2))
        centre=int(np.argmax(l)+411)
        support=np.arange(centre-6,centre+7)
        weight=l[support-411]
        weight=np.maximum(.0,weight-np.mean(weight[[0,-1]]))
        energy=float(np.sum((support+.5)*weight)/np.sum(weight))
        line=tray[centre-411].mean(axis=-1)
        ix=np.where(line>(line.max()+line.min())*.5)[0]
        runs=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
        pick=[np.mean(xs) for xs in runs if len(xs)>10]
        stats.append(dict(y=centre,centroid=round(energy,3),x=[round(float(x),1) for x in pick],
            step=round(float(np.median(np.diff(pick))),2)))
    print('rule realignment',[(m['centroid'],m['step'],len(m['x']),m['x'][-1]) for m in stats])
    return stats,[Image.fromarray(np.uint8(y[:,400:,:])) for y in trays]

def study(tag):
    guard.budget(ROOT,10)
    printed=[]
    c=Canvas(W)
    c.start(1373)
    c.world(CLI_BG,shade=.0,grain=.0)
    bash_surface(c,1373.,204.,276.)
    our=c.image().crop((204,276,1716,804))
    source=Image.open('web/usage-11.png').convert('RGBA').convert('RGB')
    assert source.size==our.size==(1512,528)
    log={k:pair(source,our,k) for k in SECTION}
    # Small checks of the chosen row as it will be seen after projection.
    for f in (954,1109,1394):
        c.start(f)
        show(c,None,f)
        printed.append(c.image().resize((516,290),Image.Resampling.LANCZOS))
    rule,details=registration(c)
    c.gpu();c.release()
    exportjson('test/'+tag+'.json',dict(surface=log,rule=rule))
    # Keep the published reference itself in its original private location.
    pic=Image.new('RGB',(1564,1064),(99,95,89))
    pic.paste(our,(26,9))
    pic.paste(make_grid(printed,3),(0,548))
    pic.paste(make_grid(details,1),(22,850))
    pic.save('proof/'+tag+'.png',compress_level=2)
    guard.budget(ROOT,10)
if __name__=='__main__':study(sys.argv[1])
