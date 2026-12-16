#version 430
in vec3 where,paper;
in vec2 uv;
in vec4 detail;
uniform sampler2DArray pages;
uniform sampler2D paintwork,pulp,stone;
uniform vec3 eye;
uniform float clock;
flat in int signature;
flat in float side;
out vec4 color;
float rand(float x){return fract(sin(x*133.723+981.33)*43658.534);}
// A minute varnish relief over the vermilion ink. The two samples along
// each axis reveal the bevel independently of the size of the printed type.
float pigment(vec2 loc){
    vec3 sheet=texture(pages,vec3(loc,3.)).rgb;
    return smoothstep(.13,.62,sheet.r-sheet.g)*smoothstep(.549,.568,loc.y);
}
float lobe(float v){return exp(-v*v);}
vec3 relief(vec3 base,vec2 loc,vec3 view,vec4 fibre,float clock){
    float lay=smoothstep(24.221,24.538,clock);
    if(lay<=0.)return base;
    float ink=pigment(loc);
    vec2 d=vec2(.000815,0.);
    vec2 brim=vec2(pigment(loc+d.xy)-pigment(loc-d.xy),pigment(loc+d.yx*1.7778)-pigment(loc-d.yx*1.7778));
    float edge=clamp(length(brim),0.,1.);
    vec2 lip=brim*(.86+.44*fibre.g);
    vec3 N=normalize(vec3(lip.x+.091*fibre.g,1.,-lip.y+.051*fibre.r));
    vec3 L=normalize(vec3(-.72,.69,-.87));
    vec3 ray=reflect(-view,N);
    // Warm reflection in the ink catches as the page begins turning.
    float turn=smoothstep(24.157,25.223,clock);
    float center=ray.x-.041*ray.y-.384*ray.z-.864+1.546*turn;
    float key=.71*lobe(center*4.74)+.326*lobe((center-.095)*24.);
    float edgeLight=dot(N,L);
    float ragged=.8+.24*fibre.r+.057*fibre.g;
    vec3 foil=mix(base,vec3(.546,.099,.037),.46);
    foil*=.95+.13*edgeLight+.093*fibre.b;
    foil+=vec3(.612,.31,.06)*key*ragged;
    foil+=vec3(.325,.148,.037)*key*key;
    foil+=vec3(.523,.273,.061)*max(0.,edgeLight)*edge;
    float edgeShadow=clamp(dot(brim,vec2(.78,.88)),.0,1.)*.44;
    vec3 plate=mix(base,foil,ink*lay);
    plate*=1.-edgeShadow*(1.-ink)*lay;
    plate*=1.+(.016*fibre.r+.014*fibre.g)*lay;
    return plate;
}
void main(){
    float t=clock-25.;
    vec3 view=normalize(eye-where);
    vec3 N=normalize(cross(dFdx(where),dFdy(where)));
    if(dot(N,view)<0.)N=-N;
    float quiet=smoothstep(1.48,1.966,t)*(1.-smoothstep(3.21,3.588,t));
    if(abs(side)<.5)N=normalize(mix(N,vec3(0.,0.,-1.),.78*quiet));
    vec3 sun=normalize(vec3(-.72,.92,-.91));
    float incidence=max(dot(sun,N),0.);
    float soft=max(dot(normalize(vec3(.71,.473,-1.)),N),0.);
    float spec=pow(max(0.,dot(N,normalize(sun+view))),17.);
    float ray=where.x*.37-where.y*.54+where.z*.708;
    float slot=smoothstep(-.36,.2,ray-.63+t*.677);
    vec3 material=vec3(.99,.88,.66);
    if(side>2.){
        vec3 base=texture(pages,vec3(uv,3.)).rgb;
        vec4 fibres=texture(pulp,uv*vec2(2.68,1.37))-.5;
        base=relief(base,uv,view,fibres,clock);
        float paper=dot(fibres.rgb,vec3(.056,.026,.057));
        vec3 room=base*(.71+.20*incidence+.14*slot+paper)+vec3(.24,.19,.09)*spec;
        color=vec4(mix(base,room,smoothstep(.0,.531,t)),1.);
        return;
    }
    float s=detail.x;
    float y=detail.y;
    float d=detail.z;
    float opening=detail.w;
    float hash=rand(float(signature)+934.2)-.5;
    float lower=step(.49,y);
    float span=clamp(fwidth(y),.025,1.42);
    float g=(min(1.,y+.5*span)-max(0.,y-.5*span));
    float rim=clamp(.5+(.082-y)/span,.0,1.);
    float base=clamp(.5+(.143-(1.-y))/span,.0,1.);
    float grip=base;
    g=rim;
    float edge=max(g,grip);
    float above=1.-smoothstep(.0,.0007,d);
    float atFront=1.-smoothstep(.0008,.042,d);
    vec2 q=vec2(uv.x,uv.y);
    vec4 fibres=texture(pulp,where.xy*vec2(1.46,2.38))-.5;
    vec4 stock=texture(stone,vec2(q.x*.64,q.y*2.21))-.5;
    float grain=dot(fibres.rgb,vec3(.086,.048,.052))+.068*stock.g;
    float dither=.012*stock.b+.026*fibres.b+.034*hash;
    float mask=texture(paintwork,uv).r;
    float painted=smoothstep(.186,.842,opening+dither)*mix(.52,1.,atFront);
    mask*=painted*float(abs(side)<.5);
    vec3 paperTint=vec3(1.,.911,.731)+vec3(.034,.063,.078)*(hash+stock.a);
    vec3 cinnabar=vec3(.83,.116,.032)+vec3(.115,.033,.011)*(hash+stock.a);
    material=mix(paperTint,cinnabar,mask);
    if(signature==0||signature==1||s>.987)material=vec3(.78,.089,.013);
    if(signature==2||s>.972&&s<.98)material=vec3(.923,.543,.143);
    if(abs(side)>.5)material*=vec3(.90,.73,.60);
    material*=1.+grain;
    float occlusion=(.286*grip-.025*g)+.095*hash+.18*exp(-s*36.)+.147*exp(-(1.-s)*9.);
    float reading=smoothstep(1.6,2.,t)*(1.-smoothstep(3.2,3.9,t));
    float sheen=exp(-pow(abs((.71*where.x+.261*where.y)-.874*t+1.966)*5.,2.));
    float light=.39+.538*incidence+.198*soft-.105*(1.-slot);
    light=light*(1.-occlusion);
    float seam=(.32+.315*lower)*(1.-above);
    seam*=.75-.52*reading;
    vec3 result=material*light;
    result=mix(result,result*vec3(.57,.388,.253),seam);
    result+=vec3(.253,.173,.086)*spec*(1.+stock.g);
    result+=vec3(.239,.178,.128)*(sheen*.54+above*.08)*(.7+.4*stock.a);
    result+=vec3(.085,.044,.014)*g*.815;
    color=vec4(result,1.);
}
