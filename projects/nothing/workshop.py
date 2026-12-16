"""Small precision shop for the original Kiprill camera, dimensions in millimetres."""
from shape import *

class Stock(Mesh):
    def __init__(self):
        super().__init__()

    def extrude(self, outlines, section, mat, extra=0, center=(0.,0.,0.), flip=False):
        # outlines LxNx2. Each profile entry supplies the z depth plus an
        # explicit normal angle. Sharp corners receive disconnected loops.
        out=np.asarray(outlines)
        xy,nn=out[:,:,:2],out[:,:,2:]
        ht,ang=np.asarray(section).T
        a=np.deg2rad(ang)[:,None]
        xyz=vec(xy[:,:,0],xy[:,:,1],ht[:,None])
        normal=vec(nn[:,:,0]*np.cos(a),nn[:,:,1]*np.cos(a),np.sin(a))
        self.grid(np.asarray(center)+xyz,xyz,mat,extra,n=normal,flip=flip)

    def cut(self,width,height,corners,insets,n=26):
        tr,tl,bl,br=np.broadcast_to(corners,4)
        xr=width*.5;yr=height*.5
        a=(np.linspace(.0,pi*.5,n+1)[None,:]+np.arange(4)[:,None]*pi*.5).ravel()
        nx,ny=np.cos(a)[None,:],np.sin(a)[None,:]
        cx=np.repeat([xr-tr,-xr+tl,-xr+bl,xr-br],n+1)[None,:]
        cy=np.repeat([yr-tr,yr-tl,-yr+bl,-yr+br],n+1)[None,:]
        rad=np.repeat([tr,tl,bl,br],n+1)[None,:]
        d=np.asarray(insets)[:,None]
        r=rad-d
        # Preserve the centers of the corner radii for offset contours.
        cx=cx+np.sign(cx)*np.minimum(.0,r)
        cy=cy+np.sign(cy)*np.minimum(.0,r)
        r=np.maximum(0.,r)
        p=np.stack(np.broadcast_arrays(cx+nx*r,cy+ny*r,nx,ny),axis=-1)
        return np.concatenate([p,p[:,0:1]],axis=1)

    def plate(self,center,size,radius,z0,z1,mat,edge=.34,bottom=None,bevel=None,extra=0,n=20,nz=7,cap=None):
        top=edge if bevel is None else bevel
        bottom=edge if bottom is None else bottom
        assert top+bottom<=z1-z0+.0001, (size,edge,z0,z1,top,bottom)
        x,y=center
        if bottom>0:
            ba=np.linspace(-90.,0.,nz+1)
            bd=bottom*(1.-np.cos(np.deg2rad(ba)))
            bz=z0+bottom*(1.+np.sin(np.deg2rad(ba)))
        else:ba=np.array([0.]);bd=np.array([0.]);bz=np.array([z0])
        if top>0:
            ta=np.linspace(0.,90.,nz+1)
            td=top*(1.-np.cos(np.deg2rad(ta)))
            tz=z1-top*(1.-np.sin(np.deg2rad(ta)))
        else:ta=np.array([0.]);td=np.array([0.]);tz=np.array([z1])
        pp=self.cut(*size,radius,np.r_[bd,td],n=n)
        self.extrude(pp,np.c_[np.r_[bz,tz],np.r_[ba,ta]],mat,extra,(x,y,0.))
        if cap is None:cap=mat
        for sign,pos,z in [(-1,pp[0],z0),(1,pp[-1],z1)]:
            if cap<0:continue
            co=np.r_[[[0.,0.]],pos[:,:2]]
            v=vec(co[:,0],co[:,1],z)
            nn=vec(co[:,0]*0.,0.,sign)
            j=np.arange(1,len(co)-1)
            tri=np.c_[j*0,j,j+1]
            self.add(v+[x,y,0.],nn,v,cap,extra,tri)

    def mouth(self,center,size,r,section,mat,extra=0,n=18):
        x,y=center
        d,z,a=np.asarray(section).T
        pp=self.cut(*size,r,d,n=n)
        self.extrude(pp,np.c_[z,a],mat,extra,(x,y,.0))

    def lathe(self,center,section,mat,extra=0,n=160):
        # Radius, z and normal angle from horizontal. Negative radii are invalid.
        x,y=center
        r,z,ang=np.asarray(section,float).T
        assert np.min(r)>=0.
        a=np.deg2rad(ang)[:,None]
        b=np.linspace(.0,2.*pi,n+1)[None,:]
        nx,ny=np.cos(b),np.sin(b)
        xyz=vec(r[:,None]*nx,r[:,None]*ny,z[:,None])
        normal=vec(nx*np.cos(a),ny*np.cos(a),np.sin(a))
        self.grid(np.asarray([x,y,.0])+xyz,xyz,mat,extra,n=normal)

    def slug(self,center,r,z0,z1,edge,mat,extra=0,n=120,nz=5):
        edge=min(edge,(z1-z0)*.495)
        profile=[(0,z0,-90.)]
        for a in np.linspace(-90.,0.,nz+1):
            profile.append((r-edge*(1.-cos(angle(a))),z0+edge*(1.+sin(angle(a))),a))
        for a in np.linspace(0.,90.,nz+1):
            profile.append((r-edge*(1.-cos(angle(a))),z1-edge*(1.-sin(angle(a))),a))
        profile.append((0.,z1,90.))
        self.lathe(center,profile,mat,extra,n=n)

    def flute(self,center,radius,z0,z1,depth,count,mat,extra=0):
        # Separate lands and grooves on milled control. The cap stays smooth.
        x,y=center
        frac=np.array([.0,.085,.273,.41,.59,.727,.915,1.])
        notch=np.array([1.,.98,.24,.0,.0,.24,.98,1.])
        k=(np.arange(count)[:,None]+frac[None,:]).ravel()
        b=k*2.*pi/count
        notch=np.tile(notch,count)
        height=z1-z0
        base=np.array([z0,z0+.087*height,z0+.22*height,z1-.22*height,z1-.087*height,z1])
        weight=np.array([0.,.65,1.,1.,.65,0.])
        r=radius-depth*notch[None,:]*weight[:,None]
        xyz=vec(r*np.cos(b),r*np.sin(b),base[:,None])
        # explicit normals at groove seam to avoid a temporal zipper
        normal=normalize(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=0)))
        tangent=np.stack([-np.sin(b),np.cos(b),b*0.],axis=-1)
        nor=np.stack([np.cos(b),np.sin(b),b*0.],axis=-1)
        cut=(np.arange(len(b))%len(frac)==0)|(np.arange(len(b))%len(frac)==len(frac)-1)
        normal[:,cut]=nor[None,cut]
        self.grid(xyz+[x,y,0.],xyz,mat,extra,n=normal)
