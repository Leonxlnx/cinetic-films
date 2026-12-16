"""Trace the actual sans families and measure clearance beside the two stems.

The launch logo is an image of the original lettering. Its texture is not
included in this list of text we shape from font files.
"""
from pathlib import Path
import inspect,json,hashlib,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import glyph,notebook,reply,director,film,intro,launch
from film import *

def tag(text,weight,width,rond,opt):
    hf,tf,m=face(weight,width,rond,opt)
    q,length,upem=shape(text,weight,0,width,rond,opt)
    family=tf.getTypeface().getFamilyName()
    if family not in ('Google Sans','Google Sans Flex'):raise ValueError(family)
    return dict(text=text,family=family,weight=weight,width=width,rond=rond,opt=opt,
                design_units=upem)
def trace():
    names=[]
    modules=[glyph,notebook,reply,director,film,intro,launch]
    call=inspect.signature(label)
    def capture(*args,**kwargs):
        a=call.bind(*args,**kwargs);a.apply_defaults()
        kw=a.arguments
        if not kw['t']:return
        options=kw['options']
        item=tag(kw['t'],kw['weight'],options.get('width',100),options.get('rond',0),options.get('opt',None))
        item['tracking']=kw['ls']
        if item not in names:names.append(item)
    original={m:m.label for m in modules}
    try:
        for m in modules:m.label=capture
        scratch=sk.Surface(1,1)
        c=scratch.getCanvas()
        for draw in [ui.sources,launch.with_ideas,ui.studio,ui.saved]:draw(c)
        launch.quick_tools(c)
        # Relative scales below only test shaping. Drawing uses the original
        # film callbacks, with no operating-system font fallback available.
        draft(c,False);answer(c,True)
        header();labels();question();chatcap()
        old=reply.distance
        try:
            reply.distance=lambda data:None
            wordmask()
        finally:reply.distance=old
        feature()
    finally:
        for m,fn in original.items():m.label=fn
    title=tag('yellow',885,92,8,144)
    title['tracking']=.009
    names.append(title)
    return names
def letter_gaps():
    from scipy.spatial import cKDTree
    mask=plate('yellow',885,.009,92,8)
    n,marks,stats,_=cv.connectedComponentsWithStats(np.uint8(mask>127),8)
    glyphs=sorted([i for i in range(1,n) if stats[i][4]>85],key=lambda i:stats[i][0])
    assert len(glyphs)==6
    edges=[];boxes=[]
    for i in glyphs:
        contours,_=cv.findContours(np.uint8(marks==i),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
        points=max(contours,key=cv.contourArea).reshape(-1,2)
        edges.append((points+.5-[mask.shape[1]/2,mask.shape[0]/2])/1.615)
        box=stats[i]
        boxes.append([round(float(v),3) for v in ((box[:2]-[mask.shape[1]/2,mask.shape[0]/2]).tolist()+box[2:4].tolist())])
    data=[]
    for i in range(5):
        d,j=cKDTree(edges[i+1]).query(edges[i],workers=1)
        p=int(d.argmin())
        data.append(dict(pair='yellow'[i:i+2],closest=round(float(d[p]-1./1.615),3),
                         points=[np.round(edges[i][p],2).tolist(),np.round(edges[i+1][j[p]],2).tolist()]))
    margins=[]
    for i,x in [(2,-143.96),(3,-4.96)]:
        dx=np.max(abs(edges[i][:,0]-x))
        outer=min(np.min(abs(edges[k][:,0]-x)) for k in (i-1,i+1))
        margins.append(dict(index=i,inner=round(float(61.-dx-.5/1.615),3),
                            outer=round(float(outer-69.-.5/1.615),3)))
    return dict(gaps=data,stroke_masks=margins,boxes=boxes)
def show(names):
    samples=[('yellow',885),('Where’s',659),('Mind Maps',565),('green',643),('Select all sources',410),('3 sources • Just now',410),('Click to open the Mind Map',410)]
    p,c=ui.page(1196,110+len(samples)*100,1.,0xFFFFFF)
    for k,(t,w) in enumerate(samples):
        row=next(x for x in names if x['text']==t and x['weight']==w)
        label(c,t,53.,91.+k*100,68.,0x202124,w,row['tracking'],0,
              width=row['width'],rond=row['rond'],opt=row['opt'])
    cv.imwrite(str(F/'sans.png'),ui.result(p)[:,:,:3][:,:,::-1])
if __name__=='__main__':
    guard.budget(C,10)
    fonts={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (A/'googlesans.ttf',A/'googlesansflex.ttf')}
    names=trace()
    data=letter_gaps()
    report=dict(labels=names,fonts=fonts,**data)
    (C/'type.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(len(names),'styles across families',sorted(set(x['family'] for x in names)),flush=True)
    print('Nearest contours',[(i['pair'],i['closest']) for i in data['gaps']],flush=True)
    print('Margins',data['stroke_masks'],flush=True)
    show(names)
