from points import *
import mac as M
UI=(6.0,17.25)
MENU=10.5
KEYS=15.
FINAL=(30.5,35.)
BANNER=15.533333
WIDTHS=tuple(g.width(row,102.,Body,Tracking)for row in Lines)
TIPS=[np.array([M.X+g.width(line[:j],M.FONT,Body,Tracking)for j in range(len(line)+1)])for line in Lines]
def knot(keys,t):
    v=np.asarray(keys)
    i=np.searchsorted(v[:,0],t,side='right')
    if i==0:return v[0,1:].copy()
    if i==len(keys):return v[-1,1:].copy()
    a,b=v[i-1:i+1]
    return mix(a[1:],b[1:],ramp(t,a[0],b[0]))
def controls(t):
    x,y=M.HOVER_X,M.HOVER_Y
    start=M.X+g.width(Lines[-1],M.FONT,Body,Tracking)
    text_y=M.Y+M.LH*6.
    keyX,keyY=M.BUTTON_X+44.,M.BUTTON_Y+.23
    curs=np.array([start,text_y],float)
    if t<7.5:
        r=ease(t,6.,7.174,1.88)
        curs+=np.array([168.,87.])*(1.-r)+[6.*sin(pi*r),-37.*sin(pi*r)]
    if 7.5<=t<=8.933:
        r=ease(t,7.535,8.906,1.66)
        curs=mix(curs,np.array([M.X-.34,M.Y+.211]),r)+[16.*sin(pi*r),-9.*sin(pi*r)]
    if 8.933<t<=10.5:
        r=ease(t,9.164,10.05,1.86)
        curs=mix(np.array([M.X-.34,M.Y+.211]),np.array([x-1.11,y+.08]),r)+[1.6*sin(pi*r),-6.57*sin(pi*r)]
    if t>10.5:
        r=ease(t,11.154,13.286,1.89)
        curs=mix(np.array([x-1.11,y+.08]),np.array([keyX,keyY]),r)+[5.5*sin(pi*r),14.6*sin(pi*r)]
        curs+=np.array([-3.37,1.1])*ramp(t,13.695,14.803)
    arrow=ramp(t,9.357,9.421)
    visible=ramp(t,6.21,6.74)*(1.-ramp(t,15.029,15.227))
    reveal=ramp(t,8.881,9.16)*(1.-ramp(t,10.505,10.608))
    pop=ease(t,10.488,10.675,1.71)
    hover=ramp(t,12.218,12.414)
    grip=pulse(t,10.523,.069)+pulse(t,15.021,.067)
    row=min(6,max(0,round(float(curs[1]-M.Y)/M.LH)))
    if t<7.5:row=7
    if t>8.906:row=0
    # Snap the selection edge to glyph boundaries, as a text view does.
    tips=TIPS[min(row,6)]
    point=tips[np.argmin(abs(tips-curs[0]))]
    if t>=8.905:point=M.X
    return dict(cursor=curs,pointer=(arrow,visible,grip),hover=(reveal,pop,hover),
                selection=(float(row),float(point),float(start),ramp(t,10.5,10.6)))
def lens(t):
    # x, y, magnification and roll. The pointer travels independently.
    base=np.array([M.W*.5,M.H*.5,2.25,0.])
    movements=[
    (6.353,7.445,(240.,241.,2.587,-.06)),
    (7.844,9.231,(144.,137.,4.369,1.7)),
    (8.912,10.095,(42.,119.,9.13,-1.45)),
    (10.487,11.238,(M.POP_X+101.,M.Y,3.407,.43)),
    (11.797,13.362,(M.POP_X+97.,M.POP_Y+165.3,7.793,-1.33)),
    (13.172,14.966,(M.POP_X+64.,M.POP_Y+184.66,11.296,.0)),
    (15.064,BANNER,(M.POP_X+22.94,M.POP_Y+184.76,58.,0.))]
    prior=base.copy()
    for a,b,target in movements:
        f=ease(t,a,b,1.8)
        prior+=f*(np.array(target)-base)
        base=np.array(target)
    prior[2]*=1.-.016*pulse(t,MENU,.059)-.019*pulse(t,KEYS,.051)
    prior[3]=radians(prior[3])
    return prior
class Operating(Resolve):
    def note_load(self):
        if 'notes'in self.programs:return
        with M.textures() as cache:
            for k in cache.files:self.texture('ui-'+k,cache[k],2)
        self.compile('notes','notes.glsl',['doc','menu','badge','arrow','beam','read'])
    def app(self,t,view=None,final=False,expose=1.,word=None):
        self.note_load()
        camera=lens(t) if view is None else view
        bindings=['ui-'+s for s in (('result'if final else'doc'),'menu','button','arrow','beam','read')]
        if word is not None:bindings[-1]=word
        self.gl.disable(gl.BLEND|gl.DEPTH_TEST)
        self.draw('notes',self.ms,bindings,at=float(t),cam=camera,outputMode=int(final),carryWord=int(word is not None),
                  consume=float(expose),widths=WIDTHS,**controls(t))
        return self.finish()
    def frame(self,t):return self.app(t)
if __name__=='__main__':
    opt=args()
    check(Operating(opt.width,opt.look),opt)

