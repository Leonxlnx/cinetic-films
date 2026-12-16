#version 330
/*reflectance*/
uniform vec3 uDark,uMid,uHot,uLip;
uniform vec4 uEdge,uFinish,uLens,uIntegration;
uniform vec2 uOutput;
in vec2 vEdge,vAudio;
in vec3 vSurface;
in vec4 vCover,vTravel;
flat in float vDepth,vKey;
out vec4 fragColor;
float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
// Integral of the pixel footprint. Normalize by distance swept perpendicular
// to the actual edge, never by its speed along the surface.
float integral(float x){
    float s=clamp((x+.73)/1.46,0.,1.);
    return 1.46*s*s*s*(1.-.5*s)+max(.0,x-.73);
}
float aperture(float distance,float width){
    float w=max(.055,width);
    if(distance>.73+.5*w)return 1.;
    if(distance<-.73-.5*w)return .0;
    return clamp((integral(distance+w*.5)-integral(distance-w*.5))/w,0.,1.);
}
float light(float d,float w,float scale){
    float lo=max(.0,d-.5*w);
    float hi=max(lo+.012,d+.5*w);
    float a=1.17/max(scale*uFinish.x,.22);
    return exp2(-a*lo)*(1.-exp2(-a*(hi-lo)))/(.69314718*a*(hi-lo));
}
void main(){
    float scale=uOutput.x/1920.;
    vec2 view=gl_FragCoord.xy/scale;
    vec2 gx=dFdx(vEdge),gy=dFdy(vEdge);
    vec2 footprint=max(vec2(.1),sqrt(gx*gx+gy*gy));
    vec2 signedD=vEdge/footprint;
    vec2 n1=vec2(gx.x,gy.x)/footprint.x;
    vec2 n2=vec2(gx.y,gy.y)/footprint.y;
    vec2 width=scale*min(vec2(uIntegration.x),abs(vec2(dot(n1,vTravel.xy),dot(n2,vTravel.zw))));
    float cover=clamp(aperture(signedD.x,width.x)+aperture(signedD.y,width.y)-1.,.0,1.);
    cover*=smoothstep(.0001,.017,vCover.w);
    float surface=clamp(vEdge.x/max(.012,vEdge.x+vEdge.y),.0,1.);
    float material=mix(surface,1.-surface,vSurface.z);
    float nearEdge=step(signedD.y,signedD.x);
    float dist=mix(signedD.x,signedD.y,nearEdge);
    float sweep=mix(width.x,width.y,nearEdge);
    float bevel=light(dist,sweep,scale);
    float curve=clamp(mix(n1.x,n2.x,nearEdge),-1.,1.);
    float side=1.-2.*smoothstep(.05,.95,material);
    float m=hash12(floor(vSurface.xy+vec2(.0,37.*vKey)))-.5;
    float phase=vDepth;
    float variance=.024*sin(21.3*vKey);
    float crest=exp2(-max(.0,min(vEdge.x,vEdge.y))*.023);
    float body=smoothstep(.0,1.,.515+side*.082+variance+uFinish.z*(phase-.38)
                          +.32*crest+.19*vAudio.x-.33*material);
    float x=view.x-uEdge.x+.28*(view.y-540.)-.19*vSurface.x+62.*vDepth;
    float spec=exp2(-pow(abs(x/uEdge.y),2.));
    float front=clamp(curve*.25+.58+.17*side,0.,1.);
    body+=spec*(.08+.22*crest)*front;
    body-=uLens.z*vDepth*.28;
    float q=clamp(body+uLens.x*variance,0.,1.);
    vec3 base=mix(uDark,uMid,smoothstep(.0,.63,q));
    base=mix(base,uHot,smoothstep(.57,1.04,q));
    float gleam=(.24+.54*front+.29*spec)*bevel;
    vec3 col=mix(base,uLip,clamp(gleam,0.,1.));
    col+=.047*pow(spec,3.)*crest*(.65+uLens.w);
    float shadow=max(vCover.x,vCover.y);
    float occlusion=(.27*exp2(-max(.0,shadow)*.068)+.13*exp2(-max(.0,shadow)*.018));
    col*=1.-vCover.z*occlusion*(1.-.56*bevel);
    float fiber=fract(vSurface.x*.135);
    float hatch=(smoothstep(.10,.35,fiber)-smoothstep(.66,.86,fiber));
    float prints=1.-smoothstep(.28,.65,fwidth(vSurface.x*.135));
    float smear=1.-smoothstep(.48,5.,sweep);
    if(uIntegration.y>.001){
        // A narrow cut edge with a brushed undercut. Specular width follows
        // the projected normal and the travel of this section in the shutter.
        float reach=exp2(-max(.0,dist)*.064/scale);
        float glancing=exp2(-pow(abs((view.x-uEdge.x+.18*(view.y-540.)+246.*curve)
                                   /max(32.,uEdge.y*.60)),2.));
        float catchlight=light(dist,sweep,scale*.54);
        float line=exp2(-pow(abs((dist/scale-4.1)*.39),2.))*smear;
        float foil=clamp(.17+.75*glancing+.12*vAudio.y,.0,1.);
        vec3 burnish=col*(1.-line*(.128+.104*phase)-reach*.035);
        burnish=mix(burnish,vec3(1.,.945,.851),foil*.84*catchlight);
        burnish+=glancing*reach*vec3(.069,.048,.035);
        burnish+=spec*max(.0,.48-side)*vec3(.031,.020,.012);
        col=mix(col,burnish,uIntegration.y);
    }
    if(uIntegration.z>.001){
        float through=exp2(-max(.0,dist)*.013/scale);
        float thin=exp2(-abs(min(vEdge.x,vEdge.y))*.051);
        float glow=through*(.13+.28*spec+.17*vAudio.x)*(.41+.59*vDepth);
        vec3 translucent=col*mix(vec3(.91,.855,.825),vec3(1.05,1.,.97),smoothstep(.0,.94,material));
        translucent+=uHot*glow+uLip*thin*spec*.104;
        translucent=mix(translucent,vec3(1.,.944,.854),(.21+.26*spec)*bevel);
        col=mix(col,translucent,uIntegration.z);
    }
    col+=m*uEdge.z*(.29+.71*smear)+uFinish.w*(hatch-.5)*prints*(1.-.48*phase)*.134*smear;
    float wire=1.-smoothstep(.38,1.4,dist/max(.35,uFinish.x));
    cover*=mix(uFinish.y,wire,uLens.y);
    cover*=uEdge.w;
    fragColor=vec4(reflectance(col)*cover,cover);
}

