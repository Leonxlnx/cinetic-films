"""Read the actual edge vertices back from GL to measure the title's free space."""
from brace5 import *
def measure(cm,option):
    vert,_,_=compile_parts(*option)
    g=cm.gl
    program=g.program(vertex_shader=cm.common+'\n'+vert,varyings=['place'])
    pts=np.column_stack([np.linspace(0.,1.,113),np.ones(113)]).astype('f4')
    geo=g.buffer(pts)
    v=g.vertex_array(program,[(geo,'2f','grid')])
    dst=g.buffer(reserve=4*len(pts)*3*4)
    cm.output.use()
    ui=cm.ui
    _,b,_=ui.press.layout('display',ONE,-.023)
    span=(b[2]-b[0])*74./(b[3]-b[1])
    rows=[]
    for f in np.arange(722.,816.,.5):
        view=framing_text(f)
        k=1.-ease(f,802.,832.,2.08)
        turn=align(f,698.,831.,-1.34,1.39)
        bind(program,dict(printView=view,tension=(k,turn,.0,-1.42),treatment=(.875,.719,.74,.0)))
        v.transform(dst,gl.POINTS,vertices=len(pts),instances=4)
        buf=np.frombuffer(dst.read(),dtype='f4').reshape(4,len(pts),3)
        xy=buf[:,:,:2]/(1.-buf[:,:,2:3]*.00051)
        assert np.isfinite(xy).all() and xy[...,0].max()>960. and xy[...,0].min()<-960.
        lim=.5*span+21.
        offset=48.*(1.-snap(f,718.,736.))-12.*smooth(f,807.,817.)
        def clearance(p,j):
            x=xy[p,:,0]
            y=xy[p,:,1]
            return float((j*y[np.abs(x-offset)<lim]).min()-37.)
        rows.append((float(f),clearance(2,-1.),clearance(3,1.)))
    assert g.error=='GL_NO_ERROR'
    for obj in (v,geo,dst,program):obj.release()
    selected=[r for r in rows if 726.<=r[0]<=808.]
    answer=dict(width=option[0],measure=span,n=len(rows),top=min(selected,key=lambda p:p[1]),
                bottom=min(selected,key=lambda p:p[2]),fadeout=min(rows,key=lambda p:min(p[1:]),default=None),
                readings=rows[::8])
    print(answer['width'],round(span,1),answer['top'],answer['bottom'],answer['fadeout'])
    return answer
if __name__=='__main__':
    cm=Camera(FORMATS['preview'])
    options=[(24,.71,.63,.498),(35,.917,.94,.368),(42,.94,1.18,.299),(61.,1.,1.,.254)]
    data=[measure(cm,v)for v in options]
    save(SEE/'edge-freespace.json',data)
    cm.finish()
