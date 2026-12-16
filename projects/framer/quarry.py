"""Contours to solid letterforms. The front cap is tessellated by horizontal
bands, including negative counters. Outlines carry their own side normals."""
from badlands import *
@lru_cache(None)
def arch():
    side=[(0,1000),(0,978),(74,967,86,937,119,835),(421,0),(490,0),
          (788,881),(813,954,824,973,870,978),(870,1000),(455,1000),
          (455,978),(523,974,550,963,528,894),(463,674),(216,674),
          (164,835),(130,940,169,967,258,978),(258,1000)]
    inside=[(226,643),(454,643),(346,280)]
    return text_path(None,[side,inside])
def polygon(cmd,eps=.12):
    curves=[]
    line=[]
    def finish():
        if len(line)<3:return
        points=np.array(line)
        if np.linalg.norm(points[0]-points[-1])<1e-5:points=points[:-1]
        keep=np.r_[True,np.linalg.norm(np.diff(points,axis=0),axis=-1)>1.e-5]
        if np.count_nonzero(keep)>=3:curves.append(points[keep])
    for verb,p in cmd:
        pts=np.asarray([tuple(x) for x in p])
        if verb==sk.Path.kMove_Verb:
            finish();line=[pts[0]]
        elif verb==sk.Path.kClose_Verb:
            finish();line=[]
        elif verb==sk.Path.kLine_Verb:
            line.append(pts[1])
        elif verb in (sk.Path.kQuad_Verb,sk.Path.kCubic_Verb):
            err=np.max(np.linalg.norm(np.diff(pts,2,axis=0),axis=1))
            n=max(2,min(44,int(ceil(.65*sqrt(err/eps)))))
            u=np.linspace(0,1,n+1)[1:,None];v=1-u
            if len(pts)==3:xy=pts[0]*v*v+pts[1]*2*u*v+pts[2]*u*u
            else:xy=pts[0]*v**3+pts[1]*3*u*v*v+pts[2]*3*u*u*v+pts[3]*u**3
            line.extend(xy)
        else:raise ValueError(verb)
    finish()
    return curves
def vector_rim(path,box,rough,reach):
    """Replace the raster distance near a bevel by its projected vector distance.

    The near map retains a consistent signed zero. This matters when a bright
    grazing reflection moves 40 or 50 pixels around one shoulder of a serif.
    Coordinates are texel centres throughout, including the sign test.
    """
    x,y,w,h=box
    loops=polygon(path,.008)
    cloud=np.vstack(loops)
    mn=cloud.min(0);mx=cloud.max(0)
    lines=[(p-mn)/(mx-mn)*[w,h]+[x-.5,y-.5] for p in loops]
    rows,cols=rough.shape
    sample=np.arange(max(rows,cols),dtype='f')
    near=np.full(rough.shape,(reach+1.)**2,dtype='f')
    transitions=np.zeros(rough.shape,dtype='uint8')
    for loop in lines:
        for (x,y),(u,v) in zip(loop,np.roll(loop,-1,axis=0)):
            dx=u-x;dy=v-y
            norm=dx*dx+dy*dy
            if norm<1e-10:continue
            if abs(dy)>1e-10:
                a=max(0,ceil(min(y,v)));b=min(rows,ceil(max(y,v)))
                if a<b:
                    index=np.arange(a,b)
                    start=np.floor(x+(index-y)*(dx/dy)+1.).astype(int)
                    valid=start<cols
                    transitions[index[valid],np.maximum(0,start[valid])]^=1
            r0=max(0,ceil(min(y,v)-reach));r1=min(rows,ceil(max(y,v)+reach))
            c0=max(0,ceil(min(x,u)-reach));c1=min(cols,ceil(max(x,u)+reach))
            if r0>=r1 or c0>=c1:continue
            qx=sample[None,c0:c1]-np.float32(x)
            qy=sample[r0:r1,None]-np.float32(y)
            z=(qx*np.float32(dx)+qy*np.float32(dy))*np.float32(1./norm)
            np.clip(z,0.,1.,out=z)
            sx=qx-np.float32(dx)*z;sy=qy-np.float32(dy)*z
            target=near[r0:r1,c0:c1]
            np.minimum(target,sx*sx+sy*sy,out=target)
    inside=np.bitwise_xor.accumulate(transitions,axis=1)
    np.sqrt(near,out=near)
    confidence=np.clip((np.float32(reach)-near)/max(1.,.28*reach),0.,1.)
    near[inside==0]*=-1.
    return rough+(near-rough)*confidence
