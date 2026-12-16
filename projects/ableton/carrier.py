"""A small lens pull through the strokes of the forming mark.
One cluster is followed in world space until it reaches the fourth upright.
Coordinates are measured on the moving cloud, in drumhead radii.
"""
from clockwork import *
from iron import orbit
from finale import DEST_DIST,DEST_FOV

FOLLOW=(
    (89.000,-.0328,-.0953,.0899),
    (89.016,-.0315,-.0974,.0912),
    (89.095,-.0236,-.1012,.0922),
    (89.177,-.0134,-.1012,.0752),
    (89.260,-.0017,-.0999,.0465),
    (89.350,.0108,-.1077,.0359),
    (89.440,.0228,-.1202,.0471),
    (89.530,.0335,-.1320,.0553),
    (89.620,.0420,-.1422,.0622),
    (89.710,.0474,-.1499,.0682),
    (89.800,.0490,-.1545,.0716),
    (89.890,.0463,-.1554,.0724),
    (89.980,.0392,-.1525,.0698),
    (90.130,.0181,-.1424,.0671),
    (90.280,-.0110,-.1216,.0540),
    (90.440,-.0450,-.0938,.0321),
    (90.620,-.0779,-.0675,.0122),
)
def focus_point(b):
    h=FOLLOW
    if b<=h[0][0]:return h[0][1:]
    if b>=h[-1][0]:return h[-1][1:]
    i=next(i for i in range(len(h)-1) if b<h[i+1][0])
    l,a,d,r=h[max(0,i-1)],h[i],h[i+1],h[min(len(h)-1,i+2)]
    t=u(b,a[0],d[0])
    dt=d[0]-a[0]
    def cubic(j):
        dx=(d[j]-l[j])/(d[0]-l[0])
        dy=(r[j]-a[j])/(r[0]-a[0])
        return (a[j]+(d[j]-a[j])*t*t*(3.-2.*t)+dt*t*(1.-t)*(dx*(1.-t)-dy*t))
    return tuple(cubic(j) for j in (1,2,3))
def camera(b,power=.54,scale=.766):
    climb=smooth(b,89.41,91.56,1.67)
    turn=smooth(b,89.05,91.56,1.72)
    flight=(1.-soft(b,89.96,90.575))
    close=(1.-soft(b,89.77,90.40))
    p=focus_point(b)
    baseline=(.021*(1.-climb),-.115*(1.-climb),.047*(1.-climb))
    target=tuple(mix(x,y,power*flight) for x,y in zip(baseline,p))
    radius=.193*(DEST_DIST/.193)**climb*mix(1.,scale,close)
    cam=orbit(target,radius,-38.*(1.-turn),mix(10.,89.999,turn),
              mix(-12.,0.,climb),mix(52.,DEST_FOV,climb)-3.4*close,
              .019*(1.-turn)+.004*close)
    # The focus pull is independent of the framing. Let go of the grain
    # once it is too small to separate from the surrounding bar.
    projection=sum((q-x)*(x-y)/radius for q,x,y in zip(p,target,cam.pos))
    cam.focus=radius+projection*flight
    return cam
