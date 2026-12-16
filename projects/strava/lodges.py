"""Schematic 3D buildings at the pass, laid out on the 2023 aerial photograph.
Each ridge is traced against the summit detail in review/finish-plan.png. Heights,
roof pitches and elevations are art-directed approximations for a short aerial cut.
"""
from prep import ROOT,C,A,np,cv,budget
from math import *
MARK=np.array([-568.402,-186.458])
CENTRE=np.array([456.,412.])
RES=896
EXTENT=448.
# Endpoints of the ridge, full roof width in pixels, eaves, crown, wall, roof.
FOOTPRINTS=[
    ((506,446),(505,508),42,11.8,2.4,0x89746b,0x6b6661),
    ((505,502),(483,565),38,11.45,3.8,0x98786c,0x706f6b),
    ((478,451),(478,493),17,4.35,.8,0xbfb5a4,0x494850),
    ((458,359),(492,374),21,5.25,1.76,0xc3b9a2,0x777574),
    ((453,371),(485,386),11,3.25,.78,0xb3a38b,0xbab8bc),
    ((390,285),(427,333),24,7.8,2.2,0x938776,0xa59582),
    ((426,328),(452,342),16,5.6,1.8,0xbdae93,0x764d3f),
    ((414,331),(433,357),17,4.85,1.7,0xb3a896,0x4b4945),
    ((398,406),(411,432),32,6.45,2.6,0xc4bda9,0x777670),
    ((343,402),(383,445),26,5.72,2.27,0xd3c2a8,0x797469),
    ((381,449),(412,424),26,4.5,1.8,0xbbb093,0x67675f),
    ((292,415),(292,486),31,13.4,4.6,0xb6ab99,0x74818a),
    ((289,488),(309,506),24,10.9,2.4,0x8e7c68,0x70483b),
    ((274,500),(305,485),17,6.7,2.2,0xaa836b,0x67524a),
    ((293,563),(356,508),30,8.6,3.1,0xc6b4a1,0xa8533e),
    ((160,309),(228,373),25,6.3,1.5,0xa48f7d,0x594a44),
    ((321,666),(338,709),29,5.15,1.25,0x71675d,0x686b67),
    ((298,673),(305,688),20,4.65,.78,0xb8ab96,0xab9d93),
]
def world(p):
    return MARK+(np.asarray(p)-CENTRE)*[1.,-1.]/1.875
def atlas(p):
    return ((np.asarray(p)[...,:2]-MARK)*[1.,-1.]/EXTENT+.5)*RES
def color(v):
    return np.array([v>>16,(v>>8)&255,v&255])/255.
