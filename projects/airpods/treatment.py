"""One-to-one off-axis view of a selected patch of the real camera.

The production camera, surface and shutter stay unchanged. Only the GL
viewport and the diagnostic shader differ. Read all four MSAA samples of
selected pixels before resolving them, then compare material remedies.
"""
from cut import *
import core
from PIL import ImageDraw
import json

STEM=(744,328)
PEAKS=[(984,450),(923,466),(837,460),(930,465),(829,457),(859,464),(847,462)]
READ='''#version 430
uniform sampler2DMS frames;
uniform int channel;
out vec4 outColor;
void main(){
    ivec2 q=ivec2(gl_FragCoord.xy);
    outColor=texelFetch(frames,q,channel);
}
'''
ADD='''
    float coneSize=length(fwidth(n));
    float excursion=clamp(.31*length(fwidth(R)),0.,.61);
    if((filterMode&1)!=0)blur=sqrt(blur*blur+excursion*excursion);
'''
CORRECT='''
    float slope=1.-smoothstep(.0,.147,facing);
    float width=clamp(coneSize*.47,.0,.79);
    float lo=max(.0,facing-width);
    float hi=min(1.,facing+width);
    float avg=(pow(1.-lo,6.)-pow(1.-hi,6.))/(6.*max(.00001,hi-lo));
    if((filterMode&2)!=0&&width>.001)
        F=mix(f0,.76,avg);
'''
LIMIT='''
    if((filterMode&4)!=0)
        glossy*=1.-.86*slope*smoothstep(.04,.26,coneSize);
    if((filterMode&8)!=0)
        glossy*=mix(.12,1.,smoothstep(-.04,.025,dot(n,V)));
'''
DUMP='''
    if(diagnostic==1)outColor=vec4(float(mat),dot(N,V),coneSize,bend);
    if(diagnostic==2)outColor=vec4(max(result.r,result.b),glossy,F,ao);
    if(diagnostic==3)outColor=vec4(streetRay,float(bitCount(gl_SampleMaskIn[0])));
'''
def variant(src,centroid=False):
    src=src.replace('centroid in ','in ')
    a=src.replace('uniform float bulb;','uniform float bulb; uniform int filterMode,diagnostic;')
    a=a.replace('    float ao=mat',ADD+'    float ao=mat')
    a=a.replace('    F*=tip',CORRECT+'    F*=tip')
    a=a.replace('    float visibility=',LIMIT+'    float visibility=')
    a=a.replace('wire==1?max(.01,-pos.z):1.);','wire==1?max(.01,-pos.z):1.);'+DUMP)
    if centroid:
        for line in ['in vec3 pos,N;','in vec4 sky;','in vec2 uv;']:
            a=a.replace(line,'centroid '+line)
    return a
def view(orig,size,upper):
    def perspective(*args,**kwargs):
        p=orig(*args,**kwargs)
        x,y=upper;w,h=size
        shift=((x+w*.5)/960.-1.,1.-(y+h*.5)/540.)
        p[0]=(p[0]-p[3]*shift[0])*(1920./w)
        p[1]=(p[1]-p[3]*shift[1])*(1080./h)
        return p
    return perspective
class Lab:
    def __init__(self,width=384):
        self.shader=core.shader
        self.orig=core.project
        core.shader=lambda name:variant(self.shader(name)) if name=='pod.frag' else self.shader(name)
        self.film=film=Film(width,4)
        self.lens=lens=film.lens
        self.pods=film.pods
        self.ctx=ctx=lens.ctx
        film.city.draw=lambda *a,**k:None
        film.lens.rack=lambda *a,**k:None
        film.words.show=lambda *a,**k:None
        film.scorestage.silk=lambda *a,**k:None
        film.pods.vehicle_gain=0.
        self.ms=ctx.texture(lens.size,4,samples=4,dtype='f2')
        lens.ms=ctx.framebuffer([self.ms],ctx.depth_renderbuffer(lens.size,samples=4))
        self.temp=ctx.texture(lens.size,4,dtype='f2')
        self.target=ctx.framebuffer([self.temp])
        self.p,self.a=lens.fs(READ)
    def use_centroid(self):
        core.shader=lambda name:variant(self.shader(name),True) if name=='pod.frag' else self.shader(name)
        master=Pods(self.lens,joined_edges=True)
        self.film.pods=self.pods=master
        self.film.scorestage.pods=master
    def configure(self,upper,mode=0,debug=0):
        core.project=view(self.orig,self.lens.size,upper)
        bind(self.pods.p,filterMode=int(mode),diagnostic=int(debug))
    def exposed(self,frame,upper,mode=0,temporal=1):
        self.configure(upper,mode)
        return np.ascontiguousarray(self.film.frame(frame/60.,temporal))
    def probes(self,frame,points,origin=STEM):
        results={}
        x,y=origin
        for mode,group in [(1,'surface'),(2,'color'),(3,'reflected')]:
            self.configure(origin,debug=mode)
            self.film.expose(frame/60.)
            self.ctx.enable_only(0)
            self.target.use();self.ms.use(0)
            for i in range(4):
                bind(self.p,frames=0,channel=i)
                self.a.render(vertices=3)
                buf=np.frombuffer(self.temp.read(),np.float16).reshape(self.lens.h,self.lens.w,4)[::-1]
                for px,py in points:
                    name=f'{px},{py}'
                    a=results.setdefault(name,{})
                    fields=a.setdefault(group,[])
                    fields.append(buf[py-y,px-x].astype(float).round(5).tolist())
        return results

def run(folder):
    lab=Lab()
    w,h=lab.lens.size
    out=Image.new('RGB',(3*(w+6)+6,4*(h+25)+6),(12,13,16))
    pen=ImageDraw.Draw(out)
    results=[]
    for centroid in [False,True]:
        if centroid:lab.use_centroid()
        samples=lab.probes(430,PEAKS)
        name='centroid' if centroid else 'center'
        (folder/f'{name}-probe.json').write_text(json.dumps(samples,indent=2),'utf8')
        for q,a in list(samples.items())[:2]:print(name,q,a['surface'],a['color'],flush=True)
        for j,mode in enumerate([0,1,2,4,7,15]):
            budget(HERE)
            preview=lab.exposed(430,STEM,mode,1)
            img=Image.fromarray(preview)
            g=np.asarray(img.convert('L')).astype(int)
            vals=np.stack([g[dy:dy+126,dx:dx+287] for dy in [57,58,59] for dx in [37,38,39]])
            peak=vals[4]-np.median(vals,0)
            noise=int((peak>31.).sum())
            strength=int(peak.max())
            record=dict(centroid=centroid,mode=mode,bad=noise,maximum=strength)
            results.append(record);print(record,flush=True)
            i=6*int(centroid)+j
            x=6+(i%3)*(w+6);y=6+(i//3)*(h+25)
            out.paste(img,(x,y))
            pen.text((x+3,y+h+3),f'{name}    {mode}     outliers {noise}    peak {strength}',fill=(204,207,218))
    out.save(folder/'lighting.png',compress_level=2)
    (folder/'lighting.json').write_text(json.dumps(results,indent=2),'utf8')
if __name__=='__main__':
    folder=HERE/'cone-h';folder.mkdir(exist_ok=True,parents=True)
    run(folder)
