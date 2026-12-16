"""Three concepts for a pinch. A row is an idea, a column an input pair."""
from film import *
from PIL import Image,ImageDraw,ImageFont
import reed
def cards():
    variants=[reed.RT_OPEN,reed.RT_IN,reed.RT_WAIST]
    choices=[(0,0),(.7,0),(0,.62),(.7,.62),(.27,.40)]
    out=Image.new('RGB',(1408,3*318+58),'#212125')
    d=ImageDraw.Draw(out)
    face=ImageFont.truetype(str(A/'Inter.ttf'),19)
    for i,rt in enumerate(variants):
        reed.RT=rt
        for j,(b,h) in enumerate(choices):
            owner,c,a=sheet(382)
            field(c,INK)
            v=Voice(play=1,bass=b,highs=h,skin=2,open=h*.94,sheen=(.22*h/.62-.18*b/.7))
            stage(c,v,CX,CY,640)
            tile=Image.fromarray(a).convert('RGB').crop((200,36,480,350))
            x=4+j*280;y=4+i*318
            out.paste(tile,(x,y))
            if i==0:d.text((x+78,974),['At rest','Bass','Highs','Both peaks','One attack'][j],font=face,fill=PAPER)
    out.save(P/'chambers.jpg',quality=96,subsampling=0)
def context():
    phases=[1588,1675,1848,2061]
    out=Image.new('RGB',(1504,648),'#252529')
    for i,rt in enumerate([reed.RT_OPEN,reed.RT_IN,reed.RT_WAIST]):
        reed.RT=rt
        for j,f in enumerate(phases):
            owner,c,a=sheet(210)
            show(c,f)
            out.paste(Image.fromarray(a).convert('RGB'),(2+j*376,2+i*216))
    out.save(P/'chambers-context.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    cards()
    context()
    from witness import scope
    print('Independent EBU scan',scope(M/'master.m4a','master'))
