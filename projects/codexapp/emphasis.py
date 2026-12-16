from registration import *
from PIL import ImageDraw
import mobile
def study():
    choices=[(.0,.0,.0),(.171,.20,.72),(.236,.36,1.)]
    read=[1707,1731,1757,1790,1810,1846,1858]
    c=Camera(FORMATS['final'])
    width,height=390,157
    t=Image.new('RGB',(3*width,(height+18)*len(read)),'#182032')
    g=ImageDraw.Draw(t)
    info={}
    for col,test in enumerate(choices):
        mobile.PUSH=test
        for row,f in enumerate(read):
            room()
            with record(c)as d:p=c.picture(f)
            crop=p.crop((0,148,1920,920)).resize((width,height),Image.Resampling.LANCZOS)
            x=col*width;y=row*(height+18)
            t.paste(crop,(x,y))
            measurements={k:min(v,key=lambda e:abs(e[0]-f))[1:]for k,v in d.items()if ('(hover: none)' in k or 'mark.onclick'in k or 'logo.toggle()'in k)}
            info[str(col)+'/'+str(f)]=measurements
            g.text((x+8,y+height+1),f'{f}   {col}',fill='white')
    c.finish()
    t.save(V/'emphasis.jpg',quality=97,subsampling=0)
    save(SEE/'emphasis.json',info)
if __name__=='__main__':
    study()
    import steer
    steer.routes()
