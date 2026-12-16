"""Static surveillance of the signed print near a small screen's sampling pitch."""
from watchboard import *
def sheet(frame,cx,cy,tag):
    guard.budget(ROOT,10)
    c=Canvas(W)
    a=Spectrum(c,studies=True)
    rows=[]
    report=[]
    modes=map(int,sys.argv[5:]) if len(sys.argv)>5 else range(7)
    for mode in modes:
        a.finish=mode
        c.start(frame)
        show(c,a,frame)
        ref=c.image()
        pic=limited(ref)
        # Match the source row in native ink and at each delivery size.
        fields=[patch(ref,cx,cy,516,172)]
        for w,quality in ((390,True),(390,False),(360,False)):
            sm=mini(pic,w) if quality else texture(pic,w,round(w*9/16))
            fields.append(patch(sm,sm.width//2,round(cy*sm.width/W),w,172))
        row=Image.new('RGB',(sum(s.width for s in fields)+3*8,172),(122,120,115))
        x=0
        for crop in fields:row.paste(crop,(x,0));x+=crop.width+8
        data={w:interference(pic,w) for w in (360,380,390,412,428)}
        report.append(dict(mode=mode,score=data))
        rows.append(row)
        print(mode,data[390],flush=True)
        if mode%3==0:guard.budget(ROOT,10)
    make_grid(rows,1).save('proof/'+tag+'.png',compress_level=2)
    exportjson('test/'+tag+'.json',report)
    c.gpu();c.release();size()
if __name__=='__main__':sheet(*map(int,sys.argv[1:4]),sys.argv[4])
