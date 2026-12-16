from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import threads as loom
from typecase import *
source=loom.types()
def params(i,tracking):
    word=ROWS[i][1]
    w,h,weight,family,width,track,slant=source[i][1]
    track+=tracking
    left,right=word.split(' ')
    def words(t):
        p,em,advance=shape(t,family,weight,track,width)
        b=p.computeTightBounds()
        return b.left()/em,b.right()/em,b.width()/em,advance
    start,edge,L,ll=words(left)
    p,e,R,rr=words(right)
    x,y,total,T=words(word)
    gap=(total-R-L)/total
    return (w,h,weight,family,width,track,slant),gap
def draw(trials):
    s=.75
    p,c=sheet(3*560.,len(trials)*178.,s,0x151821)
    for k in range(3):
        x=560.*k
        for j,test in enumerate(trials):
            facts,gap=params(k,test)
            y=j*178.+74.
            rr(c,x+3.,y-69.,554.,133.,.0,loom.BODY[k])
            w,h,weight,family,width,track,slant=facts
            block(c,ROWS[k][1],x+280.,y-3.,w,h,loom.FACE[k],weight,family,width,track,slant=slant)
            label(c,f'{track:+.3f} em     {gap*100:.2f}%     {gap*w*.203:.1f} px',x+280.,y+81.,21.,457,0xD4D4DB,align=.5)
    im=Image.fromarray(pixels(p))
    r=Image.new('RGB',(1260,round(im.height*1.272)+5),(22,26,37))
    r.paste(im,(0,0));r.paste(im.resize((341,round(im.height*.270)),Image.Resampling.LANCZOS),(453,im.height+3))
    r.save(D/'cache/spacings.png')
if __name__=='__main__':draw((.0,.016,.034,.057))
