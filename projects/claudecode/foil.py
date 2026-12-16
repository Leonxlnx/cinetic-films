from firstlight import *
from proofs import make_grid

def studies():
    c=Canvas(1920)
    a=Spectrum(c)
    sheets=[]
    for i,scenes in enumerate([(12,57,79,97,128),(65,72,75,78,82)]):
        small=[]
        detail=[]
        for style in range(3):
            for f in scenes:
                c.start(f)
                exposed(c,a,f,style,stock=float(style==1),pigment=float(style==2))
                pic=c.image()
                if not i:
                    anchor={12:(515,376),57:(1487,374),79:(1005,587),97:(696,366),128:(1283,737)}[f]
                    x,y=anchor
                    detail.append(pic.crop((x-177,y-138,x+177,y+138)))
                small.append(pic.resize((364,205),Image.Resampling.LANCZOS))
            guard.budget(ROOT,10)
        make_grid(small,5).save('proof/foil-'+str(i)+'.jpg',quality=96,subsampling=0)
        if detail:make_grid(detail,5).save('proof/foil-grain.png',compress_level=2)
    c.gpu()
    c.release()
    size()
if __name__=='__main__':studies()

