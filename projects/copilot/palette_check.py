"""Read the eight folded code lines at the exact times of their sound contacts.

A source-space inspection samples the decoded frame at the projected control
mesh. This never contributes to the picture and never changes the text.
"""
from fit import *

LINES=(10,11,12,13,17,18,19,20)
TIMES={line:min(range(1018,1319),key=lambda q:abs(traverse.focus_row(q)-line)) for line in LINES}
CORE={v:k for k,v in TIMES.items()}
FRAMES={k+d for k in CORE for d in (-8,0,8)}

def smooth(x):
    p=np.clip(x,0.,1.)
    return p*p*(3.-2.*p)

def grid(k,line):
    # The actual page mesh has 75 by 14 cells with the same diagonal.
    lens,body=traverse.camera(k)
    focal=traverse.focus_row(k)
    rank=LINES.index(line)%4
    side=-1. if line<14.5 else 1.
    x,v=np.meshgrid(np.linspace(464.,2654.,76),np.linspace(0.,1.,15))
    delta=line-focal
    lift=float(smooth((4.5-abs(delta))/3.2))*body
    y=(delta+v-.5)*152.
    normalized=y/1440.
    a=np.clip(normalized,-1.36,1.36)
    bow=(np.sin(a)+(normalized-a)*.11)*1440.
    z=((np.cos(a)-1.)-abs(normalized-a)*.92)*1440.*body
    yy=y+body*(bow-y)
    hinge=1248.+78.*rank
    beyond=np.maximum(0.,x-hinge)
    near=np.maximum(0.,x-464.)
    crown=np.clip(near/(hinge-464.),0.,1.)
    xx=x+smooth(near/380.)*(36.-rank*16.)*lift
    yy+=lift*(-34.*np.sin(np.pi*crown)*side+28.*(rank-1.5))
    z+=.95+lift*(122.+152.*crown+41.*np.sin(crown*np.pi))
    angle=lift*(.65+.21*rank)
    xx+=beyond*(cos(angle)-1.)
    yy+=beyond*(.49+.12*rank)*lift*side
    z-=beyond*sin(angle)
    yy-=lift*(v-.5)*7.
    z+=lift*14.*np.sin(np.pi*v)
    xx+=lift*(v-.5)*37.*side
    xx+=smooth((abs(delta)-2.4)/2.1)*130.*lift
    return np.dstack((xx,yy+540.,z)),lens

def sample(k,line,x,y):
    # x is the editor abscissa and y is local to the 152 unit line.
    vertices,lens=grid(k,line)
    u=(x-464.)/2190.*75.
    v=y/152.*14.
    ix,iy=np.minimum(74,u.astype(int)),np.minimum(13,v.astype(int))
    dx,dy=(u-ix)[...,None],(v-iy)[...,None]
    a=vertices[iy,ix]
    b=vertices[iy,ix+1]
    c=vertices[iy+1,ix+1]
    d=vertices[iy+1,ix]
    values=np.where(dx>=dy,a+(b-a)*dx+(c-b)*dy,a+(c-d)*dx+(d-a)*dy)
    return project(values.reshape(-1,3),lens).reshape(x.shape+(2,))

def bounds(k,line):
    words=DOC[line].strip()
    columns=[]
    x=PAD
    for token,_ in tokens(line):
        if token.strip():columns.append(word(token,x,ROW*.5,Z))
        x+=width(token,Z)
    left,top,right,bottom=box_of(np.vstack(columns))
    q=border(left,top,right,bottom,37)
    a=sample(k,line,*q.T)
    lower=a.min(axis=0);upper=a.max(axis=0)
    # Minimum projected height at a given character, irrespective of angle.
    xs=np.linspace(left,right,65)
    a=sample(k,line,xs,np.full_like(xs,top))
    b=sample(k,line,xs,np.full_like(xs,bottom))
    height=np.linalg.norm(a-b,axis=-1).min()
    return dict(frame=k,line=line,words=words,margin=round(float(min(lower[0],lower[1],1920.-upper[0],1080.-upper[1])),3),
              ink_at_390=round(float(height*390./1920.),3),
              hinge_gap=round(float((1248.+78.*(LINES.index(line)%4))-right),3),
              end_guard=round(float(1204.-right),3))

