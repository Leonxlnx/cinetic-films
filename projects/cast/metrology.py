"""Private numerical preflight. There is no movie encoder in this module.
A synthetic still checks the exact range conversion. A few unrelated
individual poses check costly operations and representative color samples.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import io
from PIL import Image
from encode import *
from exposure import resting,shutter


def chips():
    colors=(0x000000,0x151515,0x1C1B1A,0xD63E43,0xFF6363,0x67B6FF,0xF5F4F1,0xFFFFFF,
            0xFF0000,0x00FF00,0x0000FF,0xFFFF00,0xFF00FF,0x00FFFF,0x808080,0xFAFAFA)
    height,span=32,32
    width=span*len(colors)
    source=Image.new("RGB",(width,height))
    for j,key in enumerate(colors):
        rgb=tuple((key>>s)&255 for s in (16,8,0))
        source.paste(rgb,(j*span,0,j*span+span,height))
    family={}
    expected=[]
    for j,key in enumerate(colors):
        r,g,b=(q/255 for q in source.getpixel((j*span+16,16)))
        y=.2126*r+.7152*g+.0722*b
        u=(b-y)/(2*(1-.0722))
        v=(r-y)/(2*(1-.2126))
        expected.append([round(16+219*y),round(128+224*u),round(128+224*v)])
    bin=io.BytesIO()
    source.save(bin,"PNG")
    for mode,cvt in (("primary",ZCOLOR),("alternate",SCOLOR)):
        spatial=("[0:v]"+cvt+TAG+",extractplanes=y+u+v[y][u][v];[u][v]hstack=inputs=2[uv];"
                 "[y][uv]vstack=inputs=2[mapped]")
        cmd=[*FF,*FLAGS_INPUT,"-f","image2pipe","-c:v","png","-i","pipe:0","-filter_complex",spatial,
            "-map","[mapped]","-frames:v","1","-pix_fmt","gray","-c:v","png","-threads:v","1",
            "-f","image2pipe","pipe:1"]
        proc=sp.run(cmd,input=bin.getvalue(),capture_output=True,timeout=70,cwd=ROOT,creationflags=FLAGS)
        if proc.returncode:
            print("chart",mode,proc.stderr.decode("utf8","replace")[-860:],flush=True)
            family[mode]=dict(error=proc.returncode)
            continue
        raw=np.array(Image.open(io.BytesIO(proc.stdout)),dtype=np.int16)
        actual=[]
        for i,k in enumerate(colors):
            cx=i*span+span//2
            y=int(raw[16,cx])
            u=int(raw[40,cx//2])
            v=int(raw[40,width//2+cx//2])
            actual.append([y,u,v])
        diff=np.array(actual)-np.array(expected)
        worst=int(np.max(np.abs(diff)))
        print("chart",mode,"maximum error",worst,"brand red",actual[4],expected[4],flush=True)
        family[mode]=dict(actual=actual,worst=worst,error=0)
    report=dict(rgb=["%06X"%x for x in colors],expected=expected,methods=family)
    write_json(REVIEW/"matrix.json",report)
    return report


def pressure():
    guard.budget(ROOT,10)
    lens=Camera(quality="point",draw=lambda c,t:signature_film(c,t,mode="leaflet"))
    cases=[90,372,403,612,736,943,1322,1636,1927,1935,2167,2581]
    result={}
    for f in cases:
        guard.budget(ROOT,10)
        before=time.perf_counter(),time.process_time()
        pic=lens.frame(f)
        cost=time.perf_counter()-before[0],time.process_time()-before[1]
        assert int(pic[0,0,3])==255
        profile=plan(f)
        result[f]={"wall":round(cost[0],4),"cpu":round(cost[1],4),"samples":profile.samples}
        print("pose",f,result[f],flush=True)
    write_json(REVIEW/"pose-cost.json",result)


def sample_timing():
    from exposure import REST,MOVES
    # Compare weights on all possible 8-bit inputs. Never average in display code.
    for n in (3,5,7,9,11):
        data=shutter(n)
        assert np.min(np.sum([x.astype(np.uint32) for _,x in data],axis=0))>=0
    assert all(0<=a<b<TOTAL for a,b in REST)
    assert all(b<c for (a,b),(c,d) in zip(REST,REST[1:]))
    assert all(0<=m.a<m.b<=TOTAL for m in MOVES)


if __name__=="__main__":
    sample_timing()
    chips()
    pressure()
    if "music" in sys.argv[1:]:
        import assembly
        import soundcheck
        assembly.perform("H")
        soundcheck.audition_aac("H")
