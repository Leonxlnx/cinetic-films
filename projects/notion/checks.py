"""Production geometry checks for Windy!, all measured at the 1920 × 1080 gate.

The probe uses actual shot transforms and glyph outlines. No GPU is required.
The encoded film is checked separately by Cinetic Studio.
"""
from cut import *
from master import TAKES,CHAPTERS
from stride_check import toes
import json

class Probe(Press):
    """Record a few selected material points in place of issuing draw calls."""
    def __init__(self):
        self.w=1920;self.h=1080;self.high=False
        self.solid=Print(None,1.,1.,None);self.registry={}
        self.start()
    def cam(self,x=0.,y=0.,z=0.,span=1920,rx=0.,ry=0.,rz=0.,focus=0.,aperture=.85,focal=1.8,**kw):
        self.view=(v(x,y,z),mat(rx,ry,rz),span,span*focal)
    def plate(self,key,w,h,draw,scale=1.,refresh=False):
        if key not in self.registry:self.registry[key]=Print(key,w,h,None)
        return self.registry[key]
    def project(self,p):
        c,r,span,d=self.view
        view=(p-c)@r
        return view[:,:2]*(1920./span)*d/(d-view[:,2:3])+v(960.,540.)
    def line(self,a,width,col=INK,**kw):
        if abs(width-7.15)<.001:
            self.thread=self.project(xf3(np.array(a),self.M))
    def mesh(self,points,plate=None,color=W,o=1.,**kw):
        if not plate or o<.28:return
        key=plate.name
        if key=='closing-ticket' and points.shape[1]==23:
            eye=print_point(points,(710.-234.)/536.,123./243.)
            self.hole=self.project(xf3(eye[None,:],self.M))[0]
        if not isinstance(key,tuple) or key[0]!='letter':return
        _,txt0,size,face,col,tracking=key
        if size<45:return
        outline,_,em=shape(txt0,face,tracking)
        b=outline.computeTightBounds()
        x=np.array([b.left(),b.right(),b.left(),b.right()])*(size/em)+size*.225
        y=np.array([b.top(),b.top(),b.bottom(),b.bottom()])*(size/em)+plate.h*.5+size*.349
        near=points[0,0]
        u=(points[0,1]-near)*x[:,None]/plate.w
        v0=(points[1,0]-near)*y[:,None]/plate.h
        screen=self.project(xf3(near+u+v0,self.M))
        low=screen.min(axis=0);high=screen.max(axis=0)
        self.ops.append((txt0,*[float(p) for p in (low[0],low[1],1920-high[0],1080-high[1])]))

def margins(s):
    reports=[]
    for name,start,stop in [('draw',2.17,5.),('fly',6.65,10.56),('both',12.15,14.68),('two',39.02,42.66),
                              ('four',42.71,45.46),('answer',69.,73.54),('logo',77.11,82.8)]:
        records=[]
        for i in range(number(start),number(stop)):
            if i%50==0:guard.budget(HERE)
            b=beat(i/60)
            s.start();film(s,b)
            records.extend((i,b,*op) for op in s.ops)
        limits=[]
        for side in range(3,7):
            rec=min(records,key=lambda q:q[side])
            limits.append(dict(frame=rec[0],beat=round(rec[1],3),glyph=rec[2],pixels=round(rec[side],1)))
        if min(x['pixels'] for x in limits)<55:raise AssertionError((name,limits))
        reports.append(dict(shot=name,left=limits[0],top=limits[1],right=limits[2],bottom=limits[3]))
    return reports

def thread_motion(s):
    errors=[];samples=[]
    for i in range(number(73.08),number(75.64)):
        s.start();signoff(s,beat(i/60.))
        if 0.<s.hole[0]<1920.:errors.append(np.linalg.norm(s.thread[-1]-s.hole))
        if s.thread[:,0].min()<1919.<s.thread[:,0].max():
            j=np.flatnonzero(s.thread[:,0]<1919.)[0]
            a,b=s.thread[j-1:j+1]
            y=a[1]+(b[1]-a[1])*(1919.-a[0])/(b[0]-a[0])
            samples.append(float(y))
    jump=np.max(np.abs(np.diff(samples)))
    if max(errors)>1. or jump>15.:raise AssertionError((max(errors),jump))
    return dict(max_eyelet_error_px=round(float(max(errors)),3),max_movement_at_edge_px=round(float(jump),3))

