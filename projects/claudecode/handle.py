"""Static material comparisons, at the same instants of the reverse stroke."""
from replay import *
from proofs import make_grid
from pressurecheck import bracket

MATERIALS=(Handle(),Handle(.24,.78,.0,'A32D14'),Handle(.18,1.13,.68,'A62F15'),Handle(.215,1.7,.32,'AF381A'))

def printed(tag):
    c=Canvas(W)
    a=Spectrum(c)
    crops=[]
    paper=[]
    broad=[]
    traces=[]
    for f in (2119,2127,2135):
        guard.budget(ROOT,10)
        state=overhead(f,160.+position_at(f)*1600.)
        x,y=map(round,state(160.+position_at(f)*1600.,420.))
        hi=bracket(f,pointer(f)[0])
        px,py=round(hi[3]),round(hi[2])
        for j,style in enumerate(MATERIALS):
            c.start(f)
            play(c,a,f,style)
            pic=c.image()
            crops.append(pic.crop((x-120,y-146,x+120,y+146)))
            paper.append(pic.crop((px-197,py-66,px+197,py+132)))
            broad.append(pic.resize((352,198),Image.Resampling.LANCZOS))
            center=np.asarray(pic,dtype='i2')[y-1:y+2,x-14:x+15]
            rgb=center.mean(axis=0).round(1)
            y709=rgb@np.array([.2126,.7152,.0722])
            print(f,j,'marker center',rgb[14].tolist(),'contrast',np.round(y709[2::4],1).tolist())
            traces.append(dict(f=f,j=j,xy=[x,y],rgb=rgb.tolist(),y=y709.round(1).tolist()))
    c.gpu()
    c.release()
    exportjson('test/'+tag+'.json',traces)
    for name,pics in (('tip',crops),('label',paper),('view',broad)):
        make_grid(pics,4).save('proof/'+tag+'-'+name+'.png',compress_level=2)

if __name__=='__main__':printed(sys.argv[1])