class Lodges:
    def __init__(self):
        self.z=np.load(C/'height.npy',mmap_mode='r')
        self.rows=[]
        self.hulls=[]
        self.gables=[]
        self.hits=[]
    def elevation(self,xy):
        p=np.asarray(xy).astype('float32')
        u=(p[...,0]+4000.)*.4-.5
        v=(5040.-p[...,1])*.4-.5
        return cv.remap(self.z,u,v,cv.INTER_LINEAR).reshape(u.shape).astype('float32')/16.+768.
    def face(self,points,material,tint,sign,uv=None):
        p=np.asarray(points)
        e=p[1]-p[0];d=p[2]-p[0]
        normal=np.cross(e,d)
        normal/=np.linalg.norm(normal)
        if normal@sign<0.:normal=-normal
        if uv is None:
            e=e/np.linalg.norm(e)
            v=np.cross(normal,e)
            uv=np.column_stack(((p-p[0])@e,(p-p[0])@v))
        data=np.column_stack((p,np.tile(normal,(len(p),1)),uv,np.tile(tint,(len(p),1)),np.full(len(p),material),np.full(len(p),self.serial)))
        self.rows.append(data[[0,1,2,0,2,3] if len(p)==4 else [0,1,2]])
    def house(self,num,params):
        self.serial=num
        a,b,wide,wall,crown,plaster,clad=params
        p=world(a)
        q=world(b)
        U=(q-p)/np.linalg.norm(q-p)
        V=np.array([-U[1],U[0]])
        W=wide/(2.*1.875)
        L=np.linalg.norm(q-p)
        v=np.asarray([world(a),world(b),(p+q)*.5,p+V*W*.7,p-V*W*.7,q+V*W*.7,q-V*W*.7])
        z0=float(np.median(self.elevation(v)))
        def loc(x,y,z):
            return np.array([*(p+U*x+V*y),z0+z])
        roof=[loc(0.,-W,wall),loc(L,-W,wall),loc(L,W,wall),loc(0.,W,wall)]
        self.hulls.append(np.array(roof))
        self.hits.append(z0+wall+crown)
        walls=color(plaster)
        top=color(clad)
        self.gables.append(np.array([loc(0.,0.,wall+crown),loc(L,0.,wall+crown)]))
        def siding(a,b,c,d,normal):
            span=np.linalg.norm(b-a)
            levels=max(1,round(wall/2.98))
            bays=max(2,round(span/2.88))
            y0=-24.*levels/wall
            uvs=[(0.,y0),(bays,y0),(bays,levels),(0.,levels)]
            self.face([a,b,c,d],0.,walls,normal,uvs)
        for side in (-1.,1.):
            sideN=[*(side*V),0.]
            y=side*(W-.45)
            siding(loc(0.,y,-24.),loc(L,y,-24.),loc(L,y,wall),loc(0.,y,wall),sideN)
            brim=[loc(-.38,side*W,wall),loc(L+.38,side*W,wall),
                  loc(L+.38,0.,wall+crown),loc(-.38,0.,wall+crown)]
            self.face(brim,1.,top,[.0,.0,1.])
            self.face([brim[0],brim[1],brim[1]-[0.,0.,.26],brim[0]-[0.,0.,.26]],2.,top*.52,sideN)
            # A projecting continuous sill below the upper rows.
            if wall>7.:
                rail=[loc(.12,y,wall-2.85),loc(L-.12,y,wall-2.85),loc(L-.12,side*(W+.1),wall-2.85),loc(.12,side*(W+.1),wall-2.85)]
                self.face(rail,2.,top*.91,[.0,.0,1.])
                self.face([rail[3],rail[2],rail[2]+[0.,0.,.61],rail[3]+[0.,0.,.61]],2.,top*.66,sideN)
        for x,s in [(0.,-1.),(L,1.)]:
            faceN=[*(s*U),0.]
            siding(loc(x,-W+.45,-24.),loc(x,W-.45,-24.),loc(x,W-.45,wall),loc(x,-W+.45,wall),faceN)
            self.face([loc(x,-W+.45,wall),loc(x,W-.45,wall),loc(x,0.,wall+crown)],2.,walls*.74,faceN)
        if wall>5.4:
            for d in ([.21,.73] if L>24. else [.4]):
                x=d*L
                a=[loc(x,-.3,wall+crown-.79),loc(x+.77,-.3,wall+crown-.79),loc(x+.77,.45,wall+crown-.79),loc(x,.45,wall+crown-.79)]
                b=[k+[0.,0.,2.15] for k in a]
                for i,n in enumerate((-V,U,V,-U)):
                    j=(i+1)%4
                    self.face([a[i],a[j],b[j],b[i]],2.,walls*.66,[*n,0.])
                self.face(b,2.,top*.47,[0.,0.,1.])
    def cast(self,sun):
        sun=np.asarray(sun,dtype='float64')
        casts=np.zeros((RES,RES),'uint8')
        depth=np.zeros((RES,RES),'float32')
        contact=np.zeros_like(casts)
        ray=np.linspace(.0,138.,191)
        for roof,ridge,z in zip(self.hulls,self.gables,self.hits):
            pts=np.concatenate([roof,ridge],axis=0)
            paths=pts[:,None,:]-ray[None,:,None]*sun
            terrain=self.elevation(paths[:,:,:2])
            at=paths[:,:,2]<=terrain
            k=np.where(at.any(axis=1),np.argmax(at,axis=1),len(ray)-1)
            shadows=paths[np.arange(len(pts)),k,:]
            silhouette=np.concatenate([roof,shadows])
            hull=cv.convexHull(np.round(atlas(silhouette)).astype('int32'))
            base=np.round(atlas(roof)).astype('int32')
            cv.fillConvexPoly(casts,hull,229)
            cv.fillConvexPoly(contact,base,255)
            # Preserve the gable. A full-height block would incorrectly hide the
            # rider beside the lower eaves when validating low lens positions.
            shell=np.zeros_like(casts)
            cv.fillConvexPoly(shell,base,255)
            iy,ix=np.nonzero(shell)
            axis=atlas(roof[1])-atlas(roof[0])
            axis/=np.linalg.norm(axis)
            uv=np.column_stack((ix,iy))-atlas(roof[0])
            width=np.linalg.norm(atlas(roof[3])-atlas(roof[0]))
            along=np.clip(np.abs(uv@[-axis[1],axis[0]])/width,0.,1.)
            pitch=1.-abs(2.*along-1.)
            altitude=roof[0,2]+(float(z)-roof[0,2])*pitch
            depth[iy,ix]=np.maximum(depth[iy,ix],altitude)
        casts=cv.GaussianBlur(casts,(11,11),2.1)
        contact=cv.GaussianBlur(cv.dilate(contact,np.ones((4,4),'uint8')),(9,9),1.25)
        return np.maximum(casts,contact),depth
def mesh(sun):
    l=Lodges()
    for i,params in enumerate(FOOTPRINTS):l.house(i+1,params)
    shadows,depth=l.cast(sun)
    verts=np.concatenate(l.rows).astype('float32')
    return verts,shadows,depth
if __name__=='__main__':
    budget(ROOT)
    s=np.array([.86,.40,.22])
    v,g,h=mesh(s/np.linalg.norm(s))
    print(len(v)//3,'triangles',h.max(),'highest roof')
    cv.imwrite(str(ROOT/'review'/'lodge-shadow.png'),g[210:710,113:746])
    np.save(C/'roofs.npy',h)
