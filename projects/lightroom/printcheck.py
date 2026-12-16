"""Read the actual print on a 360 px phone and against its clean plate."""
from longlight import *
from trails import imprint
import csv
WIDTH=360;HEIGHT=202
KEYS=list(range(365,536,5))
OPTIONS=[(0,0,'A'),(0,1,'B'),(0,2,'C'),(3,3,'D')]
PICKS=[375,395,410,440,485,500,515]
def phone(p):
    return cv.resize(p,(WIDTH,HEIGHT),interpolation=cv.INTER_AREA)
def luminance(p):
    sr=p.astype('f4')/255.
    x=np.where(sr<.04045,sr/12.92,((sr+.055)/1.055)**2.4)
    return x@np.array([.2126,.7152,.0722],'f4')
def summarize(base,comp,matte):
    orig=luminance(base);ink=luminance(comp)
    contrast=(np.maximum(orig,ink)+.05)/(np.minimum(orig,ink)+.05)
    values={}
    for name,m in [('top',np.s_[:HEIGHT//2]),('bottom',np.s_[HEIGHT//2:])]:
        visible=matte[m]>185
        r=contrast[m][visible]
        ratio=np.percentile(r,[10,20,50,80])
        known=(r>4.).sum()/len(r)
        values[name]=dict(low=round(float(ratio[0]),2),quintile=round(float(ratio[1]),2),med=round(float(ratio[2]),2),
              high=round(float(ratio[3]),2),stronger=round(float(known),3),core=int(visible.sum()))
    return values
def recap(rows):
    for plane in ['top','bottom']:
        valid=[x for x in rows if x[plane]['quintile']>=3.9 and x[plane]['med']>4.5]
        central=[x for x in rows if 410<=x['frame']<=476]
        floor=min(x[plane]['quintile'] for x in central)
        median=np.median([x[plane]['med'] for x in central])
        cover=round(float(np.median([x[plane]['stronger'] for x in central])),3)
        print(plane,'q20',floor,'median',median,'cover',cover,'range',None if not valid else (valid[0]['frame'],valid[-1]['frame']),'n',len(valid))
def compare(w=912,tag='print-grid',options=OPTIONS,keys=KEYS,picks=PICKS):
    imprint(3)
    lens=Device(w)
    lake=Lake(lens);after=After(lens,lake)
    report=ROOT/'research';allrows={}
    board=Image.new('RGB',(len(options)*(WIDTH+4)-4,len(picks)*(HEIGHT+20)),(11,14,18))
    pen=ImageDraw.Draw(board)
    for i,(style,key,s) in enumerate(options):
        after.load(style);lake.key=key
        rows=[]
        for k in keys:
            budget(ROOT)
            after.hide=False;after.proof=0
            x=phone(lens.output(lake.draw,k/60.))
            if k in picks:
                u=i*(WIDTH+4);v=picks.index(k)*(HEIGHT+20)
                board.paste(Image.fromarray(x),(u,v))
                pen.text((u+2,v+HEIGHT+2),f'{s}      {k+1800}       {k/60.+30.:.3f}s',(148,169,196))
            after.hide=True
            bg=phone(lens.output(lake.draw,k/60.))
            after.hide=False;after.proof=1
            plate=lens.output(lake.draw,k/60.)
            full=np.frombuffer(lens.plate.read(components=1),'u1').reshape(lens.height,lens.width)
            mask=phone(full)
            rows.append(dict(frame=k,**summarize(bg,x,mask)))
        print('Style',s,flush=True)
        allrows[s]=rows
        recap(rows)
    (report/(tag+'.json')).write_text(json.dumps(allrows,indent=2),'utf8')
    board.save(report/(tag+'.jpg'),quality=97,subsampling=0)
if __name__=='__main__':compare()
