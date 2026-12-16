from registration import *
from PIL import ImageDraw
import revision
def timings():
    cases=[(.0,.172),(.416,.189),(.582,.182)]
    frames=[931,941,950,957,964,971,977,988]
    width,height=390,219
    page=Image.new('RGB',(3*width,(height+17)*len(frames)),'#191a26')
    g=ImageDraw.Draw(page)
    c=Camera(FORMATS['final'])
    data={}
    for j,item in enumerate(cases):
        revision.ROLL=item
        a=np.array([revision.pour_time(f)for f in np.arange(906.,1022.001,.25)])
        assert np.all(np.diff(a)>0.)and a[0]==0. and a[-1]==1.
        vel=np.gradient(a,.25)
        b=np.arange(906.,1022.001,.25)[(a>.422)&(a<.57)]
        data[j]=dict(in_time=float(b[0]),out_time=float(b[-1]),minimum=float(vel.min()),maximum=float(vel.max()))
        print(j,data[j])
        for i,k in enumerate(frames):
            room()
            a=c.picture(k)
            x=j*width;y=i*(height+17)
            page.paste(a.resize((width,height),Image.Resampling.LANCZOS),(x,y))
            g.text((x+7,y+height+1),f'{k}    {j}     progress   {revision.pour_time(k):.3f}',fill='white')
    c.finish()
    save(SEE/'rolls.json',data)
    page.save(V/'rolls.jpg',quality=97,subsampling=0)
if __name__=='__main__':timings()
