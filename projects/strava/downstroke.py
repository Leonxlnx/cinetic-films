"""Study a real articulated cleat at three crank phases in the same cut."""
from lightstudy import *
from shoe import equipment,rider
from ride import Bicycle
UNIFORMS="""
uniform vec4 cleatAxis,shinAxis;
"""
FOOT="""
    if(bone>3.5){
        vec4 pivot=bone>4.5?shinAxis:cleatAxis;
        mat2 R=mat2(pivot.z,pivot.w,-pivot.w,pivot.z);
        pos.xy=pivot.xy+R*xyz.xy;
        N.xy=R*N.xy;
    }else if(bone>2.5){
"""
TEXTILE="""
    if(kind>=21){
        // Half-matte synthetic upper with small perforations and bonded edges.
        vec2 st=vec2(localPos.x+.27*localPos.z,localPos.y-.24*localPos.z);
        vec2 holes=st/3.35;
        holes.x+=.5*mod(floor(holes.y),2.);
        float d=length(fract(holes)-.5);
        float vent=(1.-smoothstep(.082,.154,d))*smoothstep(-128.,-62.,localPos.x);
        vent*=1.-smoothstep(.22,.6,length(fwidth(st)));
        float orange=gauss(localPos.x+155.,1.4);
        base=vec3(.034,.042,.049)*(1.-vent*.85);
        base*=.91+.18*grind;
        specular=.152;
        rough=.49;
        metal=.023;
        float fabric=gauss(fract(st.x*.876)-.5,.133);
        float thread=gauss(fract(st.y*2.7)-.5,.167);
        float atten=1.-smoothstep(.08,.51,length(fwidth(st)));
        if(kind==22){base=vec3(.027,.031,.034);specular=.22;rough=.255;}
        if(kind==23){
            base=vec3(.052,.058,.068)*(.72+grain*.46);
            base*=1.-(.4*fabric+.17*thread)*atten;
            specular=.071;rough=.617;
        }
        if(kind==24){base=vec3(.22,.252,.26);specular=.28;rough=.26;}
        if(kind==25){base*=.49;specular=.122;rough=.41;}
        if(kind==26){base=vec3(.011,.013,.017);specular=.085;rough=.68;}
        strength=.008;
        noiseH=.46*(grain-.5)+.095*(fabric-thread)*atten-.46*vent;
    }
"""
def source():
    s=(ROOT/'ride.glsl').read_text('utf8')
    if 'uniform vec4 cleatAxis' in s:return s
    def put(s,a,b):
        if s.count(a)!=1:raise ValueError(a)
        return s.replace(a,b)
    s=UNIFORMS+s
    s=put(s,'    if(bone>2.5){',FOOT)
    s=put(s,'    N=normalMap(N,P,noiseH,strength);',TEXTILE+'    N=normalMap(N,P,noiseH,strength);')
    return s
def look(width,variants):
    budget(ROOT)
    cycle=Bicycle(width,samples=2,source=source())
    keys=(286,291,296,300,304,308,312,316,320,326)
    board=np.zeros((len(keys)*171,len(variants)*304,3),'uint8')
    for j,c in enumerate(variants):
        print('Crank offset',c,flush=True)
        for i,k in enumerate(keys):
            budget(ROOT)
            t=clock_time(k)[0]
            b=t/BEAT
            pose=fcam(k)
            angle=headroom(b)[1]+c/36.
            rgb=cycle.frame(pose,t,angle=angle,shod=True)
            small=cv.resize(rgb,(304,171),interpolation=cv.INTER_AREA)
            board[i*171:(i+1)*171,j*304:(j+1)*304]=small
    cv.imwrite(str(ROOT/'review'/'boot-a.jpg'),board[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=448)
    parser.add_argument('--offsets',type=int,nargs='+',default=[0,-3,6])
    o=parser.parse_args()
    look(o.width,o.offsets)

