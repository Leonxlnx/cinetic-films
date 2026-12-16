from studio import *
from scipy.interpolate import CubicSpline, PchipInterpolator
NX=760
NY=12
def basis(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1)[:,None],1e-8)
def vertices(n,m):
    idx=np.arange((n+1)*(m+1)).reshape(n+1,m+1)
    a=idx[:-1,:-1].ravel()
    return np.c_[a,a+m+1,a+1,a+1,a+m+1,a+m+2].astype('i4').ravel()
class Strip(Studio):
    def __init__(self,width=960,look=0):
        super().__init__(width,samples=4)
        self.look=look
        from press import bevel_resources
        bevel_resources(self)
        self.vb=self.gl.buffer(reserve=(NX+1)*(NY+1)*32)
        self.ib=self.gl.buffer(vertices(NX,NY))
        self.compile('fold','fold.glsl',('letters',),vertex='fold.vert',
                     buffers=[(self.vb,'3f 3f 2f','pos','normal','code')],index_buffer=self.ib)
        self.text={}
        self.flat_templates={}
        for i,clue in enumerate(CLAUSES):
            for m,(label,k,ls,em) in enumerate([(clue,'Text',-.027,248),(HEADS[i],'Semibold',HEAD_LS,512)]):
                a,w=alpha(label,k,ls,em=em)
                key=f'word{i}{m}'
                self.texture(key,a,8)
                self.text[i,m]=(key,a.shape[1]/em,a.shape[0]/em)
    def draw_strip(self,i,m,points,t,params,n=NX,hold=0.,gap=0.):
        key,w,h=self.text[i,m]
        # A two-knot flat face is a straight line. The general Hermite
        # interpolation below is reserved for the curled versions.
        if (len(points)==2 and points[0][1:]==points[1][1:]
                and points[0][4]==0. and points[0][5]==0.):
            if n not in self.flat_templates:
                flat=np.zeros((n+1,NY+1,8),dtype='f4')
                flat[:,:,5]=1.
                flat[:,:,6]=np.linspace(0.,1.,n+1)[:,None]
                flat[:,:,7]=np.linspace(0.,1.,NY+1)[None,:]
                self.flat_templates[n]=flat
            data=self.flat_templates[n].copy()
            x,y,z,em,_,_=points[0]
            length=points[1][0]-x
            data[:,:,0]=np.linspace(x,points[1][0],n+1)[:,None]
            data[:,:,1]=np.linspace(y-em*h*.5,y+em*h*.5,NY+1)[None,:]
            data[:,:,2]=z
            self.vb.write(data)
            self.draw('fold',self.ms,(key,),n=n*NY*6,t=float(t),member=m,look=self.look,
                      pressureLayer=int(i in (0,1,2) and self.look==2),**params)
            return length/(em*w)
        guide=np.array(points)
        pos=guide[:,:3]
        knots=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pos,axis=0),axis=-1))]
        knots/=knots[-1]
        q=np.linspace(0.,1.,n+1)
        spine=CubicSpline(knots,pos)(q)
        width,roll,curv=PchipInterpolator(knots,guide[:,3:])(q).T
        tangent=basis(np.gradient(spine,axis=0))
        up=basis(np.c_[-tangent[:,1],tangent[:,0],np.zeros(n+1)])
        horizon=np.cross(tangent,up)
        theta=np.radians(roll)[:,None]
        down=up*np.cos(theta)+horizon*np.sin(theta)
        zaxis=horizon*np.cos(theta)-up*np.sin(theta)
        v=np.linspace(-h*.5,h*.5,NY+1)[None,:,None]
        X=spine[:,None,:]+down[:,None,:]*v*width[:,None,None]+zaxis[:,None,:]*v*v*curv[:,None,None]
        N=zaxis[:,None,:]-2*down[:,None,:]*v*curv[:,None,None]/width[:,None,None]
        length=np.cumsum(np.r_[0,np.linalg.norm(np.diff(spine,axis=0),axis=-1)*2/(width[1:]+width[:-1])])
        data=np.empty((n+1,NY+1,8),dtype='f4')
        data[:,:,:3]=X
        data[:,:,3:6]=N
        data[:,:,6]=(length/length[-1])[:,None]
        data[:,:,7]=.5+v[0,:,0]/h
        self.vb.write(data)
        self.draw('fold',self.ms,(key,),n=n*NY*6,t=float(t),member=m,look=self.look,
                      pressureLayer=int(i in (0,1,2) and self.look==2),**params)
        return length[-1]/w
    def frame(self,t):
        i=0
        hero_em=416.
        hero_w=hero_em*self.text[i,1][1]
        left=-(hero_w*.485)
        right=left+hero_w
        self.ms.clear(.954,.962,.982,1.)
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        angle=6*sin(.7*t)
        view=dict(spin=g.mat(6.,-12.+angle,-8.),move=(12.,-8.,0.),eye=(0.,0.,0.),lens=2310.,focus=(0.,0.))
        route=[
            (-1620,200,-940,324,-28,-18),
            (-1185,-381,-672,270,-14,-13),
            (-502,-482,-436,206,2,-13),
            (245,-452,-358,198,13,28),
            (809,-337,-184,181,54,24),
            (944,-46,-162,198,115,22),
            (822,240,-272,185,158,17),
            (417,454,-540,203,212,23),
            (-134,534,-602,258,205,15),
            (-790,477,-470,302,168,-15),
            (-1172,192,-466,233,122,-26),
            (-1016,56,-202,241,28,-19),
            (-775,0,-9,270,24,7),
            (left-6.,0,0,hero_em,0,0),
        ]
        hero=[(left,0,0,hero_em,0,0),(right,0,0,hero_em,0,0)]
        a=self.draw_strip(i,0,route,t,view)
        self.draw(f'press{i}',self.ms,n=-1,leftX=left,em=hero_em,t=t,look=self.look,relief=(-54.,12.,-112.),sway=.84,**view)
        b=self.draw_strip(i,1,hero,t,view,20)
        print(f'aspect fit {a:.3f}/{b:.3f}')
        return self.finish()
if __name__=='__main__':
    opt=args()
    check(Strip(opt.width,opt.look),opt)

