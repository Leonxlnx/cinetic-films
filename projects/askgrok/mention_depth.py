"""Choose the frame when the compact conversation and @ are both visible."""
from directions import *

def points(k):
    return [
        (2040.,960.,540.,89.,'reader',0xf3f3f5),
        (1640.,829.,532.,78.,'reader',0xf3f3f5),
        (1740.,911.,527.,81.,'reader',0xf3f3f5),
        (1470.,826.,540.,77.,'reader',0xe8ecf1),
        (1570.,613.,540.,0.,'message',0xf1f1f3),
        (1220.,680.,540.,0.,'reader',0xe8ecf1),
        (980.,560.,540.,0.,'message',0x80c7f7),
        (1030.,752.,540.,0.,'reader',0xf5f5f6),
    ][k]

def stage(pg,k):
    pg.clear(BLACK)
    size,cx,cy,fs,face,paper=points(k)
    symbol_run=symbol(size,cx,cy,face)
    rows=[
        (HISTORY[0],163.,92.,2.74,-32.,-19.,.41),
        (HISTORY[1],623.,234.,2.67,-12.,-29.,.43),
        (HISTORY[2],38.,897.,2.59,39.,18.,.53),
        (HISTORY[3],636.,1044.,2.50,36.,29.,.39),
    ]
    if k==2:
        rows=[(HISTORY[0],186.,109.,2.66,-76.,-19.,.33),
              (HISTORY[1],666.,254.,2.38,-28.,-24.,.39),
              (HISTORY[2],-47.,852.,2.71,37.,13.,.6),
              (HISTORY[3],464.,1027.,2.65,33.,26.,.3)]
    def plate(inside):
        if inside:
            labels(pg,[(*r[:-1],.96) for r in rows],light=True)
        else:
            labels(pg,rows)
    if k in (0,1,2,4,5):plate(False)
    pg.text(symbol_run,paper)
    if k not in (4,6):
        with pg.through(symbol_run.path):plate(True)
    if fs:
        pg.center(NAME,fs,cx,cy,'name',WHITE)
    else:
        edge=symbol_run.ink[2]
        pg.center(NAME,(91.,100.,107.,116.)[k-4],edge+77.,cy,'name' if k!=6 else 'message',WHITE,align=0.)

def study2():
    sheet('proof/at-two.jpg',stage,[str(k) for k in range(8)],2,524)
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
