from studio import *
@lru_cache(None)
def outline(word,k='Semibold',ls=HEAD_LS):
    path,w,m=labelshape(word,k,ls)
    curves=[]
    line=[]
    for verb,p in path:
        coords=np.array([list(x)for x in p])/m
        if verb==sk.Path.Verb.kMove_Verb:
            line=[coords[0]]
        elif verb==sk.Path.Verb.kLine_Verb:
            n=max(1,int(np.linalg.norm(coords[1]-coords[0])*28.))
            line.extend(np.linspace(coords[0],coords[1],n+1)[1:])
        elif verb in (sk.Path.Verb.kQuad_Verb,sk.Path.Verb.kCubic_Verb):
            count=14
            q=np.linspace(0,1,count+1)[1:,None]
            a,b,c=coords[:3]
            if len(coords)==3:line.extend((1-q)**2*a+2*q*(1-q)*b+q**2*c)
            else:line.extend((1-q)**3*a+3*q*(1-q)**2*b+3*q*q*(1-q)*c+q**3*coords[3])
        elif verb==sk.Path.Verb.kClose_Verb:
            if len(line)>1:
                if np.linalg.norm(line[0]-line[-1])>1e-6:line.append(line[0])
                curves.append(np.array(line))
            line=[]
    return w,curves
def side(word,depth=16,k='Semibold',ls=HEAD_LS):
    w,curves=outline(word,k,ls)
    positions=[]
    indices=[]
    offset=0
    for ring in curves:
        # Each span has two limits at a real corner. Curve tangents are
        # shared across spans, the stem terminals stay perfectly flat.
        a,b=ring[:-1],ring[1:]
        t=b-a
        mask=np.linalg.norm(t,axis=1)>1.e-7
        a,b,t=a[mask],b[mask],t[mask]
        unit=t/np.linalg.norm(t,axis=1)[:,None]
        prev=np.roll(unit,1,axis=0)
        nex=np.roll(unit,-1,axis=0)
        start=np.where((prev*unit).sum(axis=1)[:,None]>.982,(prev+unit)*.5,unit)
        end=np.where((nex*unit).sum(axis=1)[:,None]>.982,(nex+unit)*.5,unit)
        n=len(a)
        pts=np.empty((n,2,depth+1,5),'f4')
        pts[:,:,:,:2]=np.stack((a,b),1)[:,:,None,:]+np.array([4/512.,.302])
        pts[:,:,:,2]=np.linspace(0,1,depth+1)
        pts[:,:,:,3:]=np.stack((start,end),1)[:,:,None,:]
        positions.append(pts.reshape(-1,5))
        x=np.arange(n*2*(depth+1)).reshape(n,2,depth+1)[:,0,:-1].ravel()+offset
        indices.append(np.c_[x,x+depth+1,x+1,x+1,x+depth+1,x+depth+2].ravel())
        offset+=n*2*(depth+1)
    return np.concatenate(positions),np.concatenate(indices).astype('i4')
def bevel_resources(self):
    for i,word in enumerate(DETAILS):
        v,j=side(HEADS[i])
        self.compile(f'press{i}','press.glsl',vertex='press.vert',
                     buffers=[(self.gl.buffer(v),'3f 2f','inkPos','tangent')],index_buffer=self.gl.buffer(j))

