"""Lift each letter of the artist credit off the display.

The cap masks, side-wall outlines, counters and the original credit use one
Inter layout. All displacements start in measured device coordinates.
"""
from find import *
from dataclasses import replace
from scipy.ndimage import gaussian_filter1d
from PIL import Image
ORIGIN=np.array([(BYLINE[0]-220.)/108.,(419.5-BYLINE[1])/108.,0.])
KNOTS=np.array([
# b             camera (local)       look (local)           hfov   roll
[45.16,      .44,-.38,2.426,       .138,.162,.0,              47.,5.],
[45.44,      .447,-.35,2.30,       .0,.057,.086,              47.,4.7],
[45.79,      .426,-.541,2.51,      .0,.055,.276,              47.,1.4],
[46.13,      .534,-.777,2.844,     .04,.064,.42,              48.,-4.91],
[46.61,      .338,-.612,2.906,     .015,.073,.48,             48.,-11.98],
[47.12,     -.05,-.983,2.914,     .0,.07,.511,               48.,-6.99],
[47.47,     -.566,-1.246,2.57,    -.012,.017,.508,            48.,-3.1],
[47.91,     -.819,-1.526,2.26,    -.04,-.064,.492,            48.,1.54],
[48.42,     -.447,-1.843,2.1,     -.01,-.064,.467,            48.,3.04],
[49.13,      .094,-1.671,2.274,    .018,-.073,.437,           48.,.0],
[50.,        .131,-1.244,2.532,     .0,-.116,.397,            48.,-4.3],
[51.,        .0,-.642,2.762,        .0,-.129,.298,            48.,-1.6]
])
CREDIT=PchipInterpolator(KNOTS[:,0],KNOTS[:,1:],axis=0)
BIRTH=45.08
def headline(b):
    ref=result(b)
    if b<BIRTH:return ref
    raw=CREDIT(max(KNOTS[0,0],min(KNOTS[-1,0],b)))
    a=ease(b,45.21,45.71)
    eye=np.array(ref.camera)*(1.-a)+(ORIGIN+raw[:3])*a
    aim=np.array(ref.aim)*(1.-a)+(ORIGIN+raw[3:6])*a
    press=ease(b,45.142,45.951)
    plate=ease(b,46.021,47.688)
    bend=ease(b,46.576,48.232)
    return replace(ref,camera=tuple(eye),aim=tuple(aim),lens=mix(ref.lens,float(raw[6]),a),
                   roll=mix(ref.roll,float(raw[7]),a),surge=(1.,press,plate,bend))
def outline():
    ink=readout.label(ARTIST,'Book',height=413)
    raster=np.asarray(ink)
    h,w=raster.shape
    active=np.max(raster,axis=0)>116
    cut=np.where(np.diff([0,*active.astype(int),0]))[0]
    sections=cut.reshape(-1,2)
    if len(sections)!=12:raise ValueError(('glyphs',sections))
    padded=np.pad(raster,4)
    vertices=[];faces=[]
    span=BYLINE[2]/108.;rise=BYLINE[3]/108.
    centers=[]
    def cap(u,v,xmid,k,z):
        x=(u-xmid)*span/w
        y=(.5-v/h)*rise
        vertices.append([x,y,z,0.,0.,1.,(u+4.)/(w+8.),(v+4.)/(h+8.),0.,k])
    for i,(l,r) in enumerate(sections):
        mid=.5*(l+r);centers.append((mid/w-.5)*span)
        # Front and reverse are the same cut. A 6 x 9 lattice permits bending.
        nx,ny=7,10
        for z in [1.,0.]:
            first=len(vertices)
            for row,v in enumerate(np.linspace(-2.,h+2.,ny)):
                for col,u in enumerate(np.linspace(l-2.,r+2.,nx)):
                    cap(u,v,mid,i,z)
                    if row and col:
                        p=first+row*nx+col
                        faces.extend([p-nx-1,p-nx,p,p-nx-1,p,p-1])
        # Trace all contours, including the holes inside letters.
        mask=(raster[:,l:r]>127).astype('u1')
        contours,_=cv.findContours(mask,cv.RETR_LIST,cv.CHAIN_APPROX_NONE)
        for points in contours:
            p=points.reshape(-1,2).astype('f')
            if len(p)<5:continue
            p[:,0]=(p[:,0]+.5+l-mid)*(span/w)
            p[:,1]=(.5-(p[:,1]+.5)/h)*rise
            smoothed=gaussian_filter1d(p,1.85,axis=0,mode='wrap')
            tangent=np.roll(smoothed,-2,axis=0)-np.roll(smoothed,2,axis=0)
            n=np.stack((tangent[:,1],-tangent[:,0]),axis=1)
            n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-7)
            first=len(vertices)
            for k,((x,y),(a,b)) in enumerate(zip(smoothed,n)):
                for z in [0.,1.]:
                    vertices.append([x,y,z,a,b,0.,0.,0.,1.,i])
                v=first+2*k;u=first+2*((k+1)%len(p))
                faces.extend([v,u,v+1,u,u+1,v+1])
    return np.asarray(vertices,'f'),np.asarray(faces,'i'),np.asarray(centers,'f'),padded

