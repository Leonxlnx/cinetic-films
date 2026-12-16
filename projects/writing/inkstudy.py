"""Print response for the warm half of a small colored line, against clean white."""
from movie import *
from PIL import Image,ImageDraw
import studio

ORIGINAL='base=mix(base,spectrum(tone),sat(glow+.73*pulse));'
PRINT="""vec3 spectralInk=spectrum(tone);
       // Slightly deeper orange in settled type keeps the last strokes
       // as legible as the first blue ones when reduced to phone size.
       vec3 earth=power(vec3(.896,.369,.086));
       float warm=smoothstep(.745,1.,tone)*printContrast;
       spectralInk=mix(spectralInk,earth,warm);
       base=mix(base,spectralInk,sat(glow+.73*pulse));"""
class Proof(Film):
    def __init__(self,width):
        read=studio.source
        def corrected(file):
            s=read(file)
            if file!='graph.glsl':return s
            if 'uniform float inkLimit;'in s:return s
            assert ORIGINAL in s
            return 'uniform float printContrast;\n'+s.replace(ORIGINAL,PRINT)
        studio.source=corrected
        super().__init__(width,2)
        studio.source=read
    def draw(self,key,dst,textures=(),n=3,**fields):
        if key=='graph':
            fields['inkLimit' if 'inkLimit' in fields else 'printContrast']=self.mass if fields['glow']>.78 else 0.
        return super().draw(key,dst,textures,n,**fields)
def compare(o):
    scene=Proof(o.width)
    grid=Image.new('RGB',(o.width*2,3*round(.251*o.width)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    for row,k in enumerate([0.,.634,1.]):
        scene.mass=k
        for j,t in enumerate((37.08,42.66)):
            frame=scene.still(t)
            q=int(.328*o.width)
            r=int(.562*o.width)
            crop=Image.fromarray(frame[q:r])
            xy=(o.width*j,row*round(.251*o.width))
            grid.paste(crop,xy)
            pen.text((xy[0]+5,xy[1]+r-q-14),f'{k}',fill=(45,45,46))
    grid.save(V/(o.key+'.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=656)
    p.add_argument('--key',default='ink1')
    compare(p.parse_args())

