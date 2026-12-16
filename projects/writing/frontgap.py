"""Optical clearance between neighboring front contours during the reading holds."""
from movie import *
from receipt import save
from scipy.spatial import cKDTree

def dense(edge,step=.0016):
    ab=np.diff(edge,axis=0)
    n=np.maximum(1,np.ceil(np.linalg.norm(ab,axis=1)/step).astype('i4'))
    idx=np.repeat(np.arange(len(ab)),n)
    fraction=(np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n))/n[idx]
    return edge[idx]+ab[idx]*fraction[:,None]

@lru_cache(None)
def letters(word,k,ls):
    face,mode,units=g.face(k)
    buf=g.hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    g.hb.shape(face,buf,{'kern':True,'liga':True})
    glyphs=mode.getPaths([t.codepoint for t in buf.glyph_infos])
    w,rings=outline(word,k,ls)
    i=0
    body=[]
    for n,(path,label) in enumerate(zip(glyphs,buf.glyph_infos)):
        if path is None:continue
        count=sum(verb==sk.Path.Verb.kClose_Verb for verb,_ in path)
        if count:
            pts=np.concatenate([dense(q)for q in rings[i:i+count]])
            body.append((word[label.cluster],pts+[4./512.,.302]))
            i+=count
    assert len(rings)==i
    return ceil((w*512.+8.))/512.,body

def measure(word,k,ls,em,view):
    w,text=letters(word,k,ls)
    def orient(q):
        plane=np.zeros((len(q),3))
        plane[:,:2]=(q-[w*.5,0.])*em
        u=plane@view['spin'].T+view['move']-view['eye']
        return [960.,540.]+view['lens']*u[:,:2]/(view['lens']-u[:,2:])
    pieces=[(letter,orient(p))for letter,p in text]
    result=[]
    for j,((ch,a),(tail,b))in enumerate(zip(pieces,pieces[1:])):
        near,ix=cKDTree(a).query(b)
        point=int(near.argmin())
        center=.5*(a[ix[point]]+b[point])
        result.append(dict(j=j,pair=ch+tail,gap=float(near[point]),center=center.tolist()))
    return result

def title(f):
    state=viewtime(f/60.-17.25)
    k=state['k']
    view=state['view']
    u=state['u0']; push=state['force']
    l,_,_,_,width,_=Entries[k]
    change=raised_ink(k,u,push)
    if change:view=dict(view,spin=change[0]@view['spin'])
    word=HEADS[k]
    actor=letters(word,'Semibold',HEAD_LS)[0]
    h=min([426.,462.,360.][k],1410/actor)
    h*=1.+.054*pulse(u,.074,.27)-.041*ramp(u,.20,1.6)
    return measure(word,'Semibold',HEAD_LS,mix(state['em']*width/actor,h,push),view)

def horizontal(word,k,ls,em):
    return measure(word,k,ls,em,align((0.,0.),(.0,.0),g.mat()))

def inspect():
    chart={}
    groups=[('Friday',range(1081,1194,9)),('5 PM',range(1256,1320,6)),('Studio B',range(1394,1506,8))]
    for label,frames in groups:
        rows=[title(f) for f in frames]
        record=[]
        for i,col in enumerate(zip(*rows)):
            j=np.argmin([r['gap']for r in col])
            lowest=col[j]
            record.append(dict(**lowest,frame=frames[j]))
        chart[label]=record
    for label,k,ls,em in [('Okay, so','Semibold',-.023,326.),('back','Semibold',-.033,541.),
                          ('forth,',Body,Tracking,552.),('Right','Semibold',-.028,275.),
                          ('point.','Semibold',-.028,360.),('Writing','Semibold',-.034,215.),('Tools','Semibold',-.034,215.),
                          ('Apple Intelligence','Semibold',-.023,103.)]:
        chart[label]=horizontal(label,k,ls,em)
    save(V/'optical.json',dict(method='Projected face outlines under the actual title camera, sampled along each curve. Static type measured in the plane of the page.',gaps=chart))
    for label,rows in chart.items():
        print(label,' '.join(f"{r['pair']} {r['gap']:.1f}"for r in rows),flush=True)
if __name__=='__main__':inspect()

