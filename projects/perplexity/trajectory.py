"""Numerical audit of the registered joins. No images or movies."""
from machine import *
import study,computer,opening,answer,wetprint,spray,finale,return_to_subject
from frame import *
from fontTools.ttLib import TTFont
def lengths():
    feature=TTFont('assets/hankengrotesk.ttf',lazy=True)
    links=[z.FeatureTag for z in feature['GSUB'].table.FeatureList.FeatureRecord]
    print('font numeric supports tnum', 'tnum' in links, [round(width(str(i),36.,453),3) for i in range(10)])
    traces=[]
    for f in range(1588,1805):
        d=study.thickness(f)
        step=abs(study.thickness(f+1)-d)
        labels=width('%d nm'%round(d),36.,453)
        traces.append((step,f,labels))
    print('control speed',max(traces),'width limits',min(t[2] for t in traces),max(t[2] for t in traces))
def d(p,q):return hypot(p[0]-q[0],p[1]-q[1])
def pathpoint(f,point):
    cam=study.camera(f)
    ray=study.solve(study.thickness(f),cam.mag)
    return cam.point(getattr(ray,point))
def grade():
    # Tight point-to-beam distances of the last phrase. A live mask
    # clips letters while arriving. It should leave all stems clear at rest.
    stats=[]
    for f in range(1719,1862):
        lens=study.camera(f)
        ray=study.solve(study.thickness(f),lens.mag)
        bb=ink_bounds(study.FULL,study.PSIZE,study.PWT,study.PLS)
        baseline=study.P_Y+study.PSIZE*.342
        left=960.-.5*study.FW+bb[0]
        right=960.-.5*study.FW+bb[2]
        low=baseline+bb[3]
        a,b=study.limits(lens,ray,low,pad=0.)
        stats.append((min(left-a,b-right),f,left-a,b-right))
    print('minimum settled ray gap',min(stats))
    x0=384.; y=975.
    inter=[]
    for f in range(1524,1862):
        lens=study.camera(f)
        ray=study.solve(study.thickness(f),lens.mag)
        x=lens.intercept(ray.b,ray.through,y-19.)
        length=(width('Film thickness',36.,446,-.005)+373.+width('680 nm',36.,453)+83.)*.976
        inter.append((x-(744.+.5*length),f))
    print('transmission gap to text',min(inter))
def aperture():
    safety=[]
    for f in np.arange(129.,169.01,.25):
        cfg=opening.shell_props(f)
        wave=opening.aperture_pts(f)
        r=cfg['radius']
        center=cfg['center']
        sx=1.+cfg['squeeze'];sy=1.-1.8*cfg['squeeze']
        dist=min(hypot((x-center[0])/sx,(y-center[1])/sy) for x,y in wave)-r
        safety.append((dist,f))
    print('smallest crop clearance',min(safety))
    print('first and last crest',computer.sphere_pose(1185)['center'],pathpoint(1186,'a'))
    print('contact cut jump',pathpoint(1386,'b'),pathpoint(1387,'b'),d(pathpoint(1386,'b'),pathpoint(1387,'b')))
    print('delay',study.solve().delay,'index ticks',study.SPEED,'arrival times',study.FIRST,
          study.FIRST+study.NW*study.solve().leg1/study.SPEED,
          study.FIRST+study.solve().delay/study.SPEED)
    for f in (643,657,670,677,698,707,711,717,727,746,798,806):
        state=wetprint.wet_params(f,wetprint.composition(f))
        print(f,'dimensions %.1f × %.1f, dark growth %.2f'%(state['radius']*2,state['control'][0]*2,max(0.,state['control'][3])*1310.))
if __name__=="__main__":
    lengths()
    grade()
    aperture()
