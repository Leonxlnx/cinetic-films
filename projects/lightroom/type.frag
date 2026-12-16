#version 430
#include "film.glsl"
in vec2 uv;in vec3 localPos;in float face;
flat in int letter;
uniform sampler2D title;
uniform vec2 resolution;
uniform float pigment,ice,polish,opacity,edge,glow;
uniform int mode,proofFlags;
out vec4 color;
vec3 dye(float u){
    vec3 a=vec3(.5,.53,.58)+.49*cos(6.283*(vec3(.0,.175,.365)+u));
    return a*a;
}
void main(){
    float boundary=min(fract(uv.y*3.),1.-fract(uv.y*3.));
    if(mode==0 && boundary<.021)discard;
    float sd=texture(title,uv).r;
    float px=max(fwidth(sd),.47);
    float outer=sd/px;
    float coverage=clamp(outer+.5,0.,1.);
    if(coverage<.01)discard;
    if(proofFlags>0){
        if(proofFlags==2&&face>.0001)discard;
        vec3 test=mode==1?vec3(1.):(letter==0?vec3(1.,0.,0.):(letter==1?vec3(0.,1.,0.):vec3(0.,0.,1.)));
        color=vec4(test,coverage*opacity);
        return;
    }
    vec2 p=gl_FragCoord.xy/resolution;
    float z=face;
    float thin=exp(-max(0.,outer)*.33);
    vec3 front=mix(vec3(1.38,1.44,1.52),vec3(.001,.012,.043),pigment);
    float row=uv.y*3.-float(letter);
    float ray=p.x*.48+p.y*.92;
    float band=sin(14.*ray-3.*now+z*2.);
    float caught=exp(-abs(5.*band));
    vec3 cold=mix(vec3(.002,.006,.071),vec3(.011,.211,.936),smoothstep(.0,.65,z));
    vec3 prism=mix(vec3(.002,.012,.14),vec3(.001,.81,1.58),smoothstep(.0,.53,z));
    prism=mix(prism,vec3(.065,.012,.63),smoothstep(.54,.91,z));
    vec3 facet=mix(cold,prism,polish);
    float edgeLight=exp(-max(sd,0.)*.095);
    float separation=.5+.5*cos(z*61.+ray*8.);
    vec3 wall=facet*(.12+.20*separation+edgeLight*.73)+vec3(.022,.079,.13)*edgeLight;
    vec3 c=mix(front,wall,smoothstep(.0,.041,z));
    if(mode==0){
        vec2 box=vec2(uv.x,row);
        float edgeShade=smoothstep(.0,.65,row)*.076;
        c*=1.-edgeShade;
        c=mix(c,c*.71+vec3(.006,.026,.13)*.75,smoothstep(.04,.44,z));
    }
    if(ice>.001){
        vec2 shift=vec2(.004,.012)*sin(ray*8.15+z*18.62+now*1.8);
        vec3 behind=atmosphere(p+shift,z*1.6);
        float lens=.24+thin*.36+smoothstep(.1,.79,z)*.4;
        vec3 gla=behind*(.64+.29*band)+facet*(.66-.18*band)+vec3(.11,.26,.45)*edgeLight;
        gla+=pow(max(.0,band),9.)*vec3(.204,.42,.8);
        c=mix(c,gla,ice);
    }
    c+=edge*(thin*(.058+.14*separation)*vec3(.56,.81,1.1)+caught*vec3(1.,.72,.52)*edgeLight*1.38);
    c+=glow*vec3(.72,.93,1.)*pow(max(0.,band),24.);
    float boundaryWet=solvent(p,.18+.23*z);
    float f=developer>=.0?1.-smoothstep(-.042,.042,boundaryWet):develop(p);
    vec3 n=mix(vec3(.002,.012,.08),vec3(.03,.24,.89),c.z*thin*.22);
    c=mix(c,mix(n,1.24*vec3(.88,1.,1.),pigment)+z*(1.-c.bgr)*.6,f);
    if(developer>=.0)c+=vec3(.88,1.32,1.68)*exp(-abs(boundaryWet)*175.)*mix(.36,.88,thin);
    color=vec4(c,coverage*opacity);
}
