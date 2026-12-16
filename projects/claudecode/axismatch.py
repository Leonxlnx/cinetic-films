"""Two ways to draw the exact same moving sound at the turn into source."""
from proofs import *
from reader import ordinates
import turn

def result(c,a,f,kind,curve=turn.APPROACH):
    c.start(f)
    if kind=='track':turn.player_macro(c,a,f)
    if kind=='strips':turn.turn_bars(c,a,f)
    if kind=='lens':turn.exposed_player(c,a,f,curve)
    if kind=='motion':turn.exposed_roll(c,a,f)
    return c.image()

def inspect(a,b):
    x=ordinates(a)
    y=ordinates(b)
    area=np.abs(x-y)
    patch=area[460:620,820:1100]
    return dict(mean=round(float(area.mean()),3),main=round(float(patch.mean()),3),
               p95=round(float(np.quantile(area,.95)),3),p99=round(float(np.quantile(area,.99)),3),
               affected=round(float(np.mean(area>22.)*100.),3),
               level=round(float(np.mean(x)-np.mean(y)),4))

def survey(tag):
    c=Canvas(W)
    a=Spectrum(c)
    data=[]
    samples=[]
    try:
        for i,f in enumerate((420.,421.,422.,423.)):
            guard.budget(ROOT,10)
            track,cell,exposed,rolled=[result(c,a,f,k) for k in ('track','strips','lens','motion')]
            flatness=inspect(track,cell)
            moving=inspect(exposed,rolled)
            print(f,'base',flatness,'exposed',moving)
            data.append(dict(f=f,source=flatness,moving=moving))
            if f==422.:
                for x,y in ((350,225),(960,540),(1550,700)):
                    for pic in (track,cell,exposed,rolled):
                        samples.append(pic.crop((x-161,y-94,x+161,y+94)))
        c.gpu()
        make_grid(samples,4).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',data)
    finally:c.release()
if __name__=='__main__':survey(sys.argv[1])
