"""Isolated product gestures. Depth of field follows the focusArg piece of UI."""
from motion import *
COPY_GLSL="""uniform sampler2D frame;
out vec4 outPixel;
void main(){
    vec2 p=gl_FragCoord.xy/size;
    outPixel=vec4(texture(frame,p).rgb,1.);
}"""
OPTICS="""uniform sampler2D fore;
uniform sampler2D back;
uniform vec4 focusArg;
uniform float mixStrength;
uniform vec4 bg;
uniform vec4 region;
uniform vec4 control;
uniform vec4 fx;
uniform int effect;
out vec4 outPixel;

float rbox(vec2 d,vec2 s,float r) {
    vec2 z=abs(d)-s+r;
    return min(.0,max(z.x,z.y))+length(max(vec2(.0),z))-r;
}
// A six-stop aperture translated in scene space. Source mips suppress uncorrelated samples.
vec3 lensblur(sampler2D image,vec2 uv,float radius){
    vec2 dims=vec2(1920.,1080.);
    float k=radius*size.x/1920.;
    if(k<.34)return textureLod(image,uv,0.).rgb;
    float mip=max(.0,log2(max(k,.34))-.458);
    vec3 col=textureLod(image,uv,mip).rgb*.25;
    vec2 samples=radius*.842/dims;
    vec2 step0=vec2(.920505,.390731);
    for(int i=0;i<6;i++) {
        col+=textureLod(image,uv+samples*step0,mip).rgb*.125;
        step0=vec2(step0.x*.5-.8660254*step0.y,step0.y*.5+.8660254*step0.x);
    }
    return col;
}
vec3 fog(vec3 c,vec2 uv,float wash,float ice) {
    vec3 lit=vec3(.832,.906,1.)-.093*uv.y;
    vec3 low=vec3(.178,.318,.743);
    vec3 cool=mix(vec3(.179,.238,.97),vec3(.37,.648,.983),.5*(1.-uv.y+uv.x));
    c=mix(c,lit,wash);
    c=mix(c,c*cool+low*.155,ice);
    return c;
}
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec2 p=plane(gl_FragCoord.xy);
    vec2 delta=p-region.xy;
    vec2 hw=max(vec2(1.),region.zw*.5);
    float r=control.x;
    float d=rbox(delta,hw,min(r,min(hw.x,hw.y)));
    float cover=1.-smoothstep(-control.y-.51,control.y+.51,d);
    float blur=bg.x+bg.y*(1.-bell((uv.y-.47)/.48));
    vec3 c=vec3(0.);
    float overlay=mixStrength;
    if(effect==0) {
        c=fog(lensblur(fore,uv,blur),uv,bg.z,bg.w);
    }
    if(effect==1) {
        vec2 shift=delta/max(abs(delta),vec2(1.));
        vec2 w=normalize(delta/hw+.0001);
        vec2 offset=bell((d-2.)/15.)*w*fx.x/vec2(1920.,1080.);
        float change=control.z+control.w*cover;
        if(change<.99999)c=fog(lensblur(back,uv+offset,blur),uv,bg.z,bg.w);
        if(change>.00001) {
            vec3 front=lensblur(fore,uv-offset*.65,focusArg.x);
            c=mix(c,front,clamp(change,.0,1.));
        }
        float pulse=bell(d/31.)*fx.y;
        vec3 lit=vec3(.15,.43,.93)*(.47+.53*bell((delta.y+.46*delta.x)/173.));
        c+=pulse*lit;
    }
    if(effect==2) {
        float focus=1.-smoothstep(.0,max(.01,control.y),d);
        float defocus=blur*(1.-focus);
        overlay*=smoothstep(.0,.13,1.-focus);
        c=lensblur(fore,uv,defocus);
        c=fog(c,uv,bg.z*(1.-focus),bg.w*(1.-focus));
    }
    if(effect==3){
        vec2 axis=rot(delta,control.x);
        float w=axis.x-control.z;
        float gate=1.-smoothstep(-control.y,control.y,w);
        vec2 vector=rot(vec2(1.,.0),-control.x)/vec2(1920.,1080.);
        vec2 offset=vector*fx.x*bell(w/(control.y+.1));
        c=mix(fog(lensblur(back,uv+offset,blur),uv,bg.z,bg.w),lensblur(fore,uv-offset,focusArg.x),gate);
        c+=vec3(.46,.79,1.)*bell(w/(control.y*.3))*fx.y;
    }
    if(effect==4){
        vec2 axis=rot(delta,control.x);
        float floor=clamp((abs(axis.y)-control.z)/max(1.,control.y),0.,1.);
        c=fog(lensblur(fore,uv,blur*floor),uv,bg.z*floor,bg.w*floor);
    }
    if(effect==6){
        float rad=length(delta/hw);
        float neck=focusArg.x;
        float activation=focusArg.y;
        float rim=smoothstep(.71,.96,rad);
        vec2 face=delta/hw;
        vec2 normal=normalize(face+.00001);
        float theta=normal.x*.68+normal.y*.73;
        float left=bell((theta+.82)/.254);
        float bend=(.19*rim+.045)*neck;
        vec2 move=delta*bend/vec2(1920.,1080.);
        float frontBlur=focusArg.z+5.8*rim*neck;
        vec3 rear=fog(lensblur(back,uv,blur),uv,bg.z,bg.w);
        vec3 pigment=vec3(.0051,.0051,.0062);
        vec3 cobalt=vec3(.019,.087,.58);
        vec3 azure=vec3(.086,.34,.97);
        vec3 dye=mix(pigment,cobalt,neck*.76);
        dye+=azure*neck*(.04+rim*.36);
        dye+=vec3(.11,.29,.69)*neck*left*rim;
        vec3 inside=lensblur(fore,uv+move,frontBlur);
        vec3 inner=mix(dye,inside,activation);
        inner+=vec3(.19,.62,1.05)*bell((rad-.93)/.058)*neck*(.22+.78*left);
        inner+=vec3(.24,.54,.75)*bell((rad-.779)/.18)*left*rim*.31*neck;
        float cut=bell((rad-.994)/.012);
        inner+=vec3(.68,.87,1.)*cut*neck*(.26+.74*left);
        inner+=vec3(.14,.46,.59)*neck*bell((d+51.)/89.)*bell((theta-.48)/.225)*.35;
        rear*=1.-.132*neck*bell(d/39.);
        c=mix(rear,inner,cover);
    }
    if(effect==7){
        float away=smoothstep(control.x,control.x+control.y,abs(delta.y));
        float outside=smoothstep(-71.,-2.,p.x-region.z);
        float edge=smoothstep(-157.,-14.,p.x-region.z);
        float outOfFocus=max(away,edge*.41);
        float circle=max(control.z,outOfFocus*control.w);
        vec3 behind=lensblur(fore,uv,circle*blur);
        vec3 bright=fog(behind,uv,bg.z*outOfFocus*control.w,bg.w*outOfFocus*control.w);
        vec3 focus=mix(bright,textureLod(fore,uv,0.).rgb,outside);
        focus+=vec3(.11,.19,.61)*fx.x*bell((delta.y-.186*delta.x)/198.)*bell((p.x-region.z+9.)/23.);
        c=focus;
        // Preserve the same high-resolution surface on the live side of the divider.
        overlay*=1.-smoothstep(-1.,68.,p.x-region.z);
    }
    if(effect==8){
        // The narrow composition carries the exact responsive page edge.
        float signedEdge=abs(delta.x)-hw.x;
        if(fx.z>.0){
            float radius=.019*region.z*control.w;
            vec2 wall=max(vec2(.0),delta-hw+radius);
            float corner=length(wall)-radius;
            signedEdge=max(signedEdge,abs(delta.y)-hw.y);
            if(wall.x>.0&&wall.y>.0)signedEdge=max(signedEdge,corner);
        }
        float fadeU=1.-smoothstep(-1.35,1.35,signedEdge*size.x/1920.);
        float dark=bg.w;
        float side=abs(delta.x)/hw.x;
        float edge=bell((abs(side)-1.)/.28);
        float highlight=bell((delta.y+.51*delta.x-118.)/252.);
        float broad=bell((uv.y+.31*uv.x-.83)/.71);
        vec3 behind=mix(vec3(.146,.26,.77),vec3(.546,.719,1.),broad);
        float aperture=bell((signedEdge-.21*delta.y-51.)/181.);
        float alternate=bell((delta.y-.45*delta.x-15.)/762.);
        behind+=vec3(.29,.12,.19)*aperture*(.33+.67*alternate);
        behind-=vec3(.152,.078,.031)*bell((uv.x-.74*uv.y-.431)/.67);
        vec3 midnight=vec3(.0006,.002,.0068)+vec3(.0061,.011,.0789)*broad;
        midnight+=vec3(.011,.026,.057)*aperture*.37;
        midnight+=vec3(.022,.037,.106)*alternate*edge;
        midnight+=vec3(.009,.021,.081)*bell((.24*uv.x-.08-uv.y)/.33);
        behind=mix(behind,midnight,dark);
        if(fx.z>.0){
            float sweep=bg.x+(.33+.81*bell(delta.y/919.))*bg.x*(1.-bg.x);
            vec3 code=lensblur(back,uv,bg.y);
            behind=mix(behind,code,sat(sweep));
        }else if(bg.x<.99999){
            float farther=max(.0,abs(delta.x)-hw.x);
            vec2 shift=vec2(bg.z*fx.x/1920.*-1.,.0);
            vec2 previous=uv+shift;
            previous.x=clamp(previous.x,0.,1.);
            vec3 code=lensblur(back,previous,bg.y);
            float strength=mix(bg.x,smoothstep(.04,.36,bg.x),step(.0,delta.x));
            behind=mix(code,behind,strength);
        }
        float caustic=fx.y*bell((delta.y+.147*delta.x)/382.);
        behind+=vec3(.08,.31,.8)*caustic*bell(signedEdge/262.);
        float contact=bell((signedEdge+31.)/57.);
        float shadow=control.z;
        behind*=1.-shadow*(.34*contact+.18*edge);
        float glint=bell((signedEdge-4.)/7.)*highlight;
        behind+=vec3(.08,.19,.56)*glint*fx.x;
        vec3 inside=textureLod(fore,uv,0.).rgb;
        inside+=vec3(.041,.12,.38)*highlight*control.z*bell(signedEdge/14.);
        inside+=vec3(.163,.386,1.)*bell((signedEdge-.59)/1.31)*shadow*(.34+.5*highlight);
        c=mix(behind,inside,fadeU);
        if(fx.z>.0)overlay*=1.-smoothstep(.96,.999,control.w)*(1.-smoothstep(-54.,-2.,signedEdge));
        if(focusArg.w>.0001 && fx.z<.5 && control.y>.5){
            vec2 shift=(p-focusArg.xy)/max(.01,focusArg.z);
            float strength=focusArg.w;
            float approach=control.x;
            float width=1.36*1920./size.x/focusArg.z;
            float radius=length(shift);
            if(radius<2.66){
                float castDistance=length(shift-vec2(.024,.274-.218*approach));
                float amount=.57-.337*approach;
                float coverage=1.-smoothstep(.69-amount,.936+amount,castDistance);
                c*=1.-coverage*(.41+.292*approach)*strength;
                float mask=1.-smoothstep(1.-width,1.+width,radius);
                if(mask>.0001){
                    vec2 slope=shift*(.17+.211*sq(radius))*(1.-.652*approach);
                    vec2 refractUV=uv-slope*focusArg.z/vec2(1920.,1080.);
                    vec3 insideImage=lensblur(fore,refractUV,7.3-3.1*approach);
                    float dial=smoothstep(.04,1.,radius);
                    float reflection=bell((shift.y+.536-.26*shift.x)/.64);
                    float lip=bell((radius-.967)/.039);
                    float side=sat(.49-shift.y*.683-.19*shift.x);
                    float center=bell(radius/.715);
                    vec3 pale=vec3(.776,.887,1.);
                    vec3 opal=mix(insideImage,pale,.686+.219*approach-.13*dial);
                    opal*=1.-.23*dial;
                    opal+=vec3(.17,.18,.21)*reflection;
                    opal+=vec3(.228,.247,.271)*center*.46;
                    opal+=lip*mix(vec3(-.26),vec3(.38),side);
                    if(control.y>1.5){
                        opal=mix(insideImage,vec3(.973,.982,1.),.644+.231*approach-.211*dial);
                        opal*=.936+.066*side-.36*pow(radius,6.);
                        opal+=vec3(.28,.29,.315)*reflection*.64;
                        opal+=vec3(.372,.531,.824)*lip*(.34+.87*side);
                    }
                    if(control.y>2.5){
                        vec3 image=lensblur(fore,mix(uv,refractUV,.64),2.6);
                        float opacity=.398+.063*approach;
                        opal=mix(image,vec3(1.),opacity);
                        float dd=radius;
                        float wall=smoothstep(.916,.967,dd);
                        float accent=bell((dd-.915)/.042);
                        opal=mix(opal,vec3(.039,.101,.224),wall*.45);
                        opal+=vec3(.62,.65,.71)*accent*(.53+.47*side);
                        opal+=vec3(.088,.125,.164)*reflection;
                        if(control.y>3.5) {
                            opal=mix(image,vec3(.98,.996,1.),.366+.134*approach);
                            opal*=1.-.41*wall;
                            opal=mix(opal,vec3(1.),.87*smoothstep(.86,.939,dd)*(1.-wall));
                            opal+=vec3(.032,.068,.14)*reflection;
                        }
                    }
                    c=mix(c,min(opal,vec3(1.)),mask*strength);
                }
            }
        }
    }
    if(effect==5) {
        float wave=sin((delta.y+.11*delta.x)/367.-control.w)*.34;
        float width=clamp(.0043*delta.x+.5+wave,.0,1.);
        vec2 v=rot(vec2(.65,-.25),control.z)/vec2(1920.,1080.);
        float smear=fx.x*bell((width-.5)/.4);
        vec2 samplePt=uv+v*smear;
        c=mix(lensblur(back,samplePt,blur),lensblur(fore,uv-v*smear,focusArg.x),width);
    }
    outPixel=vec4(max(c,vec3(.0)),overlay);
}"""