def place(b,centers):
    data=[]
    for i,x in enumerate(centers):
        u=(i-5.5)/5.5
        t=b-BIRTH-i*.048
        start=ease(t,0.,.863)
        peak=sin(pi*start)
        pulse=gauss(b,46.392+.156*u,.23)
        elevation=.507*start+.079*peak+.066*pulse
        swing=ease(b,46.576,48.232)
        local=x*(1.+.078*start)
        a=local/1.26
        around=1.26*sin(a)
        px=mix(local,around,swing)
        py=.044*start+.124*peak+.019*pulse+1.26*(cos(a)-1.)*swing
        meet=b-(47.979+.038*i)
        seat=ease(meet,-.551,.0)
        after=max(.0,meet)
        bounce=.038*sin(after*16.36)*math.exp(-after*6.79)
        pz=elevation-.122*swing-.089*seat+bounce
        roll=-a*swing+.136*peak*u
        pitch=.162*peak-.241*start*(1.-swing)+.08*pulse
        yaw=-.227*peak+.023*start*u
        depth=.001+.133*start+.041*peak-.041*swing
        data.append([px,py,pz,depth,pitch,yaw,roll,start])
    return np.asarray(data,'f')

class Artist(Found):
    def __init__(self,studio):
        super().__init__(studio)
        g=self.g
        v,i,centers,padded=outline()
        self.centers=centers
        self.vbo=g.buffer(v);self.ibo=g.buffer(i)
        h,w=padded.shape
        self.type=g.texture((w,h),1,padded)
        self.type.repeat_x=False; self.type.repeat_y=False
        self.type.build_mipmaps()
        p=g.program(vertex_shader=studio.common.replace('#version 430','#version 430\n#define VERTEX')+source('filmtype.vert'),
                    fragment_shader=studio.common+source('filmtype.frag'))
        vao=g.vertex_array(p,[(self.vbo,'3f 3f 2f 2f','p','n','uv','kind')],self.ibo)
        self.tracer=p,vao
        setup(p,cut=4,clouds=0,fields=1,origin=tuple(ORIGIN))
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=headline):
        s=self.s;g=self.g
        info=self.draw(plan(b),jitter)
        if b>=BIRTH:
            g.enable(gl.DEPTH_TEST)
            p,vao=self.tracer
            self.type.use(4)
            state=place(b,self.centers)
            setup(p,**info)
            p['glyphs'].write(state)
            vao.render()
            g.disable(gl.DEPTH_TEST)
        self.accumulate(weight)

if __name__=='__main__':
    a=args([45.01,45.09,45.24,45.42,45.61,45.83,46.018,46.14,46.42,46.73,47.1,47.37,47.64,47.9,48.25,48.51,49.,49.53,50.,51.],'name')
    reviews(Artist(Studio(a.w)),a.b,a.n,a.tag,headline)

