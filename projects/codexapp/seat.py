from registration import *
from joints import sample
def compare():
    from PIL import ImageDraw
    c=Camera(FORMATS['final'])
    t=Image.new('RGB',(1260,588),'#181825')
    g=ImageDraw.Draw(t)
    for i,f in enumerate([2483,2488,2491,2494,2496,2500]):
        room()
        print('bar',f,positions(c,f))
        b=c.picture(f)
        x=i%3*420;y=i//3*294
        t.paste(b.crop((752,411,1172,686)),(x,y))
        g.text((x+8,y+276),str(f),fill='white')
    c.finish()
    t.save(V/'seat.png')
if __name__=='__main__':
    compare()
    sample('joints2',[(1846,565,354),(1846,1449,603),(2305,288,125),(2458,509,515),(2503,886,523)])
