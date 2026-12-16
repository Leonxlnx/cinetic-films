"""Compare a single activation to a picked-upbeat articulation of the three contacts."""
from movie import *
from PIL import Image,ImageDraw
import studio

ORIGINAL='''        float dot=disk(local+vec2(3.47,0.),.55);
        vec3 mark=mix(symbol,pow(spectrum(.5+.39*float(k)),vec3(1./2.2)),activate*.77);'''
CONTACT='''        // The three pressure changes coincide with the pitched triplet.
        float dt=at-(15.283333+.09375*float(k));
        float press=bell(dt/.045);
        float dot=disk(local+vec2(3.47,0.),.55+breath*press);
        float hand=ease(-.053,.009,dt);
        vec3 mark=mix(symbol,pow(spectrum(.5+.39*float(k)),vec3(1./2.2)),hand*.77);'''

class Compare(Film):
    def __init__(self,width):
        super().__init__(width,2)
        read=studio.source
        def rewrap(file):
            s=read(file)
            if file!='notes.glsl':return s
            if '.55+.152*press' in s:return 'uniform float breath;\n'+s.replace('.55+.152*press','.55+breath*press')
            assert ORIGINAL in s
            return 'uniform float breath;\n'+s.replace(ORIGINAL,CONTACT)
        studio.source=rewrap
        self.note_load()
        studio.source=read
    def draw(self,k,dst,textures=(),n=3,**fields):
        if k=='notes':fields['breath']=self.press
        return super().draw(k,dst,textures,n,**fields)
def compare(o):
    scene=Compare(o.width)
    h=o.width*9//16
    grid=Image.new('RGB',(o.width*o.cols,(h+20)*ceil(len(o.frames)/o.cols)),(36,38,47))
    pen=ImageDraw.Draw(grid)
    for r,f in enumerate(o.frames):
        budget(ROOT)
        scene.press=o.mass
        data=scene.expose(shutter(f,.495))
        xy=(r%o.cols*o.width,r//o.cols*(h+20))
        grid.paste(Image.frombytes('RGB',scene.sz,data),xy)
        pen.text((xy[0]+5,xy[1]+h+1),f'{f}   {f/60.:.3f}s',fill=(245,245,245))
    grid.save(V/(o.key+'.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=368)
    p.add_argument('--cols',type=int,default=3)
    p.add_argument('--key',default='notes3')
    p.add_argument('--mass',type=float,default=.152)
    p.add_argument('--frames',type=int,nargs='+',default=[906,910,912,915,917,920,923,927,932])
    compare(p.parse_args())

