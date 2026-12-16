"""Close reading at compact playback widths from actual decoded samples.

Independently project the glyph contours onto each player's sampling grid.
A fitted luma difference and contour correlation describe this one movie.
Neither number is an accessibility rating or a model of human recognition.
"""
from fit import *
from dataclasses import dataclass

VALUES=(320,360,390)
TOPS=(286,351,375,391,401,426)
MENU_KEYS=(859,893,900,908,918,923,924,925,926,931,983,1006)
BOTTOMS=(1318,1325,1351,1368,1398,1440,1450,1517,1548,1549,1562,1571)
CLOSE=(2477,2607,2615)
CHOSEN=set(TOPS+MENU_KEYS+BOTTOMS+CLOSE)
PRIMARY=(375,401,426,900,918,924,925,926,983,1006,1325,1351,1398,1450,1517,1548,1549,1562,2477)

@dataclass
class Study:
    frame:int
    label:str
    words:str
    outline:object
    coordinates:np.ndarray
    tone:int=1

def glyph(frame,label,words,setting,spacing,x,y,z,align,projector,tone=1):
    """Compute the 2-D transform at the real optical size, including perspective."""
    outline,width_,em=shape(words,setting,spacing)
    b=outline.computeTightBounds()
    pts=np.asarray([[a,b_] for a,b_ in ((b.left(),b.top()),(b.right(),b.top()),(b.right(),b.bottom()),(b.left(),b.bottom()))])
    ink=pts*z/em+[x-width_*z*align,y+z*.35]
    corners=projector(ink)
    return Study(frame,label,words,outline,np.stack([pts,corners]),tone)

def examples(k):
    if k in TOPS:
        lens=entry.page_lens(k)
        project_=lambda p:project(p,lens)
        num='6' if k<entry.DIGIT1 else '1' if k<entry.DIGIT2 else '12'
        yield glyph(k,'row 7','7',EDITOR,0.,222.,540.,97.,1.,project_)
        x=caret(TOP,num)[0]
        yield glyph(k,'typed '+num,num,EDITOR,0.,x,540.,Z,0.,project_)
    if k in BOTTOMS:
        lens=register.proof_camera(k-register.PRESS)
        project_=lambda p:project(p,lens)
        num='6' if k<=register.PRESS else '12'
        y=540.-.24*ROW
        yield glyph(k,'row 23','23',EDITOR,0.,222.,y,97.,1.,project_)
        x=caret(BOTTOM,num)[0]
        yield glyph(k,'bottom '+num,num,EDITOR,0.,x,y,Z,0.,project_)
        if num=='6':yield glyph(k,'proposal','12',EDITOR,0.,x+116.,y+ROW,Z,0.,project_)
    if k in MENU_KEYS:
        lens=hint.hint_camera(k)
        project_=lambda p:project(p*hint.MENU_SCALE+np.array(hint.MENU_AT),lens)
        yield glyph(k,'menu','Copilot Next Edit Suggestion',HEADER,-.01,32.,35.,24.,0.,project_)
        yield glyph(k,'action','Go To / Accept',MENU,0.,83.,93.,26.,0.,project_)
        if k<=924 or k>=983:yield glyph(k,'shortcut','Tab',MENU,0.,337.,93.,22.,.5,project_)
    if k in (925,926,931,983,1006,1517,1548,1549):
        class Key:
            def key(self,x,y,z,angle,pressure,alpha,hue,cam):
                tilt=mat(-9.-5.*pressure,angle*.53,angle)
                offset=np.asarray([x,y,0.])
                def projection(p):
                    t=np.column_stack((p,np.zeros(len(p))))
                    return project((t*z)@tilt.T+offset,cam)
                low=37.-32.*pressure
                self.cap=glyph(k,'embossed','Tab',LABEL,TAB_SPACE,56.-208.,114.-112.-low,106.,0.,projection)
        key=Key()
        if k<=1006:hint.hint_key(key,k,hint.hint_camera(k))
        else:register.key_motion(key,k-register.PRESS,cam=register.proof_camera(k-register.PRESS))
        yield key.cap
    if k in CLOSE:
        st=Tape(Record())
        signet.signature(st,k,0)
        project_=lambda p:project((p-[960.,540.])*[1924./1920.,1082.25/1080.]+[960.,540.],st.back)
        yield glyph(k,'title','GitHub Copilot',signet.SIGN,-.008,960.,462.,188.,.5,project_,-1)
        yield glyph(k,'feature','Next edit suggestions',signet.SUB,-.007,960.,670.,89.,.5,project_,-1)

