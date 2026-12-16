"""Monitor the local transfer from letterpress ink to the Masking icon."""
from bench import *
def compare(w=768,tag='dot-grid'):
    lens=Device(w)
    b=Bench(lens)
    keys=list(range(344,373))
    chosen=list(range(351,365))
    ww,hh=318,179
    board=Image.new('RGB',(3*(ww+4)-4,len(chosen)*(hh+20)),(9,12,16));pen=ImageDraw.Draw(board)
    records={}
    for i,style in enumerate([0,1,3]):
        opts='ABCD'[style]
        b.transit=style
        past=None;row=[]
        for k in keys:
            budget(ROOT)
            pic=lens.output(b.expose,k/60.,4,.492)
            rgb=cv.resize(pic,(ww,hh),interpolation=cv.INTER_AREA)
            y=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
            d=0. if past is None else float(cv.absdiff(y,past).mean())
            past=y;v=float(y.mean())
            row.append(dict(frame=k,avg=round(d,2),lum=round(v,2)))
            if k in chosen:
                x=i*(ww+4);top=chosen.index(k)*(hh+20)
                board.paste(Image.fromarray(rgb),(x,top))
                pen.text((x+3,top+hh+2),f'{opts}   {k}    y {v:.1f}    d {d:.1f}',(173,201,222))
        records[opts]=row
        print(opts,'peak diff',max(row,key=lambda v:v['avg']),'max light',max(row,key=lambda v:v['lum']),flush=True)
    (ROOT/'research'/(tag+'.json')).write_text(json.dumps(records,indent=2),'utf8')
    board.save(ROOT/'research'/(tag+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':compare()
