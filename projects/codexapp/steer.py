from pointer_paths import *
from PIL import ImageDraw
def routes():
    c=Camera(FORMATS['preview'])
    width,height=410,137
    times=[2376,2391,2397,2403,2407,2413,2419,2426,2439]
    t=Image.new('RGB',(3*width,(height+17)*(len(times)+1)),'#191a23')
    g=ImageDraw.Draw(t)
    for i,k in enumerate([1,2,3]):
        again.TRAJECTORY=k
        track=paths()
        x=i*width
        for row,f in enumerate(times):
            room()
            pic=c.picture(f)
            crop=pic.crop((56,178,912,464)).resize((width,height),Image.Resampling.LANCZOS)
            y=row*(height+17)
            t.paste(crop,(x,y))
            pt=track[f]
            g.text((x+8,y+height+1),f'{f}   {k}   ({pt.x:.1f}, {pt.y:.1f})',fill='white')
        g0=ImageDraw.Draw(crop)
        for f in range(times[0],times[-1]+1):
            p=track[f]
            X=round((.5*p.x-56)*width/856)
            Y=round((.5*p.y-178)*height/286)
            r=1
            g0.ellipse((X-r,Y-r,X+r,Y+r),fill='#1b42fc'if p.asset=='pointer'else '#fd635a')
        t.paste(crop,(x,len(times)*(height+17)))
    c.finish()
    t.save(V/'steer-b.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    d=paths()
    o=report(d)
    summarize(o)
    save(SEE/'pointer-paths.json',o)
    routes()
