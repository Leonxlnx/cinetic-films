"""The hero origins are keyed to the type, never to a cursor sample."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import notebook as ui
from glyph import *
def detail(txt,z,weight=410,tracking=-.003):
    h,f,m=face(weight)
    b=hb.Buffer();b.add_str(txt);b.guess_segment_properties()
    hb.shape(h,b,{'kern':True,'liga':True})
    start=-wide(txt,z,weight,tracking)/2.
    x=start
    glyphs=[]
    for info,pos in zip(b.glyph_infos,b.glyph_positions):
        assert info.codepoint!=0,txt
        path=f.getPath(info.codepoint)
        if path is not None:
            rect=path.computeTightBounds()
            lo=x+(pos.x_offset+rect.left())*z/m
            hi=x+(pos.x_offset+rect.right())*z/m
            if hi>lo:glyphs.append((txt[info.cluster],x,lo,hi))
        x+=z*(pos.x_advance/m+tracking)
    return glyphs
def examine():
    points=detail(ui.TITLE,32)
    a=points[:4]
    print('RGB title',[(r[0],round(r[2],4),round(r[3],4)) for r in a])
    gaps=[]
    import re
    bounds=tuple(float(x) for x in re.findall(r'p\.x<(-[0-9.]+)',source('title.glsl')))
    assert len(bounds)==3
    for l,r,x in zip(a,a[1:],bounds):
        gap=(l[3],r[2],x)
        gaps.append(min(x-l[3],r[2]-x))
        print(l[0],r[0],gap,'center',round((l[3]+r[2])*.5,4))
    title=detail(ui.MAPNAME,17)
    offset=next(g[1] for g in title if g[0]=='R')-title[0][1]
    center=1246.+62.+offset+wide(ui.TITLE,17.,410,-.003)*.5
    cursor=415.+532.+116.5-wide('Mind Map',15.3,531,-.003)*.5-3.
    print('saved map RGB screens origin',center,'icon',cursor)
    nodes=[ui.TITLE,*ui.TOPICS,*ui.DETAIL]
    widths=(223.328,119.776,201.696,224.48,130.848,113.472,167.456)
    for label,w in zip(nodes,widths):
        v=wide(label,32.,410,-.003)+40.
        print(label,w,round(v,5),round(v-w,6))
    assert min(gaps)>0,('RGB boundaries cross a glyph',gaps)
    saved=tuple(float(x) for x in re.findall(r'1426\.\d+',source('transition.frag')))
    assert len(saved)==2
    assert max(abs(center-v)*13.12 for v in saved)<.001 and abs(cursor-1025.486)<.003
    assert max(abs(wide(txt,32,410,-.003)+40.-w) for txt,w in zip(nodes,widths))<.035
if __name__=='__main__':examine()