def measure():
    rows=[]
    for line,k in TIMES.items():
        budget(ROOT)
        values=[bounds(f,line) for f in range(k-26,k+27)]
        available=[v for v in values if v['margin']>=10.]
        slot=next(v for v in values if v['frame']==k)
        if slot['margin']<0. or slot['end_guard']<0.:raise ValueError(slot)
        record=dict(**slot,clear=min(v['frame'] for v in available),until=max(v['frame'] for v in available))
        print(record,flush=True)
        rows.append(record)
    return rows

@lru_cache(None)
def expected(line):
    surface=sk.Surface(672,152)
    c=surface.getCanvas()
    c.clear(0xff000000)
    x=PAD-493.
    for token,_ in tokens(line):
        x=text(c,token,x,ROW*.5,Z)
    mask=surface.makeImageSnapshot().toarray()[:,:,0]
    return mask

def read(pic,k,line):
    xs=np.arange(672,dtype='f4')+.5+493.
    ys=np.arange(152,dtype='f4')+.5
    x,y=np.meshgrid(xs,ys)
    xy=sample(k,line,x,y).astype('f4')*[pic.shape[1]/1920.,pic.shape[0]/1080.]
    remap=(xy-.5).astype('f4')
    flat=cv.remap(pic,remap,None,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
    ideal=expected(line)
    plate=flat.astype('f4')@np.array([.2126,.7152,.0722],'f4')
    inner=(y>=9.)&(y<143.)&(x>505.)&(x<1153.)
    mask=inner&(ideal>251)
    space=inner&(ideal<4)
    fg=np.median(plate[mask]);bg=np.median(plate[space])
    field=np.median(flat[space],axis=0)
    match=np.corrcoef(plate[inner].flatten(),ideal[inner].flatten())[1,0]
    return dict(frame=k,line=line,ink=round(float(fg),3),paper=round(float(bg),3),
                contrast=round(float(fg-bg),3),contour_r=round(float(match),4),
                median_field=field.round().astype(int).tolist()),flat

class Palette:
    def __init__(self):
        self.photos={}
        self.values=[]
    def feed(self,k,pic):
        if k not in FRAMES:return
        for line,center in TIMES.items():
            if abs(k-center) not in (0,8):continue
            v,flat=read(pic,k,line)
            self.values.append(v)
            if k==center:
                a=Image.fromarray(cv.resize(pic,(390,219),interpolation=cv.INTER_AREA))
                b=Image.fromarray(flat)
                self.photos[line]=a,b
    def save(self,folder):
        folder.mkdir(exist_ok=True,parents=True)
        trace=measure()
        assert len(self.values)==24 and set(self.photos)==set(LINES)
        for group,lines in enumerate((LINES[:4],LINES[4:])):
            sheet=Image.new('RGB',(1080,4*228),(12,17,25))
            pen=ImageDraw.Draw(sheet)
            for i,line in enumerate(lines):
                a,b=self.photos[line]
                y=i*228
                sheet.paste(a,(0,y))
                sheet.paste(b,(398,y+21))
                v=next(x for x in self.values if x['line']==line and x['frame']==TIMES[line])
                caption=f'Frame {TIMES[line]}    Line {line}    {DOC[line].strip()}     Projected paper sample, native    Fit {v["contour_r"]}'
                pen.text((404,y+181),caption,(168,190,224))
            sheet.save(folder/f'code-{group}.png',compress_level=2)
        report=dict(description='Independent geometric projection of editor coordinates through the 75 by 14 strip mesh, then direct samples of the decoded pixel values.',
              sign='A negative correlation means the code is darker than its background.',camera=trace,decoded=self.values)
        (folder/'palette.json').write_text(json.dumps(report,indent=2),'utf8')
        return report

if __name__=='__main__':measure()
