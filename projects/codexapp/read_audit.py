"""Editorial read diagnostic. Compare each isolated composition with the same GL
exposure minus the line itself. Include defocus, camera and the code reflections.
This is a numerical composition aid, not a document accessibility test.
"""
from gate import *
from contextlib import contextmanager
import argparse
@contextmanager
def separate(needle,f):
    word=Group.text;icon=Group.symbol
    n=[0]
    def paint(g,txt,*args,**kw):
        start=len(g.batch)
        box=word(g,txt,*args,**kw)
        name=txt.strip()
        ok=(name==needle or (needle=='mark.onclick' and name.startswith('mark.onclick ')))
        if ok:n[0]+=len(g.batch)-start;del g.batch[start:]
        return box
    def glyph(g,item,*args,**kw):
        if item=='word' and needle=='Codex':
            n[0]+=1
            return
        return icon(g,item,*args,**kw)
    Group.text=paint;Group.symbol=glyph
    try:yield n
    finally:
        Group.text=word;Group.symbol=icon
def luma(x):
    rgb=x.astype('f4')/255.
    decoded=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return decoded@np.array([.2126,.7152,.0722],'f4')
def contrast(im,blank,foreground_only=False):
    a=np.asarray(im).astype('i2')
    b=np.asarray(blank).astype('i2')
    change=np.abs(a-b).max(axis=2)
    if foreground_only:
        y,x=np.indices(change.shape)
        near=(abs(x-im.width*.5)<im.width*.312)&(abs(y-im.height*.5)<im.height*.185)
        change=change*near
    result={'delta':int(change.max())}
    active=change>max(15.,change.max()*.18)
    if active.sum()<30:return result
    y,x=np.where(active)
    lo,hi=int(x.min()),int(x.max())
    top,bottom=int(y.min()),int(y.max())
    lhs=luma(a);rhs=luma(b)
    cr=(np.maximum(lhs,rhs)+.05)/(np.minimum(lhs,rhs)+.05)
    keep=active&(change>=np.quantile(change[active],.68))
    strong=cr[keep]
    result.update(box=[lo,top,hi,bottom],pixels=int(active.sum()),height=bottom-top+1,width=hi-lo+1,
                  p20=round(float(np.quantile(strong,.2)),2),med=round(float(np.quantile(strong,.5)),2),
                  peak=round(float(np.quantile(strong,.91)),2))
    return result
def proof(key='reads',fmt='preview',frames=None,width=390,windows=None):
    lines=[x for x in load(H/'edit.json')if x.get('line')]
    if frames:lines=[x for x in lines if x['frame']in frames]
    positions=[]
    camera=Camera(FORMATS[fmt])
    w=width
    h=round(w*9/16)
    head=74
    out=Image.new('RGB',(3*w,(head+17)*len(lines)),(26,29,39))
    pen=ImageDraw.Draw(out)
    face=font(11)
    def grab(f):
        camera.paper_level=None
        return camera.picture(f).resize((w,h),Image.Resampling.LANCZOS)
    for i,line in enumerate(lines):
        start=line['readable']
        stop=line['read_until']-1
        ref=line['line']
        frames0=(windows or {}).get(line['frame'],[start,round((start+stop)/2),stop])
        got=[]
        for j,f in enumerate(frames0):
            room()
            img=grab(f)
            with separate(ref,f)as n:bare=grab(f)
            row=contrast(img,bare,ref=='mark.onclick')
            if 'box' in row:
                x,y,r,b=row['box']
                mid=min(h-head//2,max(head//2,round((y+b)*.5)))
            else:mid=h//2
            y0=i*(head+17);x0=j*w
            out.paste(img.crop((0,mid-head//2,w,mid+head//2)),(x0,y0))
            sub='unregistered' if 'box'not in row else f'{row["height"]} px     {row["med"]} median'
            pen.text((x0+6,y0+head+1),f'F{f}    {sub}',font=face,fill='white')
            got.append(dict(frame=f,quads=n[0],**row))
        print(ref,[(r.get('height'),r.get('med')) for r in got],flush=True)
        positions.append({'line':ref,'samples':got})
    camera.finish()
    save(SEE/(key+'.json'),positions)
    out.save(V/(key+'.jpg'),quality=98,subsampling=0)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--key',default='reads')
    args.add_argument('--target',default='preview')
    args.add_argument('--only',nargs='+',type=int)
    a=args.parse_args()
    proof(a.key,a.target,a.only)
