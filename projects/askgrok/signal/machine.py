"""Two targets. Native OpenGL studies and a real-time browser stage share the same shaders."""
from studio import *
import moderngl as gl
import time,struct,functools
def loadtex(name):
    with (A/(name+'.tex')).open('rb') as r:
        w,h,n=struct.unpack('<III',r.read(12))
        return (w,h),n,r.read()
def shader(stage):
    src=(P/(stage+'.glsl')).read_text('utf8')
    return re.sub(r'#include <([a-z0-9_]+)>',lambda m:shader(m[1]),src)
attributes={
  'iris':('crest','salt','words'),
}
vert="""#version 330
out vec2 st;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    st=p;
    gl_Position=vec4(p*2.-1.,0.,1.);
}"""
def floattex(name):
    with (A/(name+'.flt')).open('rb') as r:
        w,h,n=struct.unpack('<III',r.read(12))
        return (w,h),n,r.read()
def vertex(name):
    s=(P/(name+'.vert')).read_text('utf8')
    return (shader('library').split('out vec4 fragColor;',1)[1]+s if name in ('lattice','relay','copies','send') else s)
def projection(stage):
    if stage in ('copies','send'):return '#version 330\n'+vertex(stage)
    if stage in ('count','relay'):return '#version 330\n'+vertex('lattice' if stage=='count' else 'relay')
    if stage=='filaments':return '#version 330\n'+(P/'spray.vert').read_text('utf8')
    return '#version 330\n'+(P/'cast.vert').read_text('utf8') if stage in ('portraits','placement') else vert
class Pass:
    def __init__(self,ctx,stage):
        src='#version 330\n'+shader('library')+'\n'+shader(stage)+'\n'
        try:self.program=ctx.program(vertex_shader=projection(stage),fragment_shader=src)
        except Exception as e:
            m=re.search(r'(?:0:|0\()([0-9]+)',str(e))
            if m:
                i=int(m[1])
                print('\n'.join(f'{j+1} {line}' for j,line in enumerate(src.splitlines()) if abs(i-j)<=6))
            raise
        self.vao=ctx.vertex_array(self.program,[])
        self.stage=stage
    def execute(self,target,f,sources,extra):
        fb=target[1]
        fb.use()
        p=self.program
        def put(k,x):
            if k in p:p[k].value=x
        put('size',tuple(float(v) for v in fb.size))
        put('frame',float(f))
        for i,(name,tex) in enumerate(sources.items()):
            if name in p:
                tex.use(location=i);p[name].value=i
        for key,value in extra.items():put(key,value)
        if self.stage=='filaments':
            v=4 if extra['scatter']==1 else 2*(extra['steps']+1)
            self.vao.render(gl.TRIANGLE_STRIP,vertices=v,instances=extra['count'])
        elif self.stage in ('count','relay','copies','send'):self.vao.render(gl.TRIANGLE_STRIP,vertices=4,instances=extra['count'])
        elif self.stage in ('portraits','placement'):
            self.vao.render(gl.TRIANGLES,vertices=6,instances=extra['count'])
        else:self.vao.render(gl.TRIANGLES,vertices=3)
    def destroy(self):
        self.vao.release();self.program.release()

