"""Light and shadow tests during the last moments of the hinge travel."""
from dailies import Strip
from cut import *
import json

def row(plate,i,n,frame,name):
    x=6+(i%plate.n)*(plate.width+6)
    y=6+(i//plate.n)*(plate.h+24)+plate.h+1
    plate.pen.rectangle((x,y,x+plate.width,y+18),fill=(12,13,16))
    plate.pen.text((x+2,y+2),f'f{frame}     '+name,fill=(201,205,209))
def test(film,folder):
    closure=[2394,2397,2400,2402,2404,2405]
    start=[2215,2216,2277,2326,2342]
    near=Strip('clearance',range(15),394,3)
    seal=Strip('seal',range(18),394,3)
    detail=Strip('seal-zoom',range(18),336,3,h=155)
    wall=Strip('wall',range(15),314,3,h=141)
    values=[]
    for j,(scale,shade) in enumerate([(1.,.0),(1.159,.57),(1.258,.91)]):
        film.scorestage.clearance=scale
        film.pods.shade=shade
        for i,k in enumerate(start):
            budget(HERE)
            a=film.frame(k/60.)
            base=3*i+j
            near.add(base,a)
            wall.add(base,a[73:214,276:590])
            for s in [near,wall]:row(s,base,i,k,f'radial factor {scale:.3f}')
        for i,k in enumerate(closure):
            budget(HERE)
            a=film.frame(k/60.)
            base=3*i+j
            seal.add(base,a)
            cut=a[103:258,312:648]
            detail.add(base,cut)
            for s in [seal,detail]:row(s,base,i,k,f'shadow {shade:.2f}')
            values.append(dict(frame=k,shadow=shade,rim=float(a[188:232,387:526,1].mean())))
    for s in [near,seal,detail,wall]:s.save(folder)
    (folder/'rim.json').write_text(json.dumps(values,indent=2),'utf8')
if __name__=='__main__':
    folder=HERE/'dock-g';folder.mkdir(exist_ok=True,parents=True)
    test(Film(960,4),folder)
