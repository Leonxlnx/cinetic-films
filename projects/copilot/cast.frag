#version 430
uniform vec3 ink;
uniform mat3 turn;
uniform int edition;
uniform float unfold,thickness,rounding,accent;
in vec3 where;
in vec3 fiber;
in float fold;
flat in int piece;
flat in int face;
out vec4 color;

float bell(float x){return exp(-x*x);}
float linearStep(float x){return clamp(x,0.,1.);}
vec3 laminated(vec3 light,vec3 dark,vec3 high,float d,float z,float key){
    float count=edition==2 ? 12. : (edition<4 ? 6. : (edition==4 ? 2. : 3.));
    float u=d*count;
    float aa=max(.008,fwidth(u));
    float gate=1.-smoothstep(.24,1.32,aa);
    float seam=min(fract(u),1.-fract(u));
    float crest=1.-smoothstep(.015,.056+.39*aa,seam);
    float top=1.-smoothstep(.06,.17,d);
    float ripple=cos(3.14159265*(u-.5));
    float back=pow(max(.0,1.-d),.76);
    vec3 dye=mix(dark,light,.61*back+.29*key+.14);
    if(edition==1)dye=mix(dye,high,.21+.18*key);
    if(edition==3)dye=mix(dye,vec3(.87,.916,.835),.56+.16*back);
    dye=mix(dye,high,.27*top+.17*key*key);
    dye*=.62+.34*z+.086*key;
    dye*=1.+gate*(.106*ripple-.32*crest);
    dye+=gate*vec3(.068,.073,.064)*bell((fract(u)-.22)*9.);
    if(edition>=4){
        float grade=clamp(.17+.16*key+.52*back+.12*z,0.,1.);
        float cover=smoothstep(.72,.93,back);
        float lightRib=1.-smoothstep(.005,.106+.48*aa,abs(fract(u)-.186));
        float stripe=sin(3.14159265*u)*(.085+.095*float(edition==5));
        dye=mix(dark,light,grade);
        dye=mix(dye,high,.19*cover+.084*key+.044*(1.-d));
        dye*=.72+.19*z+.15*key;
        dye*=1.+gate*(stripe-.47*crest);
        dye+=high*(.21*lightRib*gate);
    }
    return dye;
}
void main(){
    float f=unfold;
    if(face>0&&thickness<.025)discard;
    if(face==3&&f>44.)discard;
    float alpha=1.;
    if(piece==0){
        if(face==0)alpha=1.-smoothstep(45.92,47.99,f);
        else alpha=1.-smoothstep(52.,54.7,f);
    }
    if(piece!=0)alpha=1.-smoothstep(1.335,1.606,fold);
    if(alpha<.005)discard;
    vec3 n=normalize(turn*normalize(cross(dFdx(where),dFdy(where))));
    n*=sign(n.z);
    vec3 axis=normalize(vec3(-.44,-.72,.59));
    float z=abs(n.z);
    float key=clamp(dot(n,axis)*.5+.5,0.,1.);
    float strip=pow(max(.0,dot(n,normalize(vec3(.64,-.52,.62)))),9.);
    float orientation=sin((fiber.y+fiber.x)*.031);
    float separation=piece==1 ? .99 : .0;
    vec3 dark=mix(vec3(.034,.256,.23),vec3(.154,.078,.359),separation);
    vec3 light=mix(vec3(.082,.82,.285),vec3(.423,.311,.912),separation);
    vec3 high=mix(vec3(.738,1.,.317),vec3(.803,.516,1.),separation);
    float travel=(f-28.)/26.;
    float diagonal=fiber.x+.565*fiber.y-travel*226.;
    float glint=bell(diagonal*.096);
    float shine=bell(diagonal*.0361);
    vec3 dye=laminated(light,dark,high,fiber.z,z,key);
    vec3 paper=ink;
    float flatten=1.-smoothstep(44.,48.,f);
    float incident=.806+.15*key+.018*orientation+.041*z;
    vec3 rimLight=vec3(.086,.092,.146)*glint+.032*shine;
    if(face==0){
        vec3 faceLight=ink*incident*(1.-.39*(1.-z));
        faceLight+=.063*key*key+.031*shine;
        if(edition==2)faceLight=mix(faceLight,high,.066*(1.-key)+.075*(1.-z));
        if(edition>=4){
            float hold=1.-smoothstep(41.,53.,f);
            float flatness=(1.-abs(n.y))*.8+.1*z;
            float line=bell((diagonal-9.)*.057);
            vec3 cool=vec3(.89,.961,.971);
            faceLight=ink*(.772+.115*key+.084*flatness+.025*orientation);
            faceLight*=1.-.39*(1.-z);
            faceLight+=.019*key*key+.066*line+.066*shine*hold;
            faceLight*=mix(vec3(1.),cool,.36*hold);
            faceLight+=high*.013*key;
        }
        float reveal=piece==0 ? flatten : 1.;
        paper=mix(ink,faceLight,reveal*accent);
    }else if(face==1){
        float angle=smoothstep(.18,.92,z);
        paper=mix(dye,ink,angle);
        paper+=.13*strip+rimLight+.066*key*key;
    }else if(face==2){
        paper=dye+rimLight*.78+.086*strip;
    }else paper=dark;
    vec2 weave=fiber.xy*1.11;
    float gate=1.-smoothstep(.21,.53,max(fwidth(weave.x),fwidth(weave.y)));
    float grain=cos(weave.x*6.28+.5*sin(weave.y))*.51+sin(weave.y*6.28)*.47;
    paper+=.008*grain*gate*accent;
    color=vec4(pow(clamp(paper,0.,1.),vec3(2.2)),alpha);
}
