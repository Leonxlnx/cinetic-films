uniform sampler2DArray negative;
uniform vec3 cardOffset;
uniform mat3 cardMat;
uniform float nViews,contact,tiltBias,occlude;
uniform sampler2D messageMap;
// EMULSION
vec3 stock(int code,vec3 loc,vec3 p,vec3 n,vec3 N,vec3 V,vec3 ray,vec3 env,float light,float fresnel,float grit){
    vec3 paper=vec3(.994,.984,.945)*(.838+.173*light);
    vec3 c=paper+.018*grit;
    float shadow=1.-.33*gauss(max(.0,p.y-33.8)*1.03)*contact;
    if(code==MARGIN){
        c*=.81+.14*light;
        c+=.072*env+.024*grit;
    }else if(loc.z>0.){
        vec2 uv=(loc.xy-vec2(.0,1.15))/vec2(69.6,42.96)+.5;
        float d=sbox(loc.xy-vec2(.0,1.15),vec2(34.8,21.48),.82);
        float mask=soft(.0,max(.004,.56*fwidth(d)),d);
        vec3 origin=cardOffset+vec3(.0,feed,.0);
        vec3 center=p-origin+ray*length(vView);
        vec3 normal=cardMat[2];
        vec3 tangent=cardMat[0];
        float theta=degrees(atan(-dot(center,tangent),dot(center,normal)))+tiltBias;
        float actual=degrees(atan(-dot(ray,tangent),dot(ray,normal)))+tiltBias;
        vec3 image=emulsion(loc,uv,theta,actual,env,light,fresnel,grit);
        c=mix(c,image,mask);
        float logo=alphaFrom(stockMap,loc.xy-vec2(.0,-22.46),vec2(25.,6.));
        c=mix(c,vec3(.025,.081,.394)*light,logo);
    }else{
        vec2 q=vec2(-loc.x,-loc.y)*29.18;
        vec2 msg=q/vec2(856.,148.)+.5;
        float distance=(texture(messageMap,msg).r*255.-128.)/5.;
        float aa=max(.59,.62*fwidth(distance));
        float speck=smoothNoise(q*vec2(.33,.69))-.5;
        float field=q.x-.32*q.y;
        float sweep=mix(-530.,530.,reveal);
        float deposit=1.-smoothstep(-2.,5.,field-sweep+speck*3.);
        float sheen=gauss((field-sweep)*.023)*4.*reveal*(1.-reveal);
        float embossed=gauss(distance*.812);
        float ink=1.-smoothstep(-aa,aa,distance+speck*.48);
        // The measured word space lies from 181.2 to 203.0. Only the word
        // "play" and its full stop take the cobalt plate.
        vec3 shade=mix(vec3(.048,.107,.316),vec3(.079,.193,.821),smoothstep(185.,199.,q.x));
        c*=.98+.009*speck;
        c+=.086*embossed*(1.-deposit);
        c=mix(c,shade+env*.017+.061*sheen,ink*deposit);
        c-=.125*ink*(1.-deposit);
        c+=vec3(.048,.057,.068)*sheen;
    }
    return c*shadow;
}
