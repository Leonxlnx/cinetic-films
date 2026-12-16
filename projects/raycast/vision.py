"""Verify the world-to-head projection and follow through of the three players."""
from relay import *
def glance(p):
    x,y,z,g,e=p
    u,v=rot((e.gaze,e.gaze_y),radians(motion(g,e).pitch))
    return atan2(v,u)
def error(t,p,path=track):
    x,y,z,g,e=p
    a,b=eyes(g,e)
    m,n=path(t)[:2]
    true=atan2(n-y-b*z,m-x-a*z)
    return abs(degrees((true-glance(p)+pi)%tau-pi))
def test():
    for q,start,finish in ((AVATAR,1252,1549),(SQUARE,1413,1549),(STORY,1454,1549)):
        now=[];old=[]
        for t in range(start,finish):
            if t<1380:p=close_up(t)
            else:p=place(q,t,slot_at(q,t))
            if p[4].lid>.74:continue
            u=eyes_on_ball(p,t,q)
            now.append((error(t,u),t))
            old.append((error(t,p),t))
        print(q.id,'old and new median angular miss',*(round(np.median([v for v,t in row]),2)for row in (old,now)),
              'max',*(tuple([round(float(max(row)[0]),2),max(row)[1]])for row in (old,now)))
    for t,q in zip(HITS,SHAPES):
        p=place(q,t,slot_at(q,t))
        a=eyes_on_ball(p,t,q)
        d=SHAPES.index(q)
        u=(.544,.487,.796)[d]
        assert contact_point(*p,SIZE,u)==contact_point(*a,SIZE,u)
        print(t,'degrees off center',round(error(t,a),2),'eye drive',round(a[4].gaze,2),round(a[4].gaze_y,2))
def wild():
    import course
    for a,b in ((2051,2101),(2101,2160),(2160,2266),(2266,2298)):
        live=[]
        for t in range(a,b,3):
            p=course.player(t)
            if p[4].lid>.74:continue
            q=(*p[:4],course.chase_eye(t,p))
            e1,e2=error(t,p,course.follow),error(t,q,course.follow)
            live.append((e1,e2,t))
            assert nose(*p[-2:])==nose(*q[-2:])
        print(a,b,'inclination error, old/new median and max',
              np.round(np.median(np.asarray(live)[:,:2],axis=0),2),
              np.round(np.max(np.asarray(live)[:,:2],axis=0),2))
if __name__=='__main__':
    if '--park' in sys.argv:wild()
    else:test()
