"""Cinematic photo. Project Sonse's frame on a measured, rounded balloon and distant sky.
The camera travels forward along a ray through the crown. The far silhouette must remain
behind the textile. No retouch, generated background, added balloon, or paint-over.
"""
from optics import *
from dataclasses import dataclass

# Outer seams in source pixels (image 105), measured on the original at 4637 x 2759.
# The continuous envelope ends at 1457. The cradle and lines share one suspension plane.
PROFILE=np.array([
    (201,2363,2399),(203,2341,2421),(205,2319,2445),(208,2297,2465),
    (212,2274,2487),(216,2250,2510),(220,2231,2529),(230,2191,2569),
    (240,2164,2595),(260,2112,2644),(280,2073,2682),(300,2039,2714),
    (320,2012,2740),(340,1986,2763),(360,1963,2783),(380,1944,2801),
    (400,1927,2817),(420,1912,2831),(440,1898,2842),(460,1886,2853),
    (480,1875,2862),(500,1866,2871),(520,1858,2878),(540,1851,2885),
    (560,1846,2890),(580,1842,2893),(600,1839,2896),(620,1837,2897),
    (640,1835,2898),(660,1834,2897),(680,1834,2896),(700,1835,2893),
    (720,1837,2890),(740,1840,2886),(760,1844,2882),(780,1849,2877),
    (800,1854,2871),(820,1860,2865),(840,1867,2858),(860,1875,2850),
    (880,1883,2842),(900,1893,2833),(920,1903,2824),(940,1914,2813),
    (960,1926,2803),(980,1938,2791),(1000,1951,2779),(1020,1964,2766),
    (1040,1978,2752),(1060,1993,2739),(1080,2008,2725),(1100,2024,2710),
    (1120,2040,2695),(1140,2057,2680),(1160,2073,2665),(1180,2090,2649),
    (1200,2108,2633),(1220,2125,2617),(1240,2143,2601),(1260,2161,2585),
    (1280,2179,2569),(1300,2197,2554),(1320,2214,2539),(1340,2230,2524),
    (1360,2247,2510),(1380,2263,2496),(1400,2278,2484),(1420,2299,2472),
    (1440,2316,2461),(1453,2329,2453),(1459,2312,2467),
    (1467,2294,2469),(1474,2290,2478),(1482,2286,2481),(1496,2286,2488),
    (1546,2286,2489),(1558,2286,2489),(1562,2287,2488)
],dtype=np.float64)
W,H=4637.,2759.
BASE=1920/W
V=8.
F=4200. # focal length in source raster pixels
CENTER=np.array((W*.5,H*.5))

def triangulate(rows,cols):
    v=np.arange(rows*cols).reshape(rows,cols)
    j=v[:-1,:-1].ravel()
    return np.stack((j,j+1,j+cols,j+1,j+cols+1,j+cols),1).ravel().tolist()

@lru_cache(maxsize=3)
def canopy(steps=33):
    y,left,right=PROFILE.T
    # Round off the radial slope just inside the projected limb.
    t=np.linspace(-np.pi/2,np.pi/2,steps)
    center=(left+right)*.5
    radius=(right-left)*.5+5
    # The hanging basket widens below the mouth. Include the sunlit air between
    # these pieces in the near sheet so the old basket is always behind it.
    center=np.where(y>=1340,2382.,center)
    radius=np.where(y>=1340,153.,radius)
    u=center[:,None]+np.sin(t)*radius[:,None]
    v=np.repeat(y[:,None],steps,axis=1)
    uv=np.dstack((u,v))
    volume=np.cos(t)[None,:]*radius[:,None]
    volume*=np.clip((1468-v)/120,0,1)
    # Prevent a tiny fan fold at the zenith, where the outline meets its tangent.
    volume*=np.sqrt(np.clip((v-200)/73,0,1))
    volume*=np.clip((1-np.abs(np.sin(t)))[None,:]*32,0,1)**.45
    z=1-volume/F
    return uv,z,triangulate(len(y),steps)
@lru_cache(maxsize=1)
def horizon():
    xs=np.linspace(0,W,12)
    ys=np.array([0,202,401,619,790,923,1190,1380,1550,1650,1740,1820,1900,2070,2220,2340,2520,2660,H])
    uv=np.dstack(np.meshgrid(xs,ys))
    # Keep the morning sky far away and bring the dark ridge in front.
    depth=np.interp(ys,[0,1600,1810,1950,2180,2510,H],[100,100,95,52,29,13,9])
    z=np.repeat(depth[:,None],len(xs),axis=1)
    return uv,z,triangulate(len(ys),len(xs))
@dataclass(frozen=True)
class Track:
    distance:float
    x:float
    y:float
    zoom:float
    shift:float
    tilt:float
def motion_base(t):
    # Projective travel, followed by a small second correction as the camera centers the basket.
    return Track(.303*t,2338+72*t,270-30*t,1+.046*t,14*t-16*sin(t*pi),9*t)
