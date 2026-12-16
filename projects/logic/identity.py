"""Transparent production lettering exported from the film's fitted paths."""
from brand import *
def vector_mark(c,x,y,z=1.):
    loc(c,x,y,z)
    crown=sk.Path(dome_path(92.,49.,3.3))
    crown.offset(0.,9.)
    strike=sk.Path(dome_path(34.,21.,0.))
    strike.offset(0.,11.)
    crown=sk.Op(crown,strike,sk.PathOp.kDifference_PathOp)
    c.drawPath(crown,pen(RED))
    disc(c,0.,26.,12.5,RED)
    c.restore()
def mark(c):vector_mark(c,48,48.75)
def horizontal(c,reverse=False):
    loc(c,193.32,50.025)
    vector_mark(c,-137.,0.,1.04)
    word(c,-65.,-29.3,1.,IVORY if reverse else INK)
    c.restore()
def export(path,w,h,draw):
    out=sk.DynamicMemoryWStream()
    c=sk.SVGCanvas.Make(rect(0,0,w,h),out)
    draw(c)
    del c
    source=bytes(out.detachAsData()).decode('utf-8')
    source=source.replace(f'width="{w}" height="{h}"',f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"',1)
    if 'viewBox='not in source:source=source.replace('<svg ',f'<svg viewBox="0 0 {w} {h}" ',1)
    assert 'image/'not in source and '<text'not in source
    path.write_text(source,'utf-8')
def inspect(path,w,h):
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(path.read_bytes()))
    if dom is None:raise ValueError(path)
    test=sk.Surface(w*4,h*4)
    c=test.getCanvas()
    c.clear(0);c.scale(4.,4.)
    dom.render(c)
    im=test.makeImageSnapshot()
    pix=im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    y,x=np.where(pix[:,:,3]>127)
    bounds=np.array([x.min(),y.min(),x.max()+1,y.max()+1])*.25
    center=.5*(bounds[:2]+bounds[2:])
    print(path.name,bounds,center)
    assert abs(center[0]-w/2)<.5 and abs(center[1]-h/2)<.5
    return im
def main():
    directory=D/'identity'
    directory.mkdir(exist_ok=True)
    study=sk.Surface(1480,486)
    c=study.getCanvas()
    c.clear(ink(PAPER))
    rr(c,0,243,1480,244,0,INK)
    rows=[('piplet',384,horizontal,296,22),('piplet-reverse',384,lambda c:horizontal(c,True),296,265),('mark',96,mark,49,22)]
    for name,w,func,x,y in rows:
        path=directory/(name+'.svg')
        export(path,w,96,func)
        image=inspect(path,w,96)
        c.drawImageRect(image,rect(x,y,w*2,192),sk.SamplingOptions(sk.FilterMode.kLinear))
        if name=='mark':
            c.drawImageRect(image,rect(x,y+243,w*2,192),sk.SamplingOptions(sk.FilterMode.kLinear))
    for j in (0,1):
        for i,col in enumerate((RED,BLUSH,BLUE)):
            dome(c,1150+i*105,132+243*j,87,56,col)
            disc(c,1150+i*105,149+243*j,7.3,col)
    study.makeImageSnapshot().save(str(OUT/'identity.png'),sk.kPNG,99)
if __name__=='__main__':main()
