from registration import *
from PIL import ImageDraw
import mobile
def prooftext():
    settings=[(1721.,1823.,1.054,65.,38.),(1707.,1814.,.978,107.,32.),(1709.,1802.,.946,98.,44.)]
    read=[1740,1757,1778,1803,1827,1846]
    c=Camera(FORMATS['preview'])
    width,height=435,174
    t=Image.new('RGB',(3*width,(height+18)*len(read)),'#182032')
    g=ImageDraw.Draw(t)
    for col,test in enumerate(settings):
        mobile.HANDLER=test
        for row,f in enumerate(read):
            room()
            with record(c)as d:p=c.picture(f)
            txt=[k for k in d if 'mark.onclick' in k]
            crop=p.crop((0,82,960,466)).resize((width,height),Image.Resampling.LANCZOS)
            x=col*width;y=row*(height+18)
            t.paste(crop,(x,y))
            lum=d[txt[0]][0] if txt else None
            g.text((x+8,y+height+1),f'{f}    {col}    {lum[-1] if lum else "-"}px',fill='white')
    c.finish()
    t.save(V/'handlers-b.jpg',quality=96,subsampling=0)
if __name__=='__main__':prooftext()
