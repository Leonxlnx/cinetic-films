"""Trace visible type inside the real camera, independently of raster resolution.

Every rectangle below starts on the actual glyph outlines. The two titles
use the same curved baseline equations as the renderer. The reverse print
is read from its reference plane once all twelve pairs have turned.
"""
from film import *
from rhetoric import Type
from collections import defaultdict
import argparse

@lru_cache(maxsize=256)
def bounds(words,settings,ls=0.):
    outline,w,em=shape(words,settings,ls)
    b=outline.computeTightBounds()
    return w,np.array([b.left(),b.top(),b.right(),b.bottom()])/em

def border(l,t,r,b,n=9):
    sides=np.array([[l,t],[r,t],[r,b],[l,b],[l,t]])
    return np.concatenate([np.linspace(a,z,n) for a,z in zip(sides,sides[1:])])

def word(words,x,y,z,settings=EDITOR,ls=0.,align=0.,samples=5):
    advance,b=bounds(words,settings,ls)
    return border(*b,samples)*z+[x-z*align*advance,y+z*.35]

def project(points,lens):
    if points.shape[1]==2:points=np.column_stack((points,np.zeros(len(points))))
    pos=(points-np.array(lens['aim']))@lens['turn'].T
    return pos[:,:2]*lens['extent'][1]/(1.-pos[:,2:]/lens['extent'][0])+np.array([960.,540.])

def box_of(points):
    return np.r_[points.min(axis=0),points.max(axis=0)]
def plain(a):
    if isinstance(a,np.ndarray):return a.round(3).tolist()
    if isinstance(a,(float,np.floating)):return round(float(a),4)
    if isinstance(a,dict):return {k:plain(v) for k,v in a.items()}
    if isinstance(a,list):return [plain(v) for v in a]
    return a

class Record:
    def __init__(self):
        self.by_name=defaultdict(list)
        self.by_time=defaultdict(dict)
    def mark(self,label,points,alpha=1.,open=1.):
        b=box_of(points)
        guard=min(b[0],b[1],1920.-b[2],1080.-b[3])
        row=dict(frame=self.frame,box=b,margin=guard,height=b[3]-b[1],alpha=alpha,aperture=open)
        self.by_time[self.frame][label]=row
        self.by_name[label].append(row)
    def minimum(self,label,frames,key,unit):
        rows=[s for s in self.by_name[label] if s['frame'] in frames]
        if not rows:return None
        record=min(rows,key=lambda s:s[key])
        return dict(low=record[key]*unit,frame=record['frame'])
    def passage(self,label,frames,width):
        scale=width/1920.
        allrows=[s for s in self.by_name[label] if s['frame'] in frames]
        if not allrows:raise ValueError((label,frames))
        good=[s['frame'] for s in allrows if s['margin']>=10. and s['aperture']>=.9 and s['alpha']>=.9]
        streaks=[]
        for k in good:
            if streaks and streaks[-1][1]+1==k:streaks[-1][1]=k
            else:streaks.append([k,k])
        if not streaks:return dict(run=None)
        a,b=max(streaks,key=lambda t:t[1]-t[0])
        return dict(run=[a,b],seconds=(b+1-a)/60.,margin=self.minimum(label,range(a,b+1),'margin',scale),
                    ink_height=self.minimum(label,range(a,b+1),'height',scale))
    def separate(self,left,right,frames,width):
        gate=width/1920.
        rows=[]
        for k in frames:
            table=self.by_time[k]
            if left not in table or right not in table:continue
            a,b=table[left],table[right]
            if min(a['alpha'],b['alpha'])<.88:continue
            gap=(b['box'][0]-a['box'][2])*gate
            rows.append((gap,k))
        if not rows:return None
        d,k=min(rows)
        return dict(pixels=d,frame=k,from_frame=rows[0][1],to_frame=rows[-1][1])

