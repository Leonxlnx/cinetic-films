"""Four 16 by 9 cover studies. Use --write for the chosen angled layout."""
from instrument import *
import reprise as band,threads as loom
from farewell import phrase
from endline import lockup
from timing import FLIP

def logo(c,x,y,width):
    blit(c,lockup(),x-width*.5,y-width*32.5/288.,width)
def concert(c,height,lean=0.):
    c.save();c.skew(.0,lean)
    h=height/3.
    for i in range(3):
        c.save();c.translate(.0,h*(i+.5))
        bleed=87. if i==0 and lean else .0
        c.clipRect(rect(-1002.,-h*.5-bleed,2004.,h+bleed+.71))
        band.stock(c,FLIP,i,h+2.*bleed,.0)
        shade=(band.INK,band.LIME,band.ICE)[i]
        for k in range(3):
            x,w,d=band.measures(i,k,.0)
            if k!=1:
                if i==0:rr(c,x-w*.5-29.,-62.,w+58.,124.,.0,band.GOLD)
                anchor=-501. if not k else 501.
                for j in range(4):rr(c,anchor-32.,(j-1.5)*15.-2.,64.,4.,.0,shade)
            else:
                d=min(d,h*.731)
                if i==2:loom.words(c,i,k,x-11.,14.,w=w,h=d,ink=band.INK)
            loom.words(c,i,k,x,.0,w=w,h=d,ink=shade)
        if i:rr(c,-1002.,-h*.5,2004.,8.,.0,band.INK)
        c.restore()
    c.restore()
def words(c,emboss):
    c.save();c.translate(.0,-107.)
    upper=phrase('Three acts.',1575.,227.,(WIDE,819,-.017,101),89.)
    lower=phrase('One sheet.',1575.,227.,(WIDE,815,-.019,104),87.)
    c.save();c.translate(-13. if emboss else .0,-178.)
    if emboss:
        for i,col in enumerate((0x113EF0,0x028853,0xEF431F)):
            c.save();c.translate(12.*(3.-i),14.9*(3.-i));c.drawPath(upper,paint(col));c.restore()
        c.drawPath(upper,paint(band.INK))
    else:
        c.save();c.clipPath(upper,doAntiAlias=True)
        for i in range(3):
            c.save();c.translate(.0,(i-1)*76.2)
            c.clipRect(rect(-1010.,-38.4,2020.,76.9));band.stock(c,FLIP,i,78.,.0)
            if i==0:rr(c,-1000.,-39.,2000.,78.,.0,0xEB381D,.663)
            c.restore()
        c.restore()
    c.restore()
    c.save();c.translate(.0,136.);c.drawPath(lower,paint(0x121418));c.restore();c.restore()
def image(mode,scale):
    p,c=sheet(1920.,1080.,scale,W)
    c.translate(960.,.0)
    if mode==0:
        concert(c,784.)
        logo(c,.0,928.,642.)
    elif mode==1:
        c.save();c.translate(.0,41.)
        concert(c,759.,-.039)
        c.restore()
        logo(c,-613.,940.,521.)
        block(c,'Three acts. One sheet.',322.,934.,1049.,80.,0x131823,758,WIDE,100,-.029)
    else:
        c.translate(.0,540.)
        words(c,mode==3)
        logo(c,.0,365.,532.)
    return Image.fromarray(pixels(p)).convert('RGB')
if __name__=='__main__':
    if len(sys.argv)>1:
        publish=sys.argv[1]=='--write'
        pick=1 if publish else int(sys.argv[1]);img=image(pick,1.5)
        destination=D/'poster.jpg' if publish else D/'prev'/f'poster-{pick}.jpg'
        img.resize((1920,1080),Image.Resampling.LANCZOS).save(destination,quality=96,subsampling=0)
    else:
        grid=Image.new('RGB',(890,496),(26,30,44))
        for mode in range(4):
            proposal=image(mode,.3333333333)
            grid.paste(proposal.resize((432,243),Image.Resampling.LANCZOS),(458*(mode%2),253*(mode//2)))
        grid.save(D/'cache/covers.jpg',quality=94,subsampling=0)
