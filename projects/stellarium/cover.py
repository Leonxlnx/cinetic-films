"""Photograph the optical bench with the wordmark from the end of the film."""
from core import *
from signature import wordmark
from receipt import receipts,save as put_receipt
from types import SimpleNamespace
# Eclipse center, apparent radius, rotation, light, source time, word center and width.
TAKES=[
(879.,545.,693.,-.204,.067,4.823,864.,540.,930.),
(983.,549.,483.,-.427,.018,5.064,960.,540.,732.),
(861.,1053.,897.,-1.118,.039,4.93,921.,694.,985.),
(632.,538.,592.,-.911,.025,5.01,656.,572.,831.),
(959.,541.,634.,-.447,.044,4.951,959.,552.,963.),
(953.,636.,722.,-.372,.010,5.134,964.,551.,953.),
(434.,504.,349.,.193,.0,5.426,1324.,545.,799.),
(795.,527.,778.,-.26,.034,5.048,789.,539.,1107.)]
DISPLAY="""
    vec2 p=turn(uv*gate-disc.xy,disc.w)*letterO.z/disc.z+letterO.xy;
"""
TRACE="""
    vec2 xy=uv*gate-origin.xy;
    vec2 pos=.5+xy/vec2(origin.z,origin.z*48./236.);
    vec2 delta=uv*gate-(disc.xy+disc.z*turn(vec2(.978,.15),-disc.w));
    float warm=exp(-length(delta)/377.);
    float ink=textureLod(mark,pos,max(.0,log2(236.*9./origin.z*1920./size.x)-.27)).r;
    ink*=step(.0,min(pos.x,pos.y))*step(max(pos.x,pos.y),1.);
    vec3 fill=vec3(1.46,1.56,1.73)-.00317*xy.y;
    fill+=vec3(.41,.211,.085)*warm;
    rgb=mix(rgb,fill,ink);
"""
class Poster(Stage):
    def __init__(self,width):
        super().__init__(width,4)
        self.clips()
        self.texture('identity',wordmark(9))
        # Substitute only the camera and illuminated lettering. The tracked
        # NASA photography, flare and coronal field keep their film values.
        raw=(ROOT/'totality.glsl').read_text('utf8')
        start=raw.index('    vec2 p=turn((uv-.5)*gate,')
        stop=raw.index('    vec2 q=(p-letterO.xy)',start)
        raw=raw[:start]+DISPLAY+raw[stop:]
        body=raw.replace('    rgb=chrome(p,rgb,q,r,t,zoom);',TRACE)
        source='#version 430\nuniform vec4 disc;uniform vec3 origin;uniform sampler2D mark;\n'+(ROOT/'lens.glsl').read_text('utf8')+'\n'+body
        prog=self.gl.program(vertex_shader=VERT,fragment_shader=source)
        vao=self.gl.vertex_array(prog,[])
        slots=['diskA','diskB','plume','mark']
        for k,slot in enumerate(slots):prog[slot].value=k
        self.programs['portrait']=prog,vao,slots
    def compose(self,j):
        x,y,z,d,bloom,t,tx,ty,w=TAKES[j]
        geo=self.load_letters('v4',438,False)
        source=g.mix(130.93,121.29,g.ramp(t,4.2,5.32))-.93*g.step(t,5.28,7.99)
        sample=np.clip(source*30000./1001.-self.f0,0.,len(self.track)-1.001)
        i=int(sample);f=float(sample-i)
        self.pass_('portrait',self.raw,t,[self.layer(i),self.layer(i+1),'field','identity'],
            fitA=self.track[i]['disc'],fitB=self.track[i+1]['disc'],fraction=f,letterO=geo['sun'],
            relief=1.,bloom=bloom,disc=(x,y,z,d),origin=(tx,ty,w))
        return self.read(self.darkroom(t,.421,1.065,1.176,.72))
def study(width,takes,key):
    scene=Poster(width)
    cols=2
    rows=(len(takes)+cols-1)//cols
    h=width*9//16
    grid=Image.new('RGB',(width*cols,(h+17)*rows),(26,26,30))
    pen=ImageDraw.Draw(grid)
    for n,j in enumerate(takes):
        budget(ROOT)
        pos=(n%cols*width,n//cols*(h+17))
        print('Take',j,flush=True)
        grid.paste(Image.fromarray(scene.compose(j)),pos)
        pen.text((pos[0]+4,pos[1]+h+2),str(j),fill=(234,235,239))
    grid.save(V/(key+'.png'))
def finish(take,key):
    scene=Poster(1920)
    array=scene.compose(take)
    path=V/(key+'.jpg')
    Image.fromarray(array).save(path,quality=95,subsampling=0,optimize=True)
    names=['cover.py','core.py','signature.py','lens.glsl','film.glsl','totality.glsl','design.py','../ink.py','cache/dallas.npy','cache/dallas.json','cache/streamers.npy','assets/brand.png','cache/letters-v4.npz']
    put_receipt(V/(key+'-receipt.json'),dict(art=receipts([ROOT/f for f in names]),take=take,sha256=digest(path)))
    print(path,digest(path))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='cover-a')
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--ids',type=int,nargs='+',default=list(range(len(TAKES))))
    p.add_argument('--final',type=int)
    o=p.parse_args()
    if o.final is None:study(o.width,o.ids,o.key)
    else:finish(o.final,o.key)