class Captions:
    line=Type.line
    def __init__(self,book):self.book=book
    def word(self,s,x,y,z,aperture,ink,weight=TITLE,space=-.038,delay=0.,roll=1.,
             camera=None,wave=.0,sweep=0.,out=.0,tilt=(0.,0.,0.),alpha=1.,depth=0.):
        w=width(s,z,weight,space)
        dim=np.array([ceil(w+.22*z),ceil(1.43*z)])
        pts=word(s,0.,0.,z,weight,space,.5,34)
        u,v=(pts/dim+.5).T
        p=np.clip(aperture-u*delay,0.,1.)
        p=p*p*(3.-2.*p)
        h=(v-.5)*dim[1]
        a=roll*((1.-p)*np.pi*.5+np.sin(np.pi*p)*.63*(.5-v))
        a+=.025*wave*np.sin(6.2831*u+sweep*1.7)
        w=(u-.5)*dim[0]
        speed=np.sin(p*np.pi)
        raw=np.column_stack((w+speed*h*.07,
            h*np.cos(a)+wave*4.*np.sin(4.4*u+sweep)+speed*32.*roll,
            h*np.sin(a)+wave*28.*np.cos(4.4*u+sweep)+speed*(99.-.162*abs(w))))
        out=raw@mat(*tilt).T+[x,y,depth]
        self.book.mark(s,project(out,camera or view()),alpha=alpha,open=float(p.min()))

class Tape:
    res=1.
    def __init__(self,book):
        self.record=book
        self.typecase=Captions(book)
        self.press=self
    def open(self,*args,**kwargs):pass
    def make(self,name,*args,**kwargs):return name
    def ui(self,name,*args,**kwargs):return name
    def glyph(self,name,*args,**kwargs):return name
    def full(self,*args,**kwargs):pass
    def draw(self,*args,**kwargs):
        first=args[0]
        if isinstance(first,float):
            self.back=args[1]
        if first=='cursor':
            # Control hull of the visible pointer and its outer white stroke.
            points=border(-5.,-6.,47.,68.)
            points=points@mat(0.,0.,-5.)[:2,:2].T
            points=points*kwargs['z']+np.array(args[2][:2])
            self.record.mark('Pointer',project(points,kwargs['camera']),kwargs['opacity'])
    def key(self,x,y,z,angle,pressure,a,hue,cam):
        lower=37.-32.*pressure
        shell=border(-224.,-112.-lower,224.,124.)
        text=word('Tab',56.-208.,114.-112.-lower,106.,LABEL,TAB_SPACE)
        def rotate(p):
            flat=np.column_stack((p,np.zeros(len(p))))
            return project((flat*z)@mat(-9.-5.*pressure,angle*.53,angle).T+[x,y,0.],cam)
        self.record.mark('Cap',rotate(shell),a)
        self.record.mark('Tab legend',rotate(text),a)

def row(book,n,num,lens,review=False):
    x=PAD
    y=540.-.24*ROW if n==BOTTOM else 540.
    parts=[]
    for i,(piece,col) in enumerate(tokens(n,num,num)):
        if i==4:x+=GAP
        p=project(word(piece,x,y,Z),lens)
        if i==4:book.mark(('Top ' if n==TOP else 'Bottom ')+num,p)
        parts.append(p)
        x+=width(piece,Z)+(GAP if i==4 else 0.)
    book.mark(('Top' if n==TOP else 'Bottom')+' line',np.vstack(parts))
    book.mark('Line '+str(n),project(word(str(n),222.,y,97.,align=1.),lens))
    if review:
        x=caret(BOTTOM,'6')[0]
        book.mark('Proposed 12',project(word('12',x+116.,y+ROW,Z),lens))
        # Reserve the full SVG viewBox, wider than the visible arrow ink.
        r=.5*132.*.93
        book.mark('Accept arrow',project(border(316.-r,y-r,316.+r,y+r),lens))
def menu(book,q):
    cam=hint.hint_camera(q)
    def entry(label,x,y,z,style=MENU,ls=0.,align=0.):
        p=word(label,x,y,z,style,ls,align)*hint.MENU_SCALE+np.array(hint.MENU_AT)
        book.mark(label,project(p,cam))
    entry('Copilot Next Edit Suggestion',32.,35.,24.,HEADER,-.01)
    entry('Go To / Accept',83.,93.,26.)
    entry('Tab',337.,93.,22.,align=.5)
    box=border(305.,75.,369.,111.)*hint.MENU_SCALE+np.array(hint.MENU_AT)
    book.mark('Shortcut box',project(box,cam))

