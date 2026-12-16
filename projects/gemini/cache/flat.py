from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import threads as th
from sequence import *
def reference(n):
    page,c=sheet(1920.,1080.,n/1920.,th.SEAM)
    c.translate(960.,540.)
    for k,x in enumerate(th.XC):
        rr(c,x-th.WIDTH*.5,th.HEAD[0],th.WIDTH,th.HEAD[1]-th.HEAD[0],.0,th.PAPER)
        th.cap(c,k,x,(th.HEAD[0]+th.HEAD[1])*.5,1.,th.HEAD_INK)
        for i,y in enumerate(th.YC):
            rr(c,x-th.WIDTH*.5,y-th.HEIGHT*.5,th.WIDTH,th.HEIGHT,.0,th.BODY[i])
            th.words(c,i,k,x,y,ink=th.FACE[i])
    return np.ascontiguousarray(pixels(page)[:,:,:3])
def view(s):
    s.frame();th.expose(s,29.9806);s.resolve(1.)
    return s.read()
def compare():
    started=time.monotonic()
    s=Stage(640)
    raw=view(s);target=reference(s.w)
    s.bank.pop('warp')
    load=th.glsource
    original=s.program
    s.program=lambda filename,vertex:original('cache/detail.glsl',vertex)
    after=view(s)
    board=Image.new('RGB',(965,755),(43,47,63))
    for j,item in enumerate((raw,after,target)):
        board.paste(Image.fromarray(item).crop((0,18,320,289)),(j*322,0))
        v=item.astype(float)-target.astype(float)
        print(j,round(float(np.sqrt(np.mean(v*v))),2),round(float(np.abs(v).mean()),3),np.count_nonzero(np.max(np.abs(v),-1)>64))
        diff=np.clip(np.abs(v)*1.95,0.,255.).astype('u1')
        board.paste(Image.fromarray(diff).crop((0,18,320,289)),(j*322,273))
        board.paste(Image.fromarray(item).resize((320,180),Image.Resampling.LANCZOS),(j*322,549))
    board.save(D/'cache/sharp.png')
    print(round(time.monotonic()-started,3))
if __name__=='__main__':compare()