def solid(path,w,h,d):
    loops=polygon(path)
    if not loops:raise ValueError('Empty glyph')
    allpts=np.vstack(loops)
    mn=allpts.min(0);mx=allpts.max(0)
    loops=[(p-mn)/(mx-mn)*[w,-h]+[-w/2,h] for p in loops]
    edges=np.vstack([np.column_stack((p,np.roll(p,-1,axis=0))) for p in loops])
    # Intersect open bands (excluding vertices) with every edge. Resolve
    # counters by pairing alternate crossings and keeping complete trapezoids.
    ys=np.unique(edges[:,1])
    flat=[]
    for a,b in zip(ys,ys[1:]):
        if b-a<1e-7:continue
        y=(a+b)*.5
        x1,y1,x2,y2=edges[(edges[:,1]>y)!=(edges[:,3]>y)].T
        u=(x2-x1)/(y2-y1)
        lo=x1+u*(a-y1);hi=x1+u*(b-y1)
        seq=np.argsort(lo+hi)
        for i,j in seq.reshape(-1,2):
            flat.extend([(lo[i],a),(lo[j],a),(hi[j],b),(lo[i],a),(hi[j],b),(hi[i],b)])
    faces=[]
    for z,sign in ((0,-1),(d,1)):
        pts=np.array(flat,'f');aux=np.tile(V(z,0,0,sign),(len(pts),1))
        faces.append(np.column_stack((pts,aux)))
    for loop in loops:
        p=loop
        q=np.roll(loop,-1,axis=0)
        edges=unit(q-p)
        norms=edges[:,::-1]*[1,-1]
        # Check which side is outside with a small local probe.
        idx=np.argmax(np.linalg.norm(q-p,axis=-1))
        mid=.5*(p[idx]+q[idx])+norms[idx]*.00011
        test=(mid+[w/2,-h])/[w,-h]*(mx-mn)+mn
        if path.contains(*test):norms*=-1
        nextn=np.roll(norms,-1,axis=0)
        prev=np.roll(norms,1,axis=0)
        blend=lambda near:np.where((norms*near).sum(axis=1,keepdims=True)>.81,unit(norms+near),norms)
        pn,qn=blend(prev),blend(nextn)
        for pts,z,norm in ((p,0,pn),(q,0,qn),(q,d,qn),(p,0,pn),(q,d,qn),(p,d,pn)):
            faces.append(np.column_stack((pts,np.full(len(p),z),norm,np.zeros(len(p)))))
    caps=faces[:2]
    skirts=np.vstack([np.stack(faces[k:k+6],axis=1).reshape(-1,6) for k in range(2,len(faces),6)])
    return np.vstack((*caps,skirts)).astype('f')
def bevel_map(ctx,path,w,h):
    # Store a millimetre-scale signed distance and normal for the cap rim.
    scale=868.
    padding=6
    cols=round(w*scale)+2*padding
    rows=round(h*scale)+2*padding
    img=sk.Surface(cols,rows)
    c=img.getCanvas()
    c.clear(color(0))
    fit(c,path,padding,padding,cols-2*padding,rows-2*padding,W)
    ink=(pixels(img)[:,:,0]>128).astype('uint8')
    dist=cv.distanceTransform(ink,cv.DIST_L2,5)-cv.distanceTransform(1-ink,cv.DIST_L2,5)
    dist=vector_rim(path,(padding,padding,cols-2*padding,rows-2*padding),dist,13)
    dist=cv.GaussianBlur(dist,(5,5),.67)
    dy,dx=np.gradient(dist)
    data=np.clip(np.stack((128+dist*5.,128-120.*dx,128+120.*dy),axis=-1),0,255).astype('uint8')
    tex=ctx.texture((cols,rows),3,data)
    tex.repeat_x=False;tex.repeat_y=False
    tex.build_mipmaps()
    return tex,(w,h),(padding/cols,padding/rows)
