"""Positions used to select the gesture crops. Passes are isolated stills."""
from gate import *
import mobile
from screen import touchboard
from contextlib import contextmanager
@contextmanager
def record(c):
    points={}
    pointer,words,resize=Group.pointer,Group.text,mobile.resize_cursor
    def point0(key,x,y,w=None,h=None):
        data=[x,y]if w is None else[x,y,w,h]
        if -40<x<1960. and -38<y<1118.:
            points.setdefault(key,[]).append((c.now*60.,*[round(n,2)for n in data]))
    def p(g,x,y,s=73.,hand=False,press=.0,a=1.,ang=0.,tone=0):
        if a>.25:point0('pointer',*g.at(x,y),g.z*s*(1.-.139*press),press)
        return pointer(g,x,y,s,hand,press,a,ang,tone)
    def r(g,x,y,w,a):
        if a>.2:point0('drag',*g.at(x,y),g.z*w,a)
        resize(g,x,y,w,a)
    def t(g,txt,*args,**kwargs):
        b=words(g,txt,*args,**kwargs)
        if txt in [ASK,NOTE_C,PHONE_C,TAG_C,'1 comment','Annotate','2 files changed','+16','src/motion.js','Aster identity']or 'mark.on' in txt or '(hover: none)' in txt or 'logo.toggle()' in txt:
            x,y=g.at(b[0],b[1]);u,v=g.at(b[2],b[3])
            point0(txt,.5*(u+x),.5*(v+y),u-x,v-y)
        return b
    Group.pointer=p
    Group.text=t
    mobile.resize_cursor=r
    try:yield points
    finally:
        Group.pointer=pointer
        Group.text=words
        mobile.resize_cursor=resize
def positions(c,f):
    m={}
    if 525<=f<=554:
        z=note_state(529.)
        a=coast(f,529.,546.)
        x,y=arc(point(z.cam,*BADGE),point(pedestal(f),*marker_match(c.ui)),a,-30.,-106.)
        m['label']=[x,y]
    if 641<=f<=708:
        m['plus']=point(status_camera(c.ui,f),*status_pos(c.ui)[0])
    if 1900<=f<=1983 or 2188<=f<2228:
        cx,cy,w,z,r,top,wide=position_touch(f)
        u,v=contact_position(T1 if f<2000 else T2)
        m['pad']=(cx+r*u,cy+r*v)
    if 2458<=f<=2503:
        t=local_frame(f)
        x,y,w,h,*_=arc0(source_bar(c.ui),destination_bar(t),t,2)
        m['caret']=(x,y,w,h)
    return {k:[round(p,2)for p in v]for k,v in m.items()}
def proof(rows,key='detail-study',target='final'):
    room()
    c=Camera(FORMATS[target])
    sheet,add=touchboard(rows)
    positions0={}
    for f,x,y in rows:
        room()
        with record(c)as d:
            pic=c.picture(f)
        collect={k:min(v,key=lambda e:abs(e[0]-f))[1:] for k,v in d.items()}
        collect.update(positions(c,f))
        positions0[f]=collect
        add(f,pic)
    c.finish()
    save(SEE/(key+'.json'),positions0)
    sheet.save(H/'review'/(key+'.png'))
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--key',default='detail-study')
    args.add_argument('--target',default='final')
    args.add_argument('--rows',default='details.json')
    x=args.parse_args()
    proof(load(H/x.rows),x.key,x.target)
