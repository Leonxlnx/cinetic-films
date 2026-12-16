in vec2 st;
out vec4 fragColor;
uniform mat3 turn;
uniform vec3 camera;
uniform vec4 eye;
uniform vec2 jitter;
uniform vec4 optics;
uniform float clock;
uniform sampler2D plate;
uniform sampler2D flux;
uniform sampler2D silver;
uniform vec4 street;
uniform vec4 wave;
vec3 ambient(vec2 uv,float l){
 vec3 raw=textureLod(plate,uv,l).rgb;
 raw=pow(raw,vec3(2.22,2.1,2.05));
 float y=dot(raw,vec3(.2126,.7152,.0722));
 vec3 amber=vec3(1.63,.66,.295);
 float metal=smoothstep(.22,.7,y);
 vec3 c=raw*mix(vec3(.115,.68,1.17),amber,metal);
 c+=vec3(.0004,.0014,.004)+vec3(.005,.023,.047)*sqrt(y);
 c+=vec3(1.91,.73,.106)*smoothstep(.68,.96,y);
 return c;
}
vec2 rainwave(vec2 p,float scale,float t){
 vec2 cell=p*scale;
 vec2 id=floor(cell);
 float seed=hash(id);
 vec2 d=fract(cell)-.5-(rand2(id)-.5)*.24;
 float r=length(d);
 float age=fract(seed*32.36+t*mix(.95,1.36,seed));
 float dr=r-age*.51;
 float envelope=smoothstep(.03,.13,age)*(1.-age)*smoothstep(.41,.21,r);
 float wave=sin(dr*112.)*exp(-abs(dr)*19.);
 return d/max(.003,r)*wave*envelope;
}
vec3 wetSteel(vec3 p,vec3 ray,vec3 image){
 vec2 xz=p.xz;
 vec2 u=xz*vec2(.02,.11);
 float y=clock;
 vec2 turbulence=vec2(noise(u*.24+y*.42),noise(u-.34*y));
 vec2 wind=vec2(noise(u*2.7+.26*y),noise(u*.95+.56*y));
 vec2 ripples=rainwave(xz,.004,y)+rainwave(xz+45.,.008,y*.64);
 vec2 grad=(turbulence-.5)*vec2(.009,.044)+(wind-.5)*vec2(.022,.048)+ripples*.118;
 vec2 delta=xz-wave.xy;
 float r=length(delta);
 grad+=wave.z*normalize(delta+vec2(.01))*.24*exp(-r*.014)*sin(r*.19-clock*67.);
 float phase=clock-22.36;
 if(phase>0.&&phase<1.){
    vec2 spread=xz-vec2(-132.,782.);
    float ring=(length(spread)-phase*1120.);
    grad+=normalize(spread+vec2(.01))*(1.-phase)*.24*exp(-abs(ring)*.024)*cos(ring*.117);
 }
 float toolmarks=(.8+.13*noise(xz*.51)+.13*wind.y);
 vec3 stripe=vec3(.002,.003,.008)*toolmarks;
 vec3 n=normalize(vec3(grad.x,-1.,grad.y));
 vec3 d=reflect(normalize(ray),n);
 float f=sat(1.-abs(dot(n,normalize(ray))));
 vec3 m=p+d*((51.-p.z)/min(-.012,d.z));
 vec2 tc=m.xy/vec2(1920.,960.)+.5;
 float panel=(1.-smoothstep(704.,817.,abs(m.x)))*(1.-smoothstep(207.,302.,abs(m.y)));
 float edge=smoothstep(-325.,-216.,p.z);
 float rough=2.2+min(2.,abs(dot(n,d))*4.);
 vec3 shine=textureLod(flux,tc,rough).rgb*.34+textureLod(flux,tc,rough+1.5).rgb*.33;
 shine+=textureLod(flux,tc,rough+3.).rgb*.34;
 float lamp=pow(max(0.,1.-abs(d.x+.29+d.y*.07)),43.);
 vec3 halo=vec3(.26,.65,.95)*lamp*(.01+.08*smoothstep(.28,.65,wind.y));
 vec3 copper=vec3(.95,.33,.15)*pow(max(0.,1.-abs(d.x-.36)),21.);
 vec3 steel=vec3(.004,.012,.02)*(.72+noise(xz*.019));
 vec3 mirror=steel+halo+copper*(.06*noise(u*2.3)+.01)+image*.078;
 float dissolve=1.-smoothstep(570.,930.,p.z);
 mirror*=1.-panel*dissolve*.77;
 vec3 virtualRay=turn*vec3(d.x,-d.y,d.z);
 vec2 lookup=.5+virtualRay.xy/(-virtualRay.z)*eye.y/vec2(1920.,1080.);
 vec2 feather=smoothstep(vec2(.0),vec2(.047),.5-abs(lookup-.5));
 float inside=feather.x*feather.y;
 float smudge=max(0.,log2(length(lookup-st)*8.))+.4+length(grad)*3.;
 vec3 lampImage=textureLod(silver,lookup,smudge).rgb*.66+textureLod(silver,lookup,smudge+1.6).rgb*.34;
 mirror+=shine*(.034+.079*f*f)*panel*toolmarks;
 mirror+=lampImage*inside*toolmarks*(.105+.19*f*f);
 mirror+=vec3(1.,.093,.022)*exp(-r*.014)*wave.z*(.18+.26*toolmarks+.29*wind.y);
 mirror+=vec3(.21,.56,.67)*pow(max(0.,1.-abs(ripples.x)*2.1),9.)*.0025;
 float join=abs(fract(xz.x/527.+.024)-.5);
 mirror*=.29+.71*smoothstep(.0008,.003,join);
 return mix(image,mirror,edge);
}
void main(){
 vec3 ray=transpose(turn)*vec3((st-.5-.5*jitter)*vec2(1920.,1080.),-eye.y);
 vec3 sight=normalize(ray+camera*vec3(.032,.026,.008));
 vec2 uv=vec2(.51,.52)+vec2(atan(sight.x,-sight.z)*.474,asin(clamp(sight.y,-1.,1.))*.73);
 uv.x=1.-abs(mod(uv.x,2.)-1.);
 uv.y=1.-abs(mod(uv.y,2.)-1.);
 uv=uv*street.x+street.yz;
 vec2 dir=vec2(1,0);
 vec2 u=(vec2(1.,1.5)/15400.)*(camera.z+7480.)/eye.y;
 vec3 result=vec3(0.);
 float rad=street.w;
 float level=max(.15,log2(max(.3,rad*max(.2,eye.y/1860.)))*.83);
 const int count=19;
 vec2 seed=vec2(hash(st*820.),hash(st*510.));
 for(int i=0;i<count;i++){
    float q=sqrt((float(i)+.5)/float(count));
    vec3 c=ambient(uv+u*rad*(q*dir+.064*(seed-.5)),level);
    result+=c;
    dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
 }
 result/=float(count);
 vec3 r=normalize(ray);
 float cold=smoothstep(.64,.99,dot(r,normalize(vec3(-.72,-.44,-1.))));
 result+=vec3(.001,.007,.015)*cold*cold;
 float coc=0.;
 if(ray.y>0.){
    vec3 surface=camera+ray*((365.-camera.y)/ray.y);
    if(surface.z> -323.){
       result=wetSteel(surface,ray,result);
       float dist=(turn*(surface-camera)).z;
       coc=clamp(eye.z*(1.+eye.x/dist),-16.,16.)*.72;
    }
 }
 fragColor=vec4(result,coc);
}
