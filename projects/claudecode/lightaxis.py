"""Choose an aperture and light response by matching the turn on the same axis."""
from axismatch import *

OPTIONS=((.13,7),(.84,11),(1.,17),(1.,25))
def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    data=[]
    samples=[]
    try:
        # Keep the scene fixed at the actual axis. Every comparison uses the
        # exact same time through two quite different drawing methods.
        f=422.
        for light,attack in OPTIONS:
            guard.budget(ROOT,10)
            c.start(f)
            turn.exposed_player(c,a,f,brightness=light)
            lens=c.image()
            c.start(f)
            turn.exposed_roll(c,a,f,attack=attack)
            print_=c.image()
            report=inspect(lens,print_)
            print(light,attack,report)
            data.append(dict(light=light,samples=attack,comparison=report))
            for x,y in ((350,225),(1550,700)):
                for pic in (lens,print_):
                    samples.append(pic.crop((x-140,y-83,x+140,y+83)))
        c.gpu()
        make_grid(samples,4).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',data)
    finally:c.release()
if __name__=='__main__':study(sys.argv[1])