def gather():
    book=Record()
    st=Tape(book)
    groups=[(137,247),(275,439),(558,713),(771,1035),(1318,1572),(2364,2616)]
    for start,stop in groups:
        for q in range(start,stop):
            if q%30==0:budget(ROOT)
            book.frame=q
            if q<247:overture.caption(st,q)
            elif q<439:
                num='6' if q<entry.DIGIT1 else '1' if q<entry.DIGIT2 else '12'
                row(book,TOP,num,entry.page_lens(q))
            elif q<713:divide.half_type(st,q)
            elif q<=hint.JUMP:
                hint.hint(st,q)
                if q<834:row(book,TOP,'12',hint.hint_camera(q))
                if q>=842:menu(book,q)
            elif q<1035:hint.hint_key(st,q,hint.hint_camera(hint.JUMP))
            elif q<1572:
                hot=q<=register.PRESS
                row(book,BOTTOM,'6' if hot else '12',register.proof_camera(q-register.PRESS),hot)
                register.ink_motion(st,q)
            else:
                signet.signature(st,q,0)
                for label,y,z,settings,space in [('GitHub Copilot',462.,188.,signet.SIGN,-.008),
                            ('Next edit suggestions',670.,89.,signet.SUB,-.007)]:
                    p=word(label,960.,y,z,settings,space,.5)
                    p=(p-[960.,540.])*[1924./1920.,1082.25/1080.]+[960.,540.]
                    book.mark(label,project(p,st.back))
    return book

def report(tag='fit',width=390):
    book=gather()
    requests=[
        ('Change',137,247),('one',137,247),('thing.',137,247),
        ('Top line',275,439),('Line 7',275,439),('Top 6',275,397),('Top 1',397,408),('Top 12',408,439),
        ('And the',558,713),('other',558,713),('half?',558,713),
        ('Top 12',771,834),('Copilot Next Edit Suggestion',842,1006),('Go To / Accept',842,1006),
        ('Tab',842,923),('Tab legend',940,1016),('Cap',941,1016),
        ('Bottom line',1318,1572),('Line 23',1318,1572),('Accept arrow',1318,1549),('Proposed 12',1318,1549),
        ('Bottom 6',1318,1549),('Bottom 12',1549,1572),('Tab legend',1490,1565),('Cap',1490,1565),
        ('GitHub Copilot',2364,2616),('Next edit suggestions',2364,2616)]
    gaps=[('Change','one',176,217),('one','thing.',176,217),
          ('Go To / Accept','Pointer',901,925),('Pointer','Shortcut box',901,925),
          ('Go To / Accept','Cap',923,1007),('Proposed 12','Cap',1498,1549),('Bottom line','Cap',1502,1565)]
    frames=[dict(label=name,**book.passage(name,range(i,j),width)) for name,i,j in requests]
    slots=[dict(left=a,right=b,gap=book.separate(a,b,range(i,j),width)) for a,b,i,j in gaps]
    handoff=[]
    for k in range(922,928):
        state=book.by_time[k]
        before=state['Tab']['box']
        after=state['Tab legend']['box']
        delta=(after-before)*width/1920.
        center=(delta[:2]+delta[2:])*.5
        gap=(state['Cap']['box'][0]-state['Pointer']['box'][2])*width/1920.
        handoff.append(dict(frame=k,center_delta=center,extent_delta=delta[2:]-delta[:2],
                            key_opacity=state['Tab legend']['alpha'],pointer_clearance=gap))
    data=plain(dict(viewport_width=width,visible=frames,spacing=slots,handoff=handoff))
    root=ROOT/'research';root.mkdir(exist_ok=True)
    (root/(tag+'-'+str(width)+'.json')).write_text(json.dumps(data,indent=2),'utf8')
    (root/(tag+'-coords.json')).write_text(json.dumps(plain(book.by_time)),'utf8')
    for s in data['visible']:print(s['label'],s['run'],s.get('margin'),s.get('ink_height'),flush=True)
    for s in data['spacing']:print(s['left'],s['right'],s['gap'],flush=True)
    for s in data['handoff']:print('Tab legend',s,flush=True)
    return data
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='fit')
    args.add_argument('--width',type=int,default=390)
    opts=args.parse_args()
    report(opts.tag,opts.width)
