"""Profile one single exposure at the nominated still. No sequence output."""
from stock import *
import cProfile,pstats,io
def sample(f,width):
    guard.budget(D,10)
    stage=Stage(width,True)
    p=cProfile.Profile()
    p.enable()
    x=stage.frame(f)
    p.disable()
    tok=crc(x)
    text=io.StringIO()
    stats=pstats.Stats(p,stream=text)
    stats.strip_dirs().sort_stats('tottime').print_stats(28)
    stats.sort_stats('cumtime').print_stats(28)
    (D/'cache'/f'cost-{width}-{f}.txt').write_text(text.getvalue(),encoding='utf-8')
    print(tok,stage.count,text.getvalue(),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('frame',type=int)
    p.add_argument('--width',type=int,default=1920)
    args=p.parse_args()
    sample(args.frame,args.width)
