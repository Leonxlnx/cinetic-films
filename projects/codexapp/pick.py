from registration import *
from PIL import ImageDraw
import again,comments,handlers
def outgoing():
    settings=[(1657.,1074.,420.,331.),(1657.,923.,371.,267.),(1702.,810.,492.,217.)]
    read=[606,611,615,623,2351,2368,2382,2395,2406]
    c=Camera(FORMATS['preview'])
    width,height=417,183
    t=Image.new('RGB',(3*width,(height+18)*len(read)),'#182032')
    g=ImageDraw.Draw(t)
    for col,test in enumerate(settings):
        comments.SUBMIT_START=test[:2]
        again.FOCUS_START=test[2:]
        for row,f in enumerate(read):
            room()
            with record(c)as d:p=c.picture(f)
            crop=p.crop((0,120,960,540)).resize((width,height),Image.Resampling.LANCZOS)
            x=col*width;y=row*(height+18)
            t.paste(crop,(x,y))
            pt=d.get('pointer',[[0,0,0]])[0]
            g.text((x+8,y+height+1),f'{f}   {col}   ({pt[1]}, {pt[2]})',fill='white')
    c.finish()
    t.save(V/'pick.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    handlers.prooftext()
    outgoing()
