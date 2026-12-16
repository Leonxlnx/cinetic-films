"""Typeset the application name in open space on three candidate movie frames."""
from press import *
from fraction import text_on_gate
import argparse
CANDIDATES={
    'a':(1058,204.,934.,121.,0x051A32),
    'b':(1081,205.,935.,119.,0x051A32),
    'c':(1081,1164.,126.,103.,0xFFFFFF),
    'd':(1882,173.,806.,107.,0xFFFFFF),
    'e':(2242,151.,415.,112.,0xFFFFFF),
    'f':(1245,125.,934.,110.,0xFFFFFF),
}
def draw(dst,key):
    frame,x,y,k,i=CANDIDATES[key]
    base=Image.open(dst/'posters'/f'{frame}.jpg')
    assert base.size==(1920,1080)
    surf=sk.Surface(1920,1080)
    c=surf.getCanvas();c.clear(0)
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream((SRC/'brand.svg').read_bytes()))
    c.save();c.translate(x,y-k*.5);c.scale(k/240,k/240)
    svg.render(c);c.restore()
    path,_,_=shape('Adobe Lightroom','semi',-.021)
    b=path.computeTightBounds()
    scale=k*.571/b.height()
    c.save();c.translate(x+k*1.234,y-k*.03);c.scale(scale,scale)
    c.translate(-b.left(),-b.centerY())
    c.drawPath(path,sk.Paint(Color=0xff000000|i,AntiAlias=True));c.restore()
    rgba=surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType)
    overlay=Image.fromarray(rgba)
    base.paste(overlay,(0,0),overlay)
    return base
def build(folder,select):
    if select:
        budget(ROOT)
        draw(folder,select).save(ROOT/'poster.jpg',quality=97,subsampling=0)
        print(select,CANDIDATES[select])
        return
    sheet=Image.new('RGB',(2*488,3*298),(13,19,27));pen=ImageDraw.Draw(sheet)
    for j,key in enumerate(CANDIDATES):
        budget(ROOT)
        x,y=j%2*488,j//2*298
        base=draw(folder,key)
        sheet.paste(base.resize((480,270),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+3,y+272),key+'   '+str(CANDIDATES[key][0]),(228,230,252))
    sheet.save(folder/'index-covers.jpg',quality=97,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',default='audit-a')
    p.add_argument('--select',choices=list(CANDIDATES))
    a=p.parse_args()
    build(ROOT/a.folder,a.select)