def motion_orbit(t):
    # A gentle lateral arc through the center of the envelope. As the basket
    # reaches the cloud bank, allow a sunbeam to pass behind the suspension.
    d=.304*t
    pan=ease(t,.345,.875)
    aim=2375-118+358*pan
    zoom=1+.089*t
    compensator=(aim-2375)*BASE*d/(1-d)*zoom
    return Track(d,aim,270+9*t,zoom,compensator-19*sin(pi*t),18*t)
motion=motion_orbit
def projection(uv,z,cam):
    toward=np.array((cam.x,cam.y))
    # Unproject every measured source ray in a pinhole camera.
    xyz=(uv-CENTER)*z[...,None]/F
    camera=(toward-CENTER)*cam.distance/F
    # Translate the camera through the recovered volume and project once.
    v=(xyz-camera)*F/(z-cam.distance)[...,None]+CENTER
    p=(v-np.array((0,V)))*BASE
    return (p-np.array([960,200]))*cam.zoom+np.array((960+cam.shift,200+cam.tilt))
@lru_cache(maxsize=1)
def airborne():
    # Optical matte for the near rigging. Late in the move we see the dark ridge
    # through the real gaps between ropes. Set the key from the sunlit sky in 105.
    return sk.RuntimeEffect.MakeForShader(r"""
        uniform shader exposure;
        uniform float2 dims;
        uniform float limit;
        half4 main(float2 st) {
            half4 tex = exposure.eval(st);
            float2 uv = st * float2(4637.,2759.) / dims;
            float y = uv.y;
            float use = smoothstep(limit, limit+11., y);
            // Recover subpixel coverage from the measured sky and basket
            // rather than thresholding on blue, which leaves a bright rim.
            float value = dot(tex.rgb,float3(.22,.55,.23));
            float key = clamp((value-.195)/.745,0.,1.) * use;
            key *= smoothstep(1060.,1100.,y);
            key *= 1. - (1. - smoothstep(15.,27.,abs(uv.x-2379.))) *
                            (1. - smoothstep(13.,29.,abs(y-1380.)));
            float3 rgb=clamp(tex.rgb-float3(1.,.992,.966)*key,float3(0.),float3(1.-key));
            return half4(rgb,1.-key);
        }
    """)
def mesh(p,model,cam,image,stroke=False,front=False):
    uv,z,indices=model
    xy=projection(uv,z,cam)
    pts=list(map(tuple,xy.reshape(-1,2).tolist()))
    tex=list(map(tuple,(uv*np.array((image.width()/W,image.height()/H))).reshape(-1,2).tolist()))
    v=sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode,pts,tex,None,indices)
    shader=image.makeShader(samplingOptions=MIP)
    if front:
        b=sk.RuntimeShaderBuilder(airborne())
        b.setChild('exposure',shader)
        b.setUniform('dims',(float(image.width()),float(image.height())))
        # A near-sheet coordinate corresponding to the bottom of the original
        # suspension. Until it has cleared its own silhouette the sky stays opaque.
        limit=cam.y+(1559.-cam.y)*(1-cam.distance)/(1-cam.distance/100)
        b.setUniform('limit',float(limit))
        shader=b.makeShader()
    p.c.drawVertices(v,sk.Paint(Shader=shader,AntiAlias=True))
    if stroke:
        for i in range(0,len(xy),4):
            path=sk.Path().addPoly(list(map(tuple,xy[i].tolist())),False)
            p.c.drawPath(path,paint(0xebf3fd,.5,1.3))
def depth(p,t,im=None,guide=False):
    if im is None:im=original(105)
    q=motion(min(1,max(0,t)))
    mesh(p,horizon(),q,im)
    mesh(p,canopy(),q,im,guide,True)
def validate(path=None):
    # Project the backdrop's old silhouette and check the front shell fully occludes it.
    uv,z,_=canopy()
    worst=0
    bounds=[]
    for j in range(51):
        q=(path or motion)(j/50)
        back=projection(uv,np.ones_like(z)*100,q)
        front=projection(uv,z,q)
        outer=front[:,[0,-1]]
        left=np.interp(back[:,0,1],outer[:,0,1],outer[:,0,0])
        right=np.interp(back[:,-1,1],outer[:,-1,1],outer[:,-1,0])
        # Only the envelope, including its little strips of rigging.
        worst=max(worst,float(np.max(left-back[:,0,0])),float(np.max(back[:,-1,0]-right)))
        if j in [0,5,10,20,30,40,50]:
            bounds.append((j,front[...,0].min(),front[...,0].max(),front[...,1].min(),front[...,1].max()))
    print('Maximum projected underlap (before 5 source-pixel guard)',round(worst,2),'px')
    print('Envelope extrema in the film plane', np.round(bounds,2))
    return worst
if __name__=='__main__':
    validate()
    p=Camera(1920)
    for i,t in enumerate((0,.375,.667,1)):
        p.clear(0xe01db9)
        depth(p,t)
        p.save(ROOT/'proof'/f'depth-{i}.jpg')
        guard.budget(ROOT)
