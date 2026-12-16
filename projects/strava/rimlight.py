"""A matched cut from sunlight inside the wheel to the first point of the climb."""
from lightstudy import *
from dataclasses import replace
WORLD="""
    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        float dist=length(dir-emitter);
        float sun=1.-smoothstep(.0041,.0055,dist);
        vec3 air=vec3(.143,.205,.251)*(.42+.75*dir.y);
        vec3 bounce=vec3(.77,.467,.191)*exp(-sq(dist/.33));
        vec3 glow=vec3(1.,.624,.22)*(.17*exp(-sq(dist/.15))+.67*exp(-sq(dist/.032)));
        vec3 directSun=vec3(1.,.742,.41)*(33.*sun+2.7*exp(-sq(dist/.010)));
        col=mix(col,air+bounce*.23,.89)+solar.w*(glow+directSun);
    }
"""
LIGHT="""
    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        float grazing=pow(max(.0,dot(R,emitter)),136./(.36+rough));
        float transmission=pow(1.-sat(dot(V,N)),5.);
        float nearSun=exp(-sq(length(V+emitter)/.15));
        vec3 amber=vec3(1.,.643,.245);
        result*=.83;
        result+=solar.w*amber*((.52+1.6*metal)*grazing+.74*transmission*nearSun);
    }
"""
CAMERA="""
    if(solar.w>.0){
        vec3 emitter=normalize(solar.xyz);
        vec2 st=vec2(dot(emitter,rightAxis)*res.y/res.x,dot(emitter,upAxis));
        vec2 q=.5+.5*st*lens/max(.2,dot(emitter,forward));
        float radiusSource=max(1.,res.y/1080.*15.);
        // Defocus and diffraction are driven by the exposed disc. The same
        // shutter-integrated spokes partially occlude it in the light meter.
        vec3 band=sourceAt(q,log2(radiusSource)).rgb;
        float visibility=smoothstep(.72,7.8,dot(band,vec3(.39,.52,.09)));
        vec2 where=(uv-q)*vec2(res.x/res.y,1.);
        float d=length(where);
        float a=atan(where.y,where.x);
        float star=pow(abs(cos(a*5.+.42)),24.)*exp(-d*19.);
        vec3 halo=vec3(1.,.484,.141)*(.24*exp(-d*5.)+.72*exp(-d*19.)+.64*exp(-d*41.));
        vec3 scatter=vec3(1.,.674,.284)*(.39*star+.043*exp(-sq(where.y/.012))*exp(-d*4.6));
        col+=solar.w*visibility*(halo+scatter);
    }
"""
def source():
    s=(ROOT/'ride.glsl').read_text('utf8')
    if 'uniform vec4 solar;' in s:return s
    def add(src,find,insert):
        if src.count(find)!=1:raise ValueError(find)
        return src.replace(find,insert+find)
    s='uniform vec4 solar;\n'+s
    s=add(s,'    outPixel=vec4(max(vec3(.0),col),coc);',WORLD)
    s=add(s,'    result=result*occ+mist;',LIGHT)
    s=add(s,'    col*=grade;',CAMERA)
    return s
def lower(c,b,offset):
    k=amt(b,68.4,70.)
    return replace(c,target=tuple(np.array(c.target)+[0.,offset*k,0.]))
def fix(offset):
    aim=guide()
    b=clock_time(1908)[0]/BEAT
    sun=ray(lower(fcam(1908),b,offset),aim)
    return tuple(sun)
def shoot(width,versions):
    cv.setNumThreads(1)
    cycle=ride.Bicycle(width,samples=2,source=source())
    keys=(1868,1887,1894,1897,1900,1903,1906,1908)
    board=np.zeros((len(keys)*171,len(versions)*304,3),'uint8')
    for j,(delta,power) in enumerate(versions):
        sun=fix(delta)
        print(j,delta,sun,power,flush=True)
        for i,k in enumerate(keys):
            budget(ROOT)
            t=clock_time(k)[0]
            b=t/BEAT
            pose=lower(bodyPose(b,t),b,delta)
            angle=headroom(b)[1]
            rgb=cycle.frame(pose,t,angle=angle,exposure=1.28*152./(360.*FPS)*.196/BEAT,solar=(*sun,power))
            board[i*171:(i+1)*171,j*304:(j+1)*304]=cv.resize(rgb,(304,171),interpolation=cv.INTER_AREA)
            if j==2 and k in (1900,1908):
                cv.imwrite(str(ROOT/'review'/f'solar-{k}.png'),rgb[:,:,::-1])
    cv.imwrite(str(ROOT/'review'/'rim-a.jpg'),board[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':shoot(592,[(0.,0.),(-30.,.83),(-36.,1.)])