class Stage(Editing):
    def __init__(self,width=768,scale=1.15,detail=1):
        super().__init__(width,scale,detail)
        self.plates={}
        for name in ('fore','back'):
            self.plates[name]=self.buffer(name,self.size,'f2')
            self.alloc+=int(self.w*self.h*8*.334)
        self.compile('save',COPY_GLSL)
        self.compile('optics',OPTICS)
        print('including optics',round(self.alloc/2**20,2),'MiB',flush=True)
        if self.alloc>178e6:raise RuntimeError('GL budget')
    def keep(self,key='fore',levels=6):
        self.flush()
        self.gl.disable(gl.BLEND|gl.DEPTH_TEST)
        self.full('save',self.plates[key],(('frame',self.units['image']),))
        sample=self.units[key]
        sample.build_mipmaps(0,levels)
        sample.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    def optics(self,effect,region=NEUTRAL,control=NEUTRAL,bg=NEUTRAL,fx=NEUTRAL,focusArg=NEUTRAL,capture=True,strength=1.):
        if capture:self.keep()
        self.gl.disable(gl.BLEND|gl.DEPTH_TEST)
        if strength<.99999 or effect in (2,7) or (effect==8 and fx[2]>.0):
            self.gl.enable(gl.BLEND)
            self.gl.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.full('optics',self.image,('fore','back'),effect=effect,focusArg=focusArg,region=region,control=control,bg=bg,fx=fx,mixStrength=strength)
        self.gl.disable(gl.BLEND)
    def soften(self,k,rad=14.,fog=.19,wash=.12):
        if k>.0001:self.optics(0,bg=(rad*k,rad*k*.27,fog*k,wash*k))
    def near(self,rect,k,r=31.,spread=196.,rad=18.,fog=.13,wash=.08):
        if k>.0001:self.optics(2,rect,(r,spread,0.,0.),(rad*k,0.,fog*k,wash*k))

def samples(frame,n=1,angle=152.):
    return [(frame+angle/360.*((i+.5)/n-.5))/60. for i in range(n)]
class Test(Stage):
    def stage(self,t):self.cut(self,t*60.)
def posebook(cut,key,groups,cols=3,width=432,scale=1.3,sub=1,argv=True):
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=width)
    p.add_argument('--scale',type=float,default=scale)
    p.add_argument('--sub',type=int,default=sub)
    p.add_argument('--key',default=key)
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--cols',type=int,default=cols)
    p.add_argument('--unit',type=int,default=0)
    args=p.parse_args()if argv else p.parse_args([])
    lens=Test(args.width,args.scale)
    lens.cut=cut
    lens.unit=args.unit
    frames=[args.frames]if args.frames else groups
    for i,seq in enumerate(frames):
        sheet(lens,[(str(k),samples(k,args.sub))for k in seq],args.key+str(i),args.cols,'edit')
