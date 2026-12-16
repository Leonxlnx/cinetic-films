from returning import *
from press import side
GREET='Okay, so'
lead_forms={
  'okay':(GREET,'Semibold',-.023),
  'fair':('after a fair','Semibold',-.041),
  'bit':('bit of','Semibold',-.041),
  'back':('back','Semibold',-.033),
  'and':('and','Semibold',-.033),
  'forth':('forth,',Body,Tracking),
}
WEIGHT=512
def project(point,view):
    world=view['spin']@np.array(point)+np.asarray(view['move'])
    delta=world-np.array(view['eye'])
    v=view['lens']/(view['lens']-delta[2])
    return np.array([960.,540.])+delta[:2]*v+view['focus'],v
def align(anchor,destination,rotation,lens=2840.):
    return dict(spin=rotation,move=(*destination,0.)-rotation@np.array([*anchor,0.]),eye=(0.,0.,0.),lens=lens,focus=(0.,0.))
class Opening(Return):
    def lead_load(self,tag):
        if (tag,1)in self.text:return self.text[tag,1]
        s,k,ls=lead_forms[tag]
        a,w=alpha(s,k,ls,em=WEIGHT)
        key='intro-'+tag
        self.texture(key,a,8)
        self.text[tag,1]=key,a.shape[1]/WEIGHT,a.shape[0]/WEIGHT
        v,j=side(s,24,k,ls)
        self.compile('press'+tag,'press.glsl',vertex='press.vert',
                     buffers=[(self.gl.buffer(v),'3f 2f','inkPos','tangent')],index_buffer=self.gl.buffer(j))
        return self.text[tag,1]
    def solid(self,tag,em,view,x=0.,y=0.,center=.5,push=(-.10,.094,-.25),flex=.15):
        _,w,_=self.lead_load(tag)
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        left=x-w*em*center
        relief=np.array(push)*em
        shift=(*view['move'],)
        view=view|dict(move=np.array(shift)+view['spin']@np.array([0.,y,0.]))
        front=[(left,0.,0.,em,0.,0.),(left+w*em,0.,0.,em,0.,0.)]
        if np.linalg.norm(relief)>.42:
            self.draw('press'+tag,self.ms,n=-1,leftX=left,em=em,t=self.t,look=6 if getattr(self,'inverse',False)else 2,relief=relief,sway=flex,**view)
        keep=self.look
        self.look=5 if getattr(self,'inverse',False)else 2
        self.draw_strip(tag,1,front,self.t,view,20)
        self.look=keep
        self.gl.disable(gl.DEPTH_TEST)
        return left+w*em
    def begin(self,t,take=0):
        self.prepare(t)
        key,w,h=self.lead_load('okay')
        rest=382.
        anchor=np.array([.419,-.054])
        pulse1=ease(t,-.084,1.018,1.76)
        pull=ease(t,.294,1.103,1.88)
        flat=ease(t,1.08,1.66)
        if take==1:
            em=1920*(rest/1920)**pulse1
            aim=mix(anchor,np.array([(w+.899)*.5,.0]),pull)
            swing=1.-pulse1
            rotation=g.mat(-21.*swing,44.*swing,-17.*swing)
            dest=(87.*swing,-30.*swing)
        else:
            em=1520*(rest/1520)**pull
            aim=mix(anchor,np.array([(w+.899)*.5,.0]),pulse1)
            swing=1.-pull
            rotation=g.mat(-19.*swing,33.*swing,-12.*swing)
            dest=(-18.,-7.*swing)
        view=align(aim*em,dest,rotation)
        amount=(1.-flat)
        relief=amount*np.array([-.106-.09*swing,.089+.043*swing,-.23-.192*swing])
        end=self.solid('okay',em,view,center=0.,push=relief,flex=.66*amount)
        for i in range(3):
            off=t-(.9375+.1875*i)
            size=spring(off,-.043,.255,5.23)
            pos,scale=project((end+em*(.143+.31*i),em*(.213-.27*(1.-size)),0.),view)
            self.stamp(pos,.09*em*scale*size,.96-.63*flat,.079+.411*i)
        return self.finish()
    def frame(self,t):return self.begin(t,self.look)
if __name__=='__main__':
    opt=args()
    check(Opening(opt.width,opt.look),opt)

