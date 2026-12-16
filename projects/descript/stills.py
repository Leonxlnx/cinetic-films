"""Isolated design stills and compact annotated storyboards, never sequence output."""
from press import *
import importlib,time

def mode_fn(mode):
    if mode=='splice':from splice import draw_splice as fn
    elif mode=='intro':from intro import draw_intro as fn
    elif mode=='demo':from demo import draw_demo as fn
    elif mode=='cards':from cards import draw_cards as fn
    elif mode=='ending':from ending import draw_ending as fn
    elif mode=='audition':from audition import draw_audition as fn
    elif mode=='film':from film import frame as fn
    else:raise ValueError(mode)
    return fn
def cut(mode,n,w):
    s,c=layer(w,w*9//16,WHITE)
    c.scale(w/W,w/W)
    mode_fn(mode)(c,n)
    return s.makeImageSnapshot()
def board(mode,frames,width=512,cols=3,dest=None):
    assert width%16==0
    assert 0<len(frames)<=24,'Small, nonconsecutive design boards only.'
    n=len(frames)
    h=width*9//16
    stride=width+8
    s,c=layer(stride*cols+8,ceil(n/cols)*(h+31)+8,INK)
    for i,f in enumerate(frames):
        if i%4==0:guard.budget(ROOT,10)
        before=time.perf_counter()
        img=cut(mode,f,width)
        x=8+(i%cols)*stride;y=8+(i//cols)*(h+31)
        c.drawImage(img,x,y)
        label(c,f'{f:04d}    {f/60:5.2f}s',x+2,y+h+11,13,CREAM,440)
        print(f,round(time.perf_counter()-before,3),flush=True)
    jpg(dest or PROOF/f'{mode}-{frames[0]}-board.jpg',s.makeImageSnapshot(),98)
if __name__=='__main__':
    mode,width,cols,*args=sys.argv[1:]
    starts=list(map(int,args))
    if len(starts)==1:
        f=starts[0];jpg(PROOF/f'{mode}-{f}.jpg',cut(mode,f,int(width)),98)
    else:board(mode,starts,int(width),int(cols))

