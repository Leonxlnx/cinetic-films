"""Visual check for all nine fields in a compressed miniature.

Each field competes with the other two values in its column. The three
candidate outlines are fitted to the same box, so width alone cannot identify
the label. The check is useful for detecting accidentally hidden or swapped
values. The numbers are similarity measures, not reading scores.
"""
import json,re
import reels as r
from typecase import *
import gemini, sheet as grid
from PIL import ImageDraw

def views():
    frames=r.read(D/'cache/geometry.json')['frames']
    base=frames['first sheet']
    for i in [2051]:
        a,b,z=grid.pose(base['frame']/60.)
        x,y,n=grid.pose(i/60.)
        def project(p):
            x0=(np.array(p).reshape(2,2)-[960.,540.])/z
            return ((x0+np.array((a-x,b-y)))*n+[960.,540.]).reshape(-1).round(2).tolist()
        frames['pointer crossing']=dict(frame=i,boxes={t:project(p) for t,p in base['boxes'].items()})
    return sorted(((d['frame'],k,d['boxes']) for k,d in frames.items()))

def style(view):
    if view=='request':return UI,430,.003,1
    if view=='answer':return UI,gemini.REPLY_WEIGHT,.003,1
    return CELL,grid.CELL_WEIGHT,.0,-1

def outline(h,w,bounds,text,view,n=8):
    face,weight,tracking,sign=style(view)
    p=shape(text,face,weight,tracking)[0]
    b=p.computeTightBounds();x,y,ex,ey=bounds
    page,c=sheet(w,h,n)
    c.translate(x,y)
    c.scale((ex-x)/b.width(),(ey-y)/b.height())
    c.translate(-b.left(),-b.top());c.drawPath(p,paint(W))
    return cv.resize(alpha(page)[:,:,0],(w,h),interpolation=cv.INTER_AREA)

def centered(x):
    y=x.astype('f4')-x.mean(dtype='f4')
    return y/max(1e-8,float(np.linalg.norm(y)))

def inspect(view,boxes,grey):
    height,width=grey.shape
    a0=a([width/1920.,height/1080.]*2)
    per_view={}
    # Order is checked using what was visually read from the compressed crops.
    order=[]
    for field,b in boxes.items():
        x,y,ex,ey=np.asarray(b)*a0;l=max(0,math.floor(x)-1);t=max(0,math.floor(y)-1)
        patch=grey[t:math.ceil(ey)+1,l:math.ceil(ex)+1]
        h,w=patch.shape
        mask=style(view)[-1]*centered(patch)
        k=next(k for k in range(3) if any(field==row[k] for row in ROWS))
        scores={}
        for row in ROWS:
            value=row[k]
            ref=outline(h,w,(x-l,y-t,ex-l,ey-t),value,view)
            scores[value]=float(np.sum(centered(ref)*mask))
        ranks=sorted(scores,key=scores.__getitem__,reverse=True)
        margin=scores[ranks[0]]-scores[ranks[1]]
        per_view[field]=dict(closest=ranks[0],margin=round(margin,4),
                              scores={text:round(score,4) for text,score in scores.items()})
        order.append((float(y),float(x),ranks[0]))
    order.sort()
    read=[' · '.join(v for _,_,v in sorted(order[i:i+3],key=lambda s:s[1])) for i in (0,3,6)]
    expected=[' · '.join(ROWS[k]) for k in (ORDER if view=='request' else range(3))]
    return dict(order_confirmed=(expected==read),observed=read,values=per_view)

def check(name,width=360):
    path=D/'out/masters'/f'{name}.mp4'
    if not path.exists():path=D/'prev'/f'{name}.mp4'
    if not path.exists():raise FileNotFoundError(name)
    dst=D/'prev'/(name+'-review');dst.mkdir(exist_ok=True)
    data={'file':path.name,'sha256':r.digest(path),'width':width,'views':{}}
    height=round(9*width/16)
    board=Image.new('RGB',(3*(width+2),2*(height+20)),(19,22,32));draw=ImageDraw.Draw(board)
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    try:
        for j,(f,key,boxes) in enumerate(views()):
            guard.budget(D)
            cap.set(cv.CAP_PROP_POS_FRAMES,f)
            yes,image=cap.read()
            if not yes or int(cap.get(cv.CAP_PROP_POS_FRAMES))!=f+1:raise RuntimeError('Missing picture')
            pix=cv.resize(image,(width,height),interpolation=cv.INTER_AREA)
            x=(width+2)*(j%3);y=(height+20)*(j//3)
            board.paste(Image.fromarray(pix[:,:,::-1]),(x,y))
            draw.text((x+3,y+height+2),str(f)+'    '+key,fill=(245,244,238))
            report=inspect(key,boxes,cv.cvtColor(pix,cv.COLOR_BGR2GRAY))
            report['frame']=f
            data['views'][key]=report
            worst=min((v['scores'][label],label) for label,v in report['values'].items())
            margin=min((v['margin'],label) for label,v in report['values'].items())
            print(f,key,report['order_confirmed'],worst,margin,flush=True)
    finally:cap.release()
    r.dump(dst/f'glance-{width}.json',data)
    board.save(dst/f'glance-{width}.png')
    return data

if __name__=='__main__':
    if len(sys.argv)<2 or not re.fullmatch(r'[a-zA-Z0-9_-]+',sys.argv[1]):
        raise SystemExit('Pass an assembly name.')
    check(sys.argv[1],*map(int,sys.argv[2:]))