class Engine:
    def __init__(self,w,h,format='f2',ctx=None,fast=False):
        self.w,self.h=w,h
        self.own=not ctx
        self.ctx=ctx or gl.create_standalone_context(require=330)
        self.ctx.enable_only(gl.NOTHING)
        self.passes={}
        self.source={}
        self.depth={}
        self.targets={}
        self.format=format
        self.fast=fast
    def image(self,name):
        if name not in self.source:
            if name.startswith('!'):
                size,n,data=floattex(name[1:])
                tex=self.ctx.texture(size,n,data,alignment=1,dtype='f4')
                tex.filter=gl.NEAREST,gl.NEAREST
            elif name.startswith('@'):
                pic=source(A/(name[1:]+'.png'))
                size=(pic.width(),pic.height())
                tex=self.ctx.texture(size,4,pix(pic).tobytes(),alignment=1,dtype='f1')
                tex.build_mipmaps(0,6);tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            else:
                size,n,data=loadtex(name)
                tex=self.ctx.texture(size,n,data,alignment=1,dtype='f1')
                tex.filter=gl.LINEAR,gl.LINEAR
            if name in ('desktop','icons','jobs','initials','docket','realicons','after','lateicons','stamp','editions','courtesy','finder'):
                tex.build_mipmaps(0,6);tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            tex.repeat_x=tex.repeat_y=name in ('salt','grain','dust')
            self.source[name]=tex
        return self.source[name]
    def target(self,name,div=1,byte=False):
        if name not in self.targets:
            size=(max(self.w//div,1),max(self.h//div,1))
            tex=self.ctx.texture(size,4,dtype='f1' if byte else self.format)
            tex.repeat_x=tex.repeat_y=False
            tex.filter=gl.LINEAR,gl.LINEAR
            if name in ('bulk','postmark'):
                depth=self.ctx.depth_renderbuffer(size)
                self.depth[name]=depth
                self.targets[name]=(tex,self.ctx.framebuffer([tex],depth_attachment=depth))
            else:self.targets[name]=(tex,self.ctx.framebuffer([tex]))
        return self.targets[name]
    def run(self,stage,name,f,sources=None,div=1,byte=False,**kw):
        if stage not in self.passes:self.passes[stage]=Pass(self.ctx,stage)
        if sources is None:sources={i:self.image(i) for i in attributes.get(stage,())}
        dst=self.target(name,div,byte)
        p=self.passes[stage]
        p.execute(dst,f,sources,{'quick':1. if self.fast else 0.,**kw})
        return dst[0]
    def develop(self,scene,f,**kw):
        inputs={'src':scene}
        t=scene
        for i in (2,4,8,16,32):
            t=self.run('soft','b'+str(i),f,{'src':t},i,spread=1. if i!=2 else .75)
            inputs['b'+str(i)]=t
        self.run('develop','done',f,inputs,1,True,**kw)
    def read(self,name='done'):
        return np.frombuffer(self.targets[name][1].read(components=4,alignment=1,dtype='f1'),dtype='uint8').reshape((self.h,self.w,4))
    def actors(self,stage,target,f,commands,count,start,images,**kw):
        sources={i:self.image(v) if isinstance(v,str) else v for i,v in images.items()}
        sources.update(directions=self.image('!'+commands))
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        try:self.run(stage,target,f,sources,count=count,first=float(start),lens=1595.,**kw)
        finally:self.ctx.disable(gl.BLEND)
    def first(self,f):
        if f<109.:
            im=self.run('iris','base',f)
            self.develop(im,f)
            return 'done'
        a=self.run('aurore','cast',f,{'salt':self.image('salt'),'words':self.image('words')},1,True)
        self.actors('portraits','cast',f,'sweep',14,84,{'faces':'faces','palette':'palette'})
        return 'cast'
    def desk(self,f):
        if f<=209.:return self.first(f)
        prev=self.targets[self.first(f)][0] if f<225. else self.image('salt')
        self.run('docket','deskbase',f,{'prev':prev,'marks':self.image('faces'),'docket':self.image('docket'),
                  'appicons':self.image('realicons'),'enter':self.image('!enter'),'roles':self.image('palette'),'salt':self.image('salt')},1,True)
        if 431.<f<450.:
            im=self.targets['deskbase'][0]
            soft=self.run('soft','focus4',f,{'src':im},4,spread=2.3)
            deep=self.run('soft','focus14',f,{'src':soft},14,spread=1.77)
            self.run('deskfocus','sharpdesk',f,{'close':im,'shoulder':soft,'distancePlate':deep},1,True)
            return 'sharpdesk'
        return 'deskbase'
    def fork(self,f):
        if f<=450.:return self.desk(f)
        art=self.target('works',byte=True)
        art[1].use();art[1].clear(.0,.0,.0,.0)
        if f>548.:self.actors('placement','works',f,'tasks',22,548,{'jobs':'jobs','salt':'salt'})
        shadow=self.image('salt')
        if f>548.:
            shadow=art[0]
            for i in (4,8,16,32):
                shadow=self.run('soft','sh'+str(i),f,{'src':shadow},i,spread=2.15 if i<32 else 1.48)
        back=self.run('fork','split',f,{'shadowMap':shadow,'work':art[0],'paths':self.image('!printgrid'),
                   **{t:self.image(t) for t in ('salt','parallel','faces','palette')}},1,True)
        if f>=508.:return 'split'
        message=self.targets[self.desk(min(f,452.))][0]
        self.run('relaybase','printing',f,{'message':message,'ground':back},1,True)
        field=self.image('!typeset')
        self.ctx.enable(gl.BLEND);self.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        try:
            self.run('relay','printing',f,{'message':message,'spacingMap':field,'paths':self.image('!printgrid'),
                 'palette':self.image('palette')},1,True,count=field.width*2)
        finally:self.ctx.disable(gl.BLEND)
        return 'printing'
    def count(self,f):
        if f<=695.:return self.fork(f)
        im=self.targets[self.fork(f)][0] if f<733. else self.image('salt')
        base=self.run('merge','terrain',f,{'previous':im,'registered':self.image('!registered')})
        if f>715.:
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            try:
                self.run('count','terrain',f,{'seats':self.image('!seats'),'registered':self.image('!registered'),
                         'initials':self.image('initials')},count=1247)
            finally:self.ctx.disable(gl.BLEND)
        inputs={'audience':base,'result':self.image('result')}
        t=base
        for i in (2,4,8,16,32):
            t=self.run('soft','b'+str(i),f,{'src':t},i,spread=1.04)
            inputs['b'+str(i)]=t
        self.run('tally','total',f,inputs,1,True)
        return 'total'
    def lineSet(self):
        return {'literary':self.image('editorial'),'specs':self.image('!types'),
                'icons':self.image('faces'),'pigment':self.image('palette'),'salt':self.image('salt')}
    def sun(self,f):
        if f<=866.:return self.count(f)
        im=self.targets[self.count(f)][0] if f<923. else self.image('salt')
        self.run('sun','day',f,{'skyPast':im,**self.lineSet()},1,True)
        return 'day'
    def printDay(self,f):
        if f<=1005.:return self.sun(f)
        im=self.targets[self.sun(f)][0] if f<1012. else self.image('salt')
        self.run('press','plate',f,{'sourceSky':im,'etched':self.image('press'),'bowl':self.image('bowl'),**self.lineSet()},1,True)
        return 'plate'
    def mailset(self):
        return {'banner':self.image('stamp'),'inkSheet':self.image('invite'),'nameRows':self.image('!greeting'),'salt':self.image('salt')}
    def post(self,f):
        if f<=1114.:return self.printDay(f)
        self.run('mergepost','newsletter',f,self.mailset(),1,True)
        return 'newsletter'
    def batch(self,f,interface=None):
        if f<=1340.:return self.post(f)
        im=self.target('bulk',byte=True)
        im[1].use();im[1].clear(.0,.0,.0,.0,depth=1.)
        self.run('bed','bulk',f,{'behind':interface or self.image('salt')},1,True,reveal=1. if interface else .0)
        self.ctx.enable(gl.BLEND|gl.DEPTH_TEST)
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.ctx.depth_func='<'
        try:
            self.run('copies','bulk',f,{**self.mailset(),'printed':self.image('editions')},1,True,count=1200)
        finally:self.ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        self.run('batch','published',f,{'printroom':im[0],**self.lineSet()},1,True)
        return 'published'
    def lateSet(self):
        return {'marks':self.image('faces'),'docket':self.image('after'),
                'roles':self.image('palette'),'appicons':self.image('lateicons'),
                'courtesy':self.image('courtesy'),'finder':self.image('finder'),
                'revision':self.image('!revision'),**self.mailset()}
    def approval(self,f):
        if f<=1481.:return self.batch(f)
        im=self.run('court','nativeB',f,self.lateSet(),1,True)
        if f<1522.:return self.batch(f,im)
        return 'nativeB'
    def coating(self,f):
        if f<1689.:return self.approval(f)
        original=self.targets[self.approval(f)][0] if f<1713. else self.image('salt')
        middle=self.run('soft','sh4',f,{'src':original},4,spread=2.1) if f<1713. else original
        deep=self.run('soft','sh16',f,{'src':middle},16,spread=1.1) if f<1713. else original
        im=self.run('coating','resin',f,{'nearPlate':original,'middle':middle,'deep':deep,
               'byhand':self.image('byhand'),'decision':self.image('decision'),**self.mailset()},1,True,stepWidth=61.)
        return 'resin'
    def rejoin(self,f):
        if f<=1856.:return self.coating(f)
        if f>=1928.:return self.approval(f)
        a=self.targets[self.coating(f)][0]
        b=self.targets[self.approval(f)][0]
        self.run('aperture','reveal',f,{'titleMatte':a,'dayAfter':b,'decision':self.image('decision'),**self.mailset()},1,True)
        return 'reveal'
    def alarm(self,f):
        if f<2091.:return self.rejoin(f)
        im=self.targets[self.approval(f)][0] if f<2118. else self.image('salt')
        soft=self.run('soft','sh4',f,{'src':im},4,spread=2.1) if f<2118. else im
        deep=self.run('soft','sh16',f,{'src':soft},16,spread=1.41) if f<2118. else soft
        self.run('alarm','wednesday',f,{'eastern':self.image('eastern'),'oldInk':im,'oldGrain':deep,'salt':self.image('salt')},1,True)
        return 'wednesday'
    def outbox(self,f):
        if f<=2247.:return self.alarm(f)
        im=self.targets[self.alarm(f)][0] if f<2262. else self.image('salt')
        field=narrow=broad=self.image('salt')
        if f<2338.:
            field,fb=self.target('postmark',byte=True)
            fb.use();fb.clear(.0,.0,.0,.0,depth=1.)
            self.ctx.enable(gl.BLEND|gl.DEPTH_TEST)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            self.ctx.depth_func='<'
            try:
                self.run('send','postmark',f,{'inkpost':self.image('!inkpost')},1,True,count=1200)
            finally:self.ctx.disable(gl.BLEND|gl.DEPTH_TEST)
            narrow=self.run('soft','sh4',f,{'src':field},4,spread=2.1)
            broad=self.run('soft','sh16',f,{'src':narrow},16,spread=1.41)
        self.run('outbox','sent',f,{'release':field,'single':im,'softNear':narrow,'softFar':broad,**self.lineSet()},1,True)
        return 'sent'
    def end(self,f):
        if f<2419.:return self.outbox(f)
        self.run('farewell','last',f,{'crest':self.image('crest'),'words':self.image('words'),**self.lineSet()},1,True)
        return 'last'
    def pose(self,stage,f,**kw):
        if stage=='end':return self.read(self.end(f))
        if stage=='outbox':return self.read(self.outbox(f))
        if stage=='alarm':return self.read(self.alarm(f))
        if stage=='rejoin':return self.read(self.rejoin(f))
        if stage=='coating':return self.read(self.coating(f))
        if stage=='approval':return self.read(self.approval(f))
        if stage=='batch':return self.read(self.batch(f))
        if stage=='post':return self.read(self.post(f))
        if stage=='plate':return self.read(self.printDay(f))
        if stage=='sun':return self.read(self.sun(f))
        if stage=='count':return self.read(self.count(f))
        if stage=='fork':return self.read(self.fork(f))
        if stage=='desk':return self.read(self.desk(f))
        if stage=='first':return self.read(self.first(f))
        t=self.run(stage,'base',f,**kw)
        self.develop(t,f)
        return self.read()
    def close(self):
        for tex,fb in self.targets.values():fb.release();tex.release()
        for depth in self.depth.values():depth.release()
        for tex in self.source.values():tex.release()
        for p in self.passes.values():p.destroy()
        if self.own:self.ctx.release()
        self.own=False;self.targets.clear();self.passes.clear();self.source.clear()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()

def frames(tokens):
    ar=[]
    for p in tokens.split(','):
        ar.extend(range(*map(int,p.split(':'))) if ':' in p else [int(p)])
    return ar
def proof(key,stage,indices,cols='4',px='362',size='944',fast='0',**kwargs):
    w=int(size);h=round(w*9/16)
    c=int(cols);d=int(px);e=round(d*9/16)
    if isinstance(indices,str):indices=frames(indices)
    t0=time.perf_counter()
    print(guard.report(P))
    with Engine(w,h,fast=int(fast)) as machine:
        def shot(f):
            t=time.perf_counter()
            img=machine.pose(stage,f,**kwargs)
            print(f,'%.1f ms'%((time.perf_counter()-t)*1e3))
            return img
        if len(indices)==1:
            img(shot(indices[0])).save(D/(key+'.png'))
        else:
            sheet([(functools.partial(shot,i),str(i)) for i in indices],D/(key+'.jpg'),c,d,e)
        print(guard.report(P),time.perf_counter()-t0)
if __name__=='__main__':proof(*sys.argv[1:])
