from registration import *
import entry
from PIL import ImageDraw
def opening():
    choices=[(94.,79.),(91.,80.),(91.5,83.)]
    frames=[78,82,84,86,88,91,97]
    width,height=390,170
    page=Image.new('RGB',(width*len(choices),(height+17)*len(frames)),'#182032')
    g=ImageDraw.Draw(page)
    c=Camera(FORMATS['final'])
    for j,(end,start) in enumerate(choices):
        entry.SPLIT_END,entry.TITLE_IN=end,start
        for i,k in enumerate(frames):
            room()
            a=c.picture(k)
            x=j*width;y=i*(height+17)
            if i==0:
                a=a.crop((0,122,1920,958)).resize((width,height),Image.Resampling.LANCZOS)
            else:
                a=a.crop((343,450,733,620))
            page.paste(a,(x,y))
            g.text((x+8,y+height+1),f'{k}    spread end {end}    type in {start}',fill='white')
    c.finish()
    page.save(V/'air.png')
if __name__=='__main__':opening()
