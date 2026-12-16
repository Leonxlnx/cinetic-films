#version 430
uniform sampler2D icon;
uniform vec3 iris0,iris1,iris2,iris3,leaf0,leaf1,leaf2,leaf3;
uniform float passage,expose;
uniform mat3 turn;
in vec2 uv;
in vec2 local;
in vec3 where;
in vec3 key;
flat in int slot;
out vec4 color;

vec3 tone(int i){
    switch(i){
      case 0:return leaf0;
      case 1:return leaf1;
      case 2:return leaf2;
      case 3:return leaf3;
      case 4:return iris0;
      case 5:return iris1;
      case 6:return iris2;
      default:return iris3;
    }
}
float sat(float v){return clamp(v,0.,1.);}
void main(){
    vec3 code=texture(icon,uv,-.37).rgb;
    if(min(uv.x,uv.y)<.0 || max(uv.x,uv.y)>1.)code=vec3(.12156863);
    vec3 ink=code;
    float coverage=1.;
    float x=local.x,y=local.y;
    float lift=key.x,wing=key.z;
    vec3 normal=normalize(cross(dFdx(where),dFdy(where)));
    vec3 look=turn*normal;
    float env=mix(1.,.51+.49*abs(look.z),passage);
    if(slot>=0){
        if(lift<.001)discard;
        vec3 base=tone(slot);
        vec3 black=vec3(.026,.039,.037);
        vec3 white=vec3(.966,.988,1.);
        float l=dot(base,vec3(.21,.72,.07));
        vec3 type=l>.56?black:white;
        float lettering=sat((code.r-.12156863)/(.807843-.12156863));
        float head=sin(clamp((x-464.)/805.,.0,1.)*3.14159);
        float sideLight=.89+.11*head+.09*(y-.5);
        vec3 face=base*mix(1.,sideLight,lift);
        vec3 glint=mix(white,base,.62);
        float crease=1.-smoothstep(.0,.17,abs(wing-.5));
        face=mix(face,face*vec3(.62,.67,.73),wing*.91);
        face+=glint*.13*crease;
        float aa=fwidth(local.y)*1.5;
        float seam=1.-smoothstep(.006,.006+aa,min(y,1.-y));
        face+=glint*.18*seam;
        ink=mix(face,type,lettering*float(x<=1204.));
        float strip=smoothstep(.03,.46,lift);
        // A raised band carries the original characters away from the editor.
        // Opaque type prevents double-reading through the moving palette.
        ink=mix(code,ink,strip);
        coverage=1.;
    }else{
        float line=floor(uv.y*30.)+1.;
        bool swatch=(line>=10.&&line<=13.)||(line>=17.&&line<=20.);
        float road=smoothstep(432.,489.,x);
        float cover=swatch?smoothstep(.003,.128,lift)*road:0.;
        vec3 paper=mix(code,vec3(.064,.074,.09),.21*passage);
        ink=mix(paper,vec3(.051,.061,.077),cover);
        if(uv.x<0.)ink=vec3(.12156863);
    }
    ink*=env;
    vec3 screen=pow(clamp(ink,0.,1.),vec3(2.2));
    vec3 base=pow(vec3(8.,12.,16.)/255.,vec3(2.2));
    color=vec4(mix(base,screen,expose),coverage);
}
