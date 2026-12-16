"""Private boards only. Independent key poses with motion annotations."""
from stage import *
def sheet(draw,frames,path,width=491,columns=3,marks=True):
    guard.budget(P,10)
    height=round(width*9/16)
    dy=height+(21 if marks else 2)
    dx=width+2
    rows=ceil(len(frames)/columns)
    s=sk.Surface(columns*dx+2,dy*rows+2)
    c=s.getCanvas();c.clear(color('131218'))
    for i,fr in enumerate(frames):
        x=i%columns*dx+2;y=i//columns*dy+2
        with crop(c,x,y,x+width,y+height):
            with local(c,x,y,width/W,height/H):
                # Prevent a drawing from resetting other cells.
                draw(c,fr)
        if marks:say(c,f'{fr:04}   {fr/60:.2f} s',x+6,y+height+10,13,'c4bfca',480,0,align='left')
    fp=P/'proof'/path
    s.makeImageSnapshot().save(str(fp),sk.kPNG)
    return fp
def open_board():
    from firstline import opening
    sheet(opening,[0,7,15,28,44,66,95,111,118,123,129,135,150,217,233], 'first-poses.png',468)
def board(mode):
    if mode=='open':open_board()
    else:
        from film import film
        spec=mode.split('/')
        name=spec[0]
        nums=[int(f)for f in spec[1].split(',')]
        width=int(spec[2]) if len(spec)>2 else 451
        cols=int(spec[3]) if len(spec)>3 else 3
        sheet(film,nums,name+'.png',width,cols)
if __name__=='__main__':
    for s in sys.argv[1:]:board(s)
