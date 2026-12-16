"""Close-camera proof of the physical ticket in two print treatments."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
DESK=(D/'desk.py').read_text('utf8')
EXIT=(D/'signoff.py').read_text('utf8')
new=DESK.replace("""    for yy in [29+i*16 for i in range(13)]:
        disk(c,234,yy,2.5,INK,.25)""","""    # A row of punched holes, with entry notches and a slight compressed rim.
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(7,7,762,236))
    blade=sk.Paint(AntiAlias=True,BlendMode=sk.BlendMode.kClear)
    for yy in [7,236]+[29+i*16 for i in range(13)]:
        r=6.1 if yy in (7,236) else 2.85
        disk(c,233.78,yy-.57,r+.4,INK,.21)
        disk(c,234.12,yy+.56,r+.19,W,.54)
        c.drawCircle(234,yy,r,blade)
    c.restore()""")
frayed="""@lru_cache(None)
def cut_edge():
    # One shared, asymmetric tear along the pressed seam.
    noise=np.random.RandomState(8197)
    strands=noise.normal(0.,.44,123)
    strands[::5]+=noise.uniform(-1.08,1.08,25)
    return strands.astype('f4')

"""
stub=EXIT.replace('def ticket(s,b):',frayed+'def ticket(s,b):').replace('tab_art,scale=1.56','tab_art,scale=2.14').replace('    angle=4.7','    edge=cut_edge()*ramp(b,74.77,74.93)\n    angle=4.7').replace("""            uv=grid_uv(1,1).copy()
            uv[:,:,0]*=234./770.
            p=v([[-117.,-121.5,0.],[117.,-121.5,0.]],[[-117.,121.5,0.],[117.,121.5,0.]])""","""            uv=grid_uv(1,122).copy()
            X=234.*uv[:,:,0]-117.
            X[:,1]+=edge
            p=np.stack((X,243.*uv[:,:,1]-121.5,np.zeros_like(X)),axis=-1)
            uv[:,:,0]=(X+117.)/770.""").replace("""        uv=grid_uv(22,4).copy()
        X=117.+536.*uv[:,:,0]""","""        uv=grid_uv(22,122).copy()
        uv[:,0,0]=edge/536.
        X=117.+536.*uv[:,:,0]""")
stub=stub.replace('        q=np.stack((X,Y,Z),axis=-1)','''        uv[:,0,0]=(234.+edge)/770.
        q=np.stack((X,Y,Z),axis=-1)''')
assert new!=DESK and 'uv[:,0,0]=edge/536.' in stub and 'X[:,1]+=edge' in stub
if '--candidate' in sys.argv:
    (D/'cache/diecut_desk.py').write_text(new,'utf8')
    (D/'cache/diecut_exit.py').write_text(stub,'utf8')
    print('Wrote candidates only.')
    sys.exit(0)
from cut import *
import desk,signoff
def module(string,scope):
    ns={}
    exec(compile(string,'probe','exec'),ns)
    ns.update(scope)
    return ns
print_b=module(new,{})
press_a=vars(signoff)
press_b=module(stub,{'rush':print_b['rush']})
s=Press(704)
rows=[]
for n in [2574,2577,2579,2584]:
    b=beat(n/60.)
    row=[]
    for i,ns in enumerate((press_a,press_b)):
        guard.budget(D)
        s.start()
        p0=125 if n<=2584 else 104
        y0=95-(n-2574)*11.8 if n<2584 else 0.-(n-2584)*8.
        s.cam(p0,y0,0.,704.,focus=0.,aperture=.13,sun=(.25,.36),focal=4.85,coverage=3.)
        s.card(None,0.,0.,-66.,4000.,3000.,color=PULP)
        ns['ticket'](s,b)
        s.expose()
        im=s.read()[:,:,::-1].copy()
        # Comparing the same centre crop at native art scale.
        patch=im[34:360,80:530].copy()
        row.append(cv.copyMakeBorder(patch,2,2,2,2,cv.BORDER_CONSTANT,value=(32,32,32)))
        s.registry.pop('closing-ticket').dispose()
    rows.append(np.hstack(row))
s.release()
cv.imwrite(str(D/'prev/tear-print3.png'),np.vstack(rows))
