"""Compare the lighting of the twelve moving strips on the same camera."""
from farewell import *
import farewell,argparse
def variants(primary,option,output,marks,width=480,sample=1):
    from sequence import frame
    s=Stage(width)
    groups=[]
    for name in (primary,option):
        def read(path):
            if name and path.startswith('turn.'):
                return glsource('cache/'+name+path[4:])
            return glsource(path)
        farewell.glsource=read
        if 'press' in s.bank:
            p,draw,stock=s.bank.pop('press')
            draw.release();p.release();stock.release()
        frames=[]
        for i in marks:
            guard.budget(D)
            frames.append(frame(s,i,sample).copy())
        groups.append(np.vstack(frames))
    old,new=groups
    diff=np.clip(np.abs(new.astype('f4')-old)*3,.0,255.).astype('uint8')
    print('Delta',round(float((diff/3).mean()),3),int((diff>=60).any(axis=-1).sum()),flush=True)
    view=np.hstack((old,new,diff))
    view[::s.h,:,:]=127
    Image.fromarray(view).save(D/'cache'/(output+'.png'))
    s.ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('option')
    p.add_argument('output')
    p.add_argument('frames',nargs='+',type=int)
    p.add_argument('--width',type=int,default=480)
    p.add_argument('--samples',type=int,default=1)
    p.add_argument('--base')
    a0=p.parse_args()
    variants(a0.base,a0.option,a0.output,a0.frames,a0.width,a0.samples)