class Works:
    def __init__(self,valley):
        self.valley=valley
        self.ctx=ctx=valley.ctx
        self.shader=p=program(ctx,'glyph.vert','glyph.frag')
        self.shadow=d=program(ctx,'glyph.vert','shadow.frag')
        self.sun=unit(V(*SUNV))
        self.ux=unit(np.cross(self.sun,V(0,0,1)))
        self.uy=unit(np.cross(self.ux,self.sun))
        self.items={}
        self.depth=ctx.depth_texture((1024,1024))
        self.depth.compare_func=''
        self.depth.filter=(gl.NEAREST,gl.NEAREST)
        self.depth.repeat_x=False;self.depth.repeat_y=False
        self.light_view=ctx.framebuffer(depth_attachment=self.depth)
    def geometry(self,name):
        if name in self.items:return self.items[name]
        title,k,w,h,d=name
        path=arch() if k=='Arch' else shape(title,k,-.005)[0]
        if w is None:w=text_width(title,h,k,-.005)
        v=solid(path,w,h,d)
        buff=self.ctx.buffer(v)
        arr=self.ctx.vertex_array(self.shader,[(buff,'3f 3f','vertex','normal')])
        dep=self.ctx.vertex_array(self.shadow,[(buff,'3f 12x','vertex')])
        self.items[name]=(arr,dep,*bevel_map(self.ctx,path,w,h))
        return self.items[name]
    def keep(self,cam,forms,center=(0.,1.,9.5),scale=2.7,clock=0.):
        self.forms=forms
        self.shared=dict(**cam,passId=1,shade_origin=center,shade_scale=scale,
                         sunshine=tuple(self.sun),hAxis=tuple(self.ux),vAxis=tuple(self.uy),
                         sun_vector=SUNV,stone=6,portal=7,shadeMap=8,edgeMap=5,clock=clock,castGlyphs=1. if forms else 0.)
        ctx=self.ctx
        self.light_view.use()
        self.light_view.clear(depth=1.)
        if forms:
            ctx.enable_only(gl.DEPTH_TEST)
            send(self.shadow,self.shared)
            for form in forms:
                send(self.shadow,form)
                self.geometry(form['name'])[1].render()
        self.shared['passId']=0
        self.depth.use(8)
        send(self.valley.p,self.shared)
    def render(self,fb):
        if not self.forms:return
        fb.use()
        self.ctx.enable_only(gl.DEPTH_TEST)
        send(self.shader,self.shared)
        for form in self.forms:
            send(self.shader,form)
            g,_,tex,extent,pad=self.geometry(form['name'])
            send(self.shader,dict(extent=extent,pad=pad))
            tex.use(5)
            g.render()
        self.ctx.enable_only(gl.NOTHING)
def piece(title,k,w,h,d,x,y,z,yaw=0.,pitch=0.,roll=0.,scale=1.,stone_tone=0.):
    rot=mat(pitch,yaw,roll)
    return dict(name=(title,k,w,h,d),origin=(x,y,z),localX=tuple(rot[:,0]),localY=tuple(rot[:,1]),localZ=tuple(rot[:,2]),
                magnify=scale,stone_tone=stone_tone)
def arcade(words=0):
    a=piece('A','Arch',.946,1.61,.39,-.725,-.014,9.96,-8.)
    r=piece('river','Italic',1.265,.618,.13,.674,-.009,9.51,-12.)
    return [a,r] if words else [a]
if __name__=='__main__':
    s=Check(640);g=Works(s.valley)
    tiles=[]
    for i,(z,x,y,fov) in enumerate([(7.28,.63,.24,72),(7.4,.65,.53,74),(7.52,.62,.45,76),(7.64,.52,.35,77.5),(7.76,.46,.40,81),(7.84,.46,.54,86)]):
        guard.budget(PROJECT)
        cam=camera(V(x,y,z),V(-.018,.697,9.72),fov,-1.5)
        g.keep(cam,arcade(1))
        s.valley.draw(s.fb,cam)
        g.render(s.fb)
        q=np.frombuffer(s.fb.read(components=3,alignment=1),np.uint8).reshape((s.h,s.w,3))[::-1].copy()
        tiles.append(q)
    encode(S/'arch.jpg',np.vstack([np.hstack(tiles[k:k+2]) for k in range(0,len(tiles),2)]))
