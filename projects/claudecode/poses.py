"""Small deliberate still sheets. No rendering of video."""
from interface import *
from importlib import import_module

def poses(mod,frames,stem,source=1280,tile=536,cols=3,keep=False):
    draw=import_module(mod).show
    c=Canvas(source)
    spectrum=Spectrum(c)
    pics=[]
    start=time.perf_counter()
    for n in frames:
        c.start(n)
        draw(c,spectrum,n)
        p=c.image()
        if keep or len(frames)==1:p.save('proof/'+stem+f'-{n:04d}.png')
        pics.append(p)
        if len(pics)%5==0:guard.budget(ROOT,10)
    print(f'{len(frames)} independent poses in {time.perf_counter()-start:.3f}s',flush=True)
    if len(pics)>1:
        board(pics,stem+'.jpg',cols,tile)
        Path('proof/'+stem+'.txt').write_text(', '.join(map(str,frames))+'\\n',encoding='utf8')
    c.gpu()
    c.release()
    print(guard.report(ROOT))
    size()

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('module')
    parser.add_argument('sheet')
    parser.add_argument('frames',nargs='+',type=int)
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--tile',type=int,default=536)
    parser.add_argument('--cols',type=int,default=3)
    parser.add_argument('--save',action='store_true')
    a=parser.parse_args()
    assert len(a.frames)<=18 and len(a.frames)==len(set(a.frames)),'Keep the board small and curated.'
    poses(a.module,a.frames,a.sheet,a.width,a.tile,a.cols,a.save)

