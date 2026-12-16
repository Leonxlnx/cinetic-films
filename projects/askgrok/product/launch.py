"""Independent fictional Launch Bot profile using the product's round choice and teal."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from page import *
FG=0x54B9A6
DARK=0x16161A
TILE=blend(DARK,FG,.22)
def make():
    original=(BASE/'profile-13.svg').read_text(encoding='utf-8')
    data=original.replace('#3C82F6','#54B9A6')
    (BASE/'profile-launch.svg').write_text(data,encoding='utf-8')
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(data.encode()))
    dom.setContainerSize(sk.Size.Make(259.,259.))
    for file,w,h,pad in [('profile-launch.png',518.,518.,0.),
                          ('profile-launch-tile.png',560.,400.,80.)]:
        page=Page(w,w)
        if pad:page.area(0.,0.,w,w,TILE,rad=w*.25)
        with page.group(pad,pad,h/259.):dom.render(page.canvas)
        img=page.surface.makeImageSnapshot()
        (BASE/file).write_bytes(bytes(img.encodeToData()))
    print('flat profile, 20/28 tile, dark tile',hex(TILE))
if __name__=='__main__':make()
