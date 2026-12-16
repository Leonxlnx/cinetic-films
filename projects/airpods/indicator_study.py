"""Production-scale exposure test for the case light.

The LED has a separate emitting material and opacity texture. Draw the
underlying white shell first and let the measured profile soften the rim.
The first column replays the earlier binary cutoff.
"""
from cut import *
import core
from treatment import view
from indicator import load,measure
from PIL import ImageDraw
import json

FRAMES=(2277,2326,2332,2342,2405,2470)
MODE=['Earlier','Opacity map','Coated','Narrow']
PATCH='''
    if(mat==17){
        float r=texture(ledA,uv).r;
        vec3 emission=pow(texture(ledC,uv).rgb,vec3(2.2));
        if(version==0){
            if(led<.0001||r<.2)discard;
            outColor=vec4(emission*led*4.,1.);
            return;
        }
        if(indicator==0)discard;
        float rate=smoothstep(.11,.48,led);
        float mask=clamp((r-.039)/.961,.0,1.);
        float power=4.;
        if(version==2){
            power=2.5;
            mask=smoothstep(.04,.89,r);
        }else if(version==3){
            power=2.91;
            mask*=mask;
        }
        outColor=vec4(emission*led*power,mask*(.07+.93*rate));
        return;
    }
'''
def testshader(source):
    source=source.replace('uniform float bulb;','uniform float bulb; uniform int version,indicator;')
    a=source.index('    if(mat==17){')
    b=source.index('    vec3 n=normalize(N);',a)
    return source[:a]+PATCH+source[b:]
class Test:
    def __init__(self,width=416):
        self.shader=core.shader
        self.original=core.project
        core.shader=lambda name:testshader(self.shader(name)) if name=='pod.frag' else self.shader(name)
        self.master=camera=Film(width,4)
        self.pods=pods=camera.pods
        self.pods.indicator=False
        self.ctx=ctx=pods.ctx
        self.raw=pods.draw
        self.pods.draw=self.draw
        self.master.scorestage.silk=lambda *a,**kw:None
        self.master.words.show=lambda *a,**kw:None
        self.position=v=load()
        visibility=np.ones((len(v),4),'f2')
        self.led=ctx.vertex_array(pods.p,[(ctx.buffer(v),'3f 3f 2f 1f','vert','norm','tex','mt'),
                                          (ctx.buffer(visibility),'4f2','visibility')])
    def draw(self,poses,h=5,d=16,view=None,**kw):
        p=self.pods.p;ctx=self.ctx
        bind(p,version=self.version,indicator=0)
        self.raw(poses,h,d,view,**kw)
        if 2 in poses:
            if view is None:view=T(0,0,-d)
            bind(p,MV=view@poses[2],part=2,indicator=1)
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.master.lens.ms.depth_mask=False
            self.led.render()
            self.master.lens.ms.depth_mask=True
            ctx.disable(gl.BLEND)
    def frame(self,k,version):
        self.version=version
        size=self.master.lens.size
        target=np.round(measure(self.position,k)[0]).astype(int)
        origin=target-np.array(size)//2
        core.project=view(self.original,size,origin)
        return np.ascontiguousarray(self.master.frame(k/60.))

def run(folder):
    lab=Test()
    w=288;h=242
    out=Image.new('RGB',(4*(w+8)+8,len(FRAMES)*(h+8)+8),(12,13,16))
    pen=ImageDraw.Draw(out)
    checks=[]
    for j,k in enumerate(FRAMES):
        for i in range(4):
            budget(HERE)
            a=lab.frame(k,i)
            cx=a.shape[1]//2;cy=a.shape[0]//2
            x=8+i*(w+8);y=8+j*(h+8)
            stage=Image.fromarray(a[cy-60:cy+48,cx-w//2:cx+w//2])
            inset=a[cy-21:cy+21,cx-56:cx+56]
            out.paste(stage,(x,y))
            crop=Image.fromarray(inset).resize((w,108),Image.Resampling.NEAREST)
            out.paste(crop,(x,y+112))
            field=inset[:,:,1].astype(float)-inset[:,:,0].astype(float)
            count=int((field>26).sum())
            pen.text((x+3,y+222),f'{MODE[i]}     f{k}     {count}px',fill=(205,208,214))
            checks.append(dict(frame=k,variant=i,count=count,green_max=round(float(field.max()),2)))
    out.save(folder/'light-test.png',compress_level=2)
    (folder/'light-test.json').write_text(json.dumps(checks,indent=2),'utf8')
if __name__=='__main__':run(HERE/'dock-g')
