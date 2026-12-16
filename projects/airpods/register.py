"""Silhouette match at f430–431. The model stays rigid throughout.

Evaluate the projected contour of the lower stem and the original Control
Center volume capsule along the same 2D rays. The far end of each silhouette
is outside the frame. Only the rays crossing the visible area enter the fit.
"""
from core import *
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
import json

ARC=np.linspace(-126,151,87)*np.pi/180.
AXIS=np.column_stack([np.sin(ARC),np.cos(ARC)])
ORIGIN=np.array([-67.,-272.])
REFERENCE=(.0,.0,18.,-12.,9.,1.)
RATIO=.665/(205.*.0125)

def project_points(model,h,d):
    v=model[:,:2]*1080./h*d/(d-model[:,2:])
    v[:,1]*=-1.
    return v
def supports(poly):
    planes=ConvexHull(poly).equations
    normals=planes[:,:2]
    reach=-planes[:,2]-normals@ORIGIN
    alignment=normals@AXIS.T
    result=reach[:,None]/np.maximum(.00001,alignment)
    assert np.min(result)>.0
    return np.min(result,axis=0)

def target_points():
    a=np.asarray(Image.open(resource('ios-panel.png')).convert('RGBA'))[:,:,:3]
    left=150;top=750
    y,x=np.nonzero(np.min(a[top:932,left:490],axis=2)>175)
    x=x+left+.5;y=y+top+.5
    # Continue the straight sides above the cropped white area so the
    # measured contour ignores the fill level and the top of the frame.
    x=np.r_[x,218.5,421.5];y=np.r_[y,492.,492.]
    raw=np.column_stack([(x-320.)*.0125,(977.-y)*.0125,x*.0])
    p=raw@R(18.,-12.,9.)[:3,:3].T
    return project_points(p,8.4,14.)
def stem_points():
    with np.load(ASSETS/'airpods.npz') as data:
        a=data['part1']
        p=a[a[:,1]<2.12,:3].astype(float)
    p-=np.array([1.867,1.064,-.107])
    p=p[ConvexHull(p).vertices]
    return p

def predict(p,params):
    x,y,a,b,c,k=params
    q=p@R(a,b,c)[:3,:3].T
    z=R(18.,-12.,9.)[:3,:3]@np.array([0,(977.-924.)*.0125*RATIO,0])
    q+=z+[x,y,.0]
    return project_points(q,8.4*RATIO*k,14.*RATIO)
def optimize():
    target=supports(target_points())+.61
    p=stem_points()
    weights=np.where(target*AXIS[:,1]+ORIGIN[1]<-518.,.16,1.)
    def residual(v):
        delta=supports(predict(p,v))-target
        # The angle of the real R and the legibility of its label are part
        # of the composition. Penalize solutions with a radical angle change.
        x,y,a,b,c,k=v
        return np.r_[weights*delta,[x*63.,y*53.,(a-18.)*2.7,(b+12.)*1.6,(c-9.)*4.5,(k-1.)*210.]]
    def summary(params):
        diff=supports(predict(p,params))-target
        v=diff[weights>.5]
        return dict(solution=np.asarray(params).round(8).tolist(),projected_rms_px=round(float(np.sqrt(np.mean(v**2))),4),
                    median_abs_px=round(float(np.median(abs(v))),4),peak_abs_px=round(float(np.max(abs(v))),4),
                    center_rays_px=diff[30:44].round(1).tolist())
    output=[summary(REFERENCE)]
    for initial in [(0,0,18,-12,9,1),(.01,.0,27,-4,10,1.03)]:
        budget(HERE)
        fit=least_squares(residual,initial,bounds=([-.07,-.09,4.,-25.,3.,.91],[.07,.08,34.,4.,17.,1.12]),
                          x_scale=np.array([.03,.03,10.,15.,7.,.07]),diff_step=.0001,max_nfev=28)
        output.append(summary(fit.x))
    print(len(p),json.dumps(output,indent=2),flush=True)
    folder=HERE/'street-g';folder.mkdir(exist_ok=True,parents=True)
    (folder/'projection.json').write_text(json.dumps(output,indent=2),'utf8')
if __name__=='__main__':optimize()