def controls():
    app=calendar_ui
    screen=sk.Surface(1,1)
    original={key:getattr(app,key) for key in ('week','event','pointer','pointer_glove','shade','rr')}
    points=[];events=[];labels={};path_labels=[];red_lines=[];diff=[]
    def record_pointer(c,x,y,*a,**kw):points.append((x,y))
    def record_event(c,x,y,w,h,title,interval,*a,**kw):
        labels[title]=interval
        if title==app.BOOK:events.append((x,y,w,h))
    def record_placement(c,x,y,w,h,r,col,*a,**kw):
        if col==app.RED and kw.get('stroke')==1.65:red_lines.append(y)
    intervals=['4–5PM','3:45–4:45PM','3:30–4:30PM','3:15–4:15PM','3–4PM',
               '2:45–3:45PM','2:30–3:30PM','2:15–3:15PM','2–3PM']
    try:
        app.pointer=app.pointer_glove=record_pointer
        app.week=app.shade=lambda *a,**kw:None
        app.event=record_event
        app.rr=record_placement
        inset=[];gate=[];times={}
        for i in range(number(app.CLICK),number(app.READ)+1):
            t=beat(i/60.)
            points.clear();events.clear();labels.clear();red_lines.clear()
            app.drag(screen.getCanvas(),t,t)
            if labels[app.KITE]!='4–5PM':raise AssertionError('The kite should stay at four.')
            task=labels[app.BOOK]
            if not path_labels or path_labels[-1]!=task:path_labels.append(task)
            if i<number(app.DROP):
                if len(red_lines)!=1:raise AssertionError('Missing placement indicator.')
                expected=1.4-intervals.index(task)*app.H/4.
                diff.append(abs(red_lines[0]-expected))
            elif task!='2–3PM' or red_lines:raise AssertionError('Unexpected state after release.')
            x,y=points[-1]
            cx,cy,w=app.gaze(t)
            px,py=960.+1920.*(x-cx)/w,540.+1920.*(y-cy)/w
            gate.append(min(px,1920.-px,py,1080.-py))
            if i<=number(app.DROP):
                u,v0,width0,h=events[-1]
                inset.append(min(x-u,u+width0-x,y-v0,v0+h-y))
            if i==number(app.READ):
                u,v0=app.SPAN+1.+7.8,35.35
                inset.append(min(x-u,u+302.-x,y-v0,v0+33.75-y))
            if i in (number(app.CLICK),number(app.DROP),number(app.READ)):
                times[i]=[round(px,1),round(py,1)]
        if min(inset)<8 or min(gate)<50:raise AssertionError((min(inset),min(gate)))
        if path_labels!=intervals or max(diff)>.01:raise AssertionError((path_labels,max(diff)))
        return dict(contact_xy_px=times,minimum_gate_clearance_px=round(min(gate),2),minimum_hit_inset_css=round(min(inset),2),
                    task_intervals=path_labels,kite_interval=labels[app.KITE],placement_max_error_css=round(max(diff),4))
    finally:
        for key,value in original.items():setattr(app,key,value)

def story(s):
    """Check that the actual task titles, dates, physical stamps and three cue frames agree."""
    app=calendar_ui
    c=sk.Surface(1,1)
    original=app.ui
    fields=[]
    try:
        app.ui=lambda canvas,text,*a,**kw:fields.append(str(text))
        app.linked_page(c.getCanvas(),app.READ)
        panel=[app.BOOK,'Fri Jul 31','2 PM','3 PM','1h','Illustration tasks','In progress']
        if not all(q in fields for q in panel):raise AssertionError(fields)
        fields.clear()
        app.page(c.getCanvas(),34.5,34.5)
        page=[app.BOOK,'July 31, 2026 2:00 PM','3:00 PM','Illustration tasks','In progress']
        if not all(q in fields for q in page):raise AssertionError(fields)
    finally:app.ui=original
    cues=json.loads((HERE/'cues.json').read_text('utf8'))
    frames={a['action']:a['frame'] for a in cues}
    actions={'Press the Notion entry':app.CLICK,'Release at two':app.DROP,'Manage in Notion':app.READ}
    hits={name:frames[name] for name in actions}
    for action,t in actions.items():
        if frames[action]!=ceil(sec(t)*FPS):raise AssertionError(action)
    stamps={}
    for b,n in ((39.84,'2'),(44.39,'4')):
        s.start();film(s,b)
        glyphs=[item[0] for item in s.ops]
        if n not in glyphs or 'PM' not in glyphs:raise AssertionError(glyphs)
        stamps[number(b)]=n+' PM'
    return dict(context_panel=panel,task_page=page,contact_sound_frames=hits,desk_time=stamps)

def running(b):
    phase,_,height=bound(b)
    x,theta,pull=running_frame(b)
    feet=toes(phase,theta,footprints(b,phase))
    feet[:,0]=feet[:,0]*1.14+x+pull+366.52*phase
    feet[:,1]=feet[:,1]*1.14+125.*height+123.*ease(b,67.17,68.61,1.78)
    return feet
def contacts():
    h=120
    frames=np.arange(round(sec(53.52)*h),round(sec(67.41)*h))
    values=np.stack([running(beat(i/h)) for i in frames])
    summary={}
    for j,key in enumerate(('near fore','far fore','near hind','far hind')):
        ok=values[:,j,1]<.5
        windows=np.flatnonzero(ok&(~np.r_[False,ok[:-1]]))
        slide=[]
        for k in windows:
            stop=k
            while stop+1<len(ok) and ok[stop+1]:stop+=1
            r=values[k:stop+1,j,0]
            if len(r)>1:slide.append(float(np.ptp(r)))
        if max(slide)>.2:raise AssertionError((key,max(slide)))
        summary[key]=dict(planted_intervals=len(slide),max_slide_units=round(max(slide),5))
    return summary

def review():
    guard.budget(HERE)
    s=Probe()
    shots={}
    for key,a,z in zip(CHAPTERS,TAKES,TAKES[1:]):
        shots[key]=dict(frames=z-a,samples=sum(shutter(beat(i/60)) for i in range(a,z)))
    reports=dict(frames=FRAMES,samples=sum(q['samples'] for q in shots.values()),shots=shots)
    for name,fn in [('controls',controls),('story',lambda:story(s)),('thread',lambda:thread_motion(s)),('gait',contacts),('type',lambda:margins(s))]:
        guard.budget(HERE)
        reports[name]=fn()
        print(name,'passed',flush=True)
    (HERE/'out').mkdir(exist_ok=True)
    path=HERE/'out'/'checks.json'
    path.write_text(json.dumps(reports,indent=2),'utf8')
    print(path)
if __name__=='__main__':review()

