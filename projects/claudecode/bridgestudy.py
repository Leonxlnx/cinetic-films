"""Four static arrangements for the relationship between marker and recording."""
from dataclasses import replace
from pressurecheck import *
import replay
import pressurecheck as gauge

OLD=replace(TOUCH,face=96.,crest=.0,compensate=.0,contact=.0)
MOUNTS=(OLD,
        replace(OLD,face=137.,compensate=.79,contact=.94),
        replace(OLD,face=117.,crest=21.,compensate=.64,contact=.81),
        replace(OLD,face=116.,crest=22.,compensate=1.,contact=1.09))

def analyze():
    points=[]
    for f in np.arange(2097.25,2184.,.125):
        p=position_at(f)
        radius=6.4
        if load(f)<.002:continue
        pin=front_depth(f,160.+1600.*p)
        mark=np.arange(320)*5.+2.5
        j=np.where(abs(mark-1600.*p)<radius)[0]
        clearance=min(front_depth(f,160.+mark[i])-contact_depth(f,i) for i in j)
        safe,gap,y,x=bracket(f,pointer(f)[0])
        px,py=pointer_screen(f)
        points.append((f,pin,clearance,clearance/load(f),safe,gap,y,x,px,py))
    data=np.asarray(points)
    def ext(k):
        q=data[:,k]
        return [round(float(x),2) for x in (q.min(),data[q.argmin(),0],q.max(),data[q.argmax(),0])]
    def speed(k):
        q=np.diff(data[:,k])/.125
        return [round(float(x),2) for x in (q.min(),q.max(),np.abs(np.diff(q)).max()/.125)]
    return dict(height=ext(1),slack=ext(2),relative=ext(3),safe=ext(4),ruler=ext(5),name_y=ext(6),
                name_speed=speed(6),cursor_y=ext(9),cursor_speed=speed(9))

def sample(tag):
    c=Canvas(W)
    a=Spectrum(c)
    zoom=[]
    wide=[]
    clock=[]
    report=[]
    for i,arr in enumerate(MOUNTS):
        guard.budget(ROOT,10)
        replay.TOUCH=gauge.TOUCH=arr
        result=analyze()
        report.append(result)
        print(i,result,flush=True)
        for f in (2113,2127,2159):
            c.start(f)
            play(c,a,f)
            img=c.image()
            wide.append(img.resize((432,243),Image.Resampling.LANCZOS))
            px,py=map(round,pointer_screen(f))
            zoom.append(img.crop((px-147,py-108,px+147,py+108)))
            at=bracket(f,pointer(f)[0])
            tx,ty=round(at[3]),round(at[2])
            clock.append(img.crop((tx-209,ty-76,tx+209,ty+76)))
    c.gpu()
    c.release()
    replay.TOUCH=gauge.TOUCH=TOUCH
    exportjson('test/'+tag+'.json',report)
    for name,pics in (('wide',wide),('native',zoom),('reading',clock)):
        make_grid(pics,3).save('proof/'+tag+'-'+name+'.png',compress_level=2)

if __name__=='__main__':sample(sys.argv[1])

