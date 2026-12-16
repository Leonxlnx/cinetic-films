"""Verify the offline control formulas and compare one authored vector."""
from workshop import *

def inspect_specimen(size=840,spacing=48,color=0,refresh=True):
    if refresh:publish_local()
    test=['node','--v8-pool-size=1']
    qrun(test+[HERE/'interaction.cjs',OUT])
    output=qrun(test+[HERE/'inspect.cjs',OUT,size,spacing,color],stdout=sp.PIPE).stdout
    svg=ET.fromstring(output)
    assert svg.attrib['width']==str(size)
    read=sk.SVGDOM.MakeFromStream(sk.MemoryStream.MakeCopy(output))
    assert read is not None
    h=462
    left,c=dest(size,h,STYLE)
    read.render(c)
    right,c=dest(size,h,STYLE)
    ink=FAN[color]
    back=369+(size-840)/.986
    expected=puppetry.rest(back,tip=2,lift=18)
    from dataclasses import replace
    dog.actor(c, size*.5-.986*(.5*back+14),404,.986,expected,
           replace(ACT,scarf_color=ink.collar),sweater.Knit(ink.cloth,gap=spacing))
    a=left.makeImageSnapshot().toarray()
    b=right.makeImageSnapshot().toarray()
    diff=cv2.absdiff(a,b)[:,:,:3]
    xx=diff.max(axis=2)
    where=np.argwhere(xx>55)
    print('Node SVG vs native rig',size,spacing,ink.name,len(output),
          'MAE',round(float(np.mean(diff)),4),'pixels > 55',len(where),
          'peak',int(xx.max()))
    if len(where):
        print('box',where.min(axis=0),where.max(axis=0))
    write_snapshot(left,D/'proof/atelier-sample.png')
    if float(np.mean(diff))>.12:
        cv2.imwrite(str(D/'proof/atelier-comparison.png'),np.vstack((a,b)))
    return round(float(np.mean(diff)),4)
if __name__=='__main__':inspect_specimen(*map(int,sys.argv[1:]))
