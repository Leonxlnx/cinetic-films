"""Editable vector artwork from the very paths used by the film.

The lockup has no invisible framing shape. A composition placed at its
viewBox center has the same registration as the last frame.
"""
from signature import *
from pathlib import Path
from math import hypot
import json

ART=P/'art'

def n(v):
    x=round(float(v),5)
    return '0' if not x else f'{x:.5f}'.rstrip('0').rstrip('.')

def svg_path(path):
    out=[]
    for verb,z in path:
        pts=[(p.x(),p.y())for p in z]
        end=lambda pt:n(pt[0])+' '+n(pt[1])
        if verb==sk.Path.kMove_Verb:out.append('M'+end(pts[0]))
        if verb==sk.Path.kLine_Verb:out.append('L'+end(pts[-1]))
        if verb==sk.Path.kQuad_Verb:out.append('Q'+end(pts[1])+' '+end(pts[2]))
        if verb==sk.Path.kCubic_Verb:out.append('C'+' '.join(map(end,pts[1:])))
        if verb==sk.Path.kClose_Verb:out.append('Z')
        if verb==sk.Path.kConic_Verb:
            # The only conics in this artwork are the four 90-degree
            # corners of the outward-facing terminals. Preserve real
            # arcs here instead of turning them into a string of lines.
            a,b,c=pts
            x0,y0=b[0]-a[0],b[1]-a[1]
            x1,y1=c[0]-b[0],c[1]-b[1]
            r0=hypot(x0,y0);r1=hypot(x1,y1)
            assert abs(r0-r1)<.001 and abs(x0*x1+y0*y1)<.001
            radius=n(.5*(r0+r1))
            sweep=1 if (x0*y1-y0*x1)>0 else 0
            out.append(f'A{radius} {radius} 0 0 {sweep} '+end(c))
    return ' '.join(out)

def export(name,paths,colors,bg,scale):
    full=sk.Path()
    for path in paths:full.addPath(path)
    l,t,r,b=box(full)
    w=r-l;h=b-t
    ids=['upper','lower','wordmark']
    data=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" viewBox="0 0 {n(w)} {n(h)}" role="img" aria-labelledby="name">',
          '  <title id="name">Sylloom</title>']
    parts=[]
    for p,label,col in zip(paths,ids,colors):
        a=tx(p,-l,-t)
        parts.append(a)
        data.append(f'  <path id="{label}" fill="#{col}" d="{svg_path(a)}"/>')
    data.append('</svg>')
    target=ART/f'{name}.svg'
    target.write_text('\n'.join(data)+'\n','utf-8')
    # Independent parse on a contrasting substrate. Compare full coverage
    # rather than comparing just the corners of the two rectangles.
    dims=(ceil(w*scale)+4,ceil(h*scale)+4)
    native=sk.Surface(*dims)
    svg=sk.Surface(*dims)
    for surface in (native,svg):
        c=surface.getCanvas()
        c.clear(color(bg))
        c.translate(2,2)
        c.scale(scale,scale)
    for p,col in zip(parts,colors):
        paint(native.getCanvas(),p,col)
    doc=sk.SVGDOM.MakeFromStream(sk.MemoryStream.MakeCopy(target.read_bytes()))
    assert doc is not None
    doc.render(svg.getCanvas())
    a=native.makeImageSnapshot().toarray().astype(np.int16)
    b=svg.makeImageSnapshot().toarray().astype(np.int16)
    delta=abs(a-b)
    result=dict(width=round(w,5),height=round(h,5),scale=scale,
        channels_over_8=int(np.count_nonzero(delta>8)),max_delta=int(np.max(delta)),
        mean_abs_delta=round(float(np.mean(delta)),6))
    print(name,result)
    assert np.mean(delta)<.035 and np.max(delta)<69
    return result

def kit():
    guard.budget(P,10)
    ART.mkdir(exist_ok=True)
    data={
        'icon':export('mark',emblem(8),(LILAC,YOLK),INK,6),
        'on_plum':export('lockup-on-plum',badge(),(LILAC,YOLK,SNOW),INK,2),
        'on_paper':export('lockup-on-paper',badge(),(PURPLE,INK,INK),LIGHT,2)}
    (P/'proof'/'vectors.json').write_text(json.dumps(data,indent=2)+'\n','utf-8')
LIGHT=PAPER
if __name__=='__main__':kit()
