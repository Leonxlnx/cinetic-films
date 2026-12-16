"""Check sub-pixel sidewalls at the onset of the relief against finite linear light."""
from blurstudy import *
import studio
def take(stage):
    read=studio.source
    def src(file):
        s=read(file)
        if file=='press.glsl' and not stage:
            s=s.replace('float d=clamp(at.z,0.,1.);','float d=at.z;')
        if file=='press.glsl' and stage:
            s=s.replace('float d=at.z;','float d=clamp(at.z,0.,1.);')
            if stage==2:s=s.replace('in vec3','centroid in vec3')
        if file=='press.vert' and stage==2:s=s.replace('out vec3','centroid out vec3')
        return s
    studio.source=src
    try:return Detail(352)
    finally:studio.source=read
def probe(scene,f,n):
    scene.zone(*DEFAULT[f][:2])
    scene.exposing=True
    report=[]
    for t in exposures(f,n):
        data=scene.frame(t).read(components=3,dtype='f2',alignment=1)
        rgb=np.frombuffer(data,'f2').astype('f4')
        ok=np.isfinite(rgb)
        bad=(~ok)|(rgb<-.01)|(rgb>5.)
        report.append([t,int(bad.sum()),int((~ok).sum()),float(rgb[ok].max()),float(rgb[ok].min())])
    scene.exposing=False
    return report
def inspect(variant):
    frame=take(variant)
    frame.fp32=True
    record={}
    for f in [1231,166]:
        stats=probe(frame,f,15)
        record[str(f)]=stats
        print(variant,f,'outside',sum(x[1] for x in stats),'infinite',sum(x[2] for x in stats),
              'highest',max(x[3] for x in stats),'lowest',min(x[4] for x in stats),flush=True)
        a=frame.expose(exposures(f,29))
        dest=V/f'edge-{variant}-{f}.png'
        Image.frombytes('RGB',frame.crop,a).save(dest)
    save(V/f'edge-{variant}.json',record)
if __name__=='__main__':inspect(int(sys.argv[1]))