def stamp(instruction,width,height,oversample=5):
    src,dest=instruction.coordinates
    dest=dest*np.array([width/1920.,height/1080.])
    x,y=np.maximum(0,np.floor(dest.min(0))).astype(int)
    r,b=np.minimum([width,height],np.ceil(dest.max(0))).astype(int)
    w,h=r-x,b-y
    if min(w,h)<1:raise ValueError((instruction.label,instruction.frame,width))
    H=cv.getPerspectiveTransform(src.astype('f4'),((dest-[x,y])*oversample).astype('f4'))
    slab=sk.Surface(w*oversample,h*oversample)
    c=slab.getCanvas()
    c.clear(0xff000000)
    c.concat(sk.Matrix.MakeAll(*H.ravel().tolist()))
    c.drawPath(instruction.outline,paint(0xFFFFFF))
    a=slab.makeImageSnapshot().toarray()[:,:,0]
    mask=cv.resize(a,(w,h),interpolation=cv.INTER_AREA).astype('f4')/255.
    return mask,(x,y,r,b)

def estimate(plate,item):
    height,width=plate.shape[:2]
    w,(x,y,r,b)=stamp(item,width,height)
    tile=plate[y:b,x:r]
    actual=tile.astype('f4')@np.array([.2126,.7152,.0722],'f4')*item.tone
    # Fit the whole shape, including anti-aliased boundary samples. Ink
    # contrast is the regression coefficient in display code values.
    a=w-w.mean()
    d=actual-actual.mean()
    gain=float(np.sum(a*d)/max(1e-8,np.sum(a*a)))
    rho=float(np.sum(a*d)/max(1e-8,np.sqrt(np.sum(a*a)*np.sum(d*d))))
    record=dict(frame=item.frame,label=item.label,words=item.words,picture_width=width,
                region=list(map(int,(x,y,r,b))),width=int(r-x),height=int(b-y),
                contour_fit=round(rho,4),luma_slope=round(gain,3),area=float(np.round(w.sum(),2)))
    if item.label in ('typed 12','bottom 12','proposal'):
        # A regular editor caret sits directly after a typed number.
        # At some pixel phases it contributes to the final display
        # column. Preserve the full result and measure the rest too.
        record['without_last_column']=round(float(np.corrcoef(
            w[:,:-1].ravel(),actual[:,:-1].ravel())[0,1]),4)
    return record

class Reader:
    def __init__(self):
        self.rows=[]
        self.pairs={}
    def feed(self,k,picture):
        if k not in CHOSEN:return
        targets=list(examples(k))
        for width in VALUES:
            height=round(width*9/16)
            img=cv.resize(picture,(width,height),interpolation=cv.INTER_AREA)
            for item in targets:
                self.rows.append(estimate(img,item))
            if k in PRIMARY and width in (320,390):
                self.pairs[k,width]=Image.fromarray(img)
    def finish(self,folder):
        folder.mkdir(exist_ok=True,parents=True)
        keys=set(x['label'] for x in self.rows)
        summary=[]
        for key in sorted(keys):
            sub=[x for x in self.rows if x['label']==key]
            summary.append(dict(label=key,samples=len(sub),lowest_fit=min(sub,key=lambda x:x['contour_fit']),
                     lowest_contrast=min(sub,key=lambda x:x['luma_slope'])))
        result=dict(widths=VALUES,measure='Mona Sans outline correlation and fitted luma contrast in decoded RGB code values.',
                    notes='Includes motion blur at the frame centre. The legend is intentionally translucent during the lift.',
                    tested=sorted({x['frame'] for x in self.rows}),minimums=summary,details=self.rows)
        (folder/'reading.json').write_text(json.dumps(result,indent=2),'utf8')
        for label,frames in [('first',(375,401,426,900,918,924,925,926,983,1006)),
                             ('second',(1325,1351,1398,1450,1517,1548,1549,1562,2477))]:
            keys=[k for k in frames if (k,390) in self.pairs]
            if not keys:continue
            for part in range(0,len(keys),5):
                section=keys[part:part+5]
                sheet=Image.new('RGB',(746,232*len(section)),(13,17,25))
                pen=ImageDraw.Draw(sheet)
                for i,k in enumerate(section):
                    y=i*232
                    sheet.paste(self.pairs[k,320],(0,y+19))
                    sheet.paste(self.pairs[k,390],(356,y))
                    pen.text((2,y+202),f'{k}     320    /    390',(167,182,206))
                sheet.save(folder/f'{label}-{part//5}.png',compress_level=2)
        return result

if __name__=='__main__':
    folder=ROOT/'research'/'precision'
    reader=Reader()
    for path in (folder/'plates').glob('*.png'):
        budget(ROOT)
        k=int(path.stem)
        reader.feed(k,np.asarray(Image.open(path).convert('RGB')))
    record=reader.finish(folder/'readback')
    for row in record['minimums']:
        print(row['label'],row['lowest_fit']['contour_fit'],row['lowest_contrast']['luma_slope'])
