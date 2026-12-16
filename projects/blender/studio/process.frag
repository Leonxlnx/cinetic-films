#version 330
// SHARED
in vec2 uv;
uniform sampler2D source;
uniform sampler2D depths;
uniform sampler2D graphics;
uniform int uiActive;
uniform float edgeWidth, aperture, focalPlane, cavity, weight, press;
uniform vec3 accent;
uniform float ridge;
uniform int samples;
out vec4 outColor;
float sampleZ(vec2 at){return sceneDepth(texture(depths,at).x);}
float localContact(float z,vec2 offset,float width){
    float a=z-sampleZ(uv+offset);
    float b=z-sampleZ(uv-offset);
    // Opposed samples cancel gradients on a tilted surface. Large depth
    // discontinuities outside the contact radius contribute no false halo.
    float falloff=inside(max(abs(a),abs(b)),width*5.,width*3.);
    return sat((a+b)/width*.8-.075)*falloff;
}
float ambient(float z){
    float rad=clamp(2.2*focal/z,2.*sx,22.*sx);
    float world=rad*z/focal;
    vec2 d=vec2(.98480775,.17364818)*rad/res;
    vec2 alt=vec2(-.17364818,.98480775)*rad/res;
    float occ=localContact(z,d,world)+localContact(z,alt,world);
    occ+=localContact(z,(d+alt)*.234,.33*world);
    occ+=localContact(z,(d-alt)*.234,.33*world);
    return 1.-min(.47,occ*.127*cavity);
}
float ridgeAt(float z,vec2 offset,float width){
    float a=(sampleZ(uv+offset)-z)/width;
    float b=(sampleZ(uv-offset)-z)/width;
    // A depth gradient on a continuous surface cancels between opposed
    // taps. Preserve the edge between two adjacent pieces at slider scale.
    float valley=smoothstep(.22,2.1,-a-b);
    float crest=smoothstep(.14,1.58,a+b)*(1.-smoothstep(2.2,5.6,max(a,b)));
    float seam=smoothstep(2.,5.,max(a,b));
    float bed=smoothstep(1.7,4.7,max(-a,-b));
    return clamp(-.15*valley-.15*seam-.071*bed+.126*crest,-.25,.126);
}
float feature(float z){
    float rad=max(1.,1.16*sx*uiScale);
    float world=rad*z/focal;
    vec2 d=vec2(1.,0.)*rad/res;
    vec2 e=vec2(0.,1.)*rad/res;
    float v=.33*(ridgeAt(z,d,world)+ridgeAt(z,e,world));
    v+=.17*(ridgeAt(z,.71*(d+e),world)+ridgeAt(z,.71*(d-e),world));
    return 1.+v*ridge;
}
vec3 glassFocus(vec3 c,float z){
    float radius=sx*min(17.,abs(1.-focalPlane/z)*aperture);
    if(radius<.57)return c;
    float w=1.;
    vec3 sum=c*c;
    vec2 p=vec2(.98,.199);
    float denom=float(max(1,samples));
    for(int i=0;i<32;++i){
        if(i>=samples)break;
        vec2 d=p*sqrt((float(i)+.5)/denom)*radius/res;
        vec2 pos=uv+d;
        float nz=sampleZ(pos);
        float q=nz<z-3.?sat(abs(1.-focalPlane/nz)*aperture*sx/radius):1.;
        vec3 col=texture(source,pos).rgb;
        q*=.72+.61*luminance(col)*luminance(col);
        sum+=col*col*q;
        w+=q;
        p=mat2(-.73737,.67549,-.67549,-.73737)*p;
    }
    return sqrt(max(vec3(0.),sum/w));
}
float border(float center){
    vec2 x=vec2(edgeWidth/res.x,0.);
    vec2 y=vec2(0.,edgeWidth/res.y);
    float hi=max(max(texture(source,uv+x).a,texture(source,uv-x).a),
                 max(texture(source,uv+y).a,texture(source,uv-y).a));
    float lo=min(min(texture(source,uv+x).a,texture(source,uv-x).a),
                 min(texture(source,uv+y).a,texture(source,uv-y).a));
    float rim=smoothstep(.35,.68,hi);
    float coverage=1.-smoothstep(.38,.72,lo);
    float inner=step(.51,center);
    return rim*coverage*mix(1.,.79,inner);
}
void main(){
    vec4 raw=texture(source,uv);
    vec3 c=raw.rgb;
    float z=sampleZ(uv);
    if(cavity>0. && raw.a>.13)c*=ambient(z);
    if(ridge>0. && raw.a>.13)c*=feature(z);
    if(aperture>0.)c=glassFocus(c,z);
    if(edgeWidth>.015){
        float line=border(raw.a);
        c=mix(c,accent,line*sat(edgeWidth+.27));
    }
    if(press>0.)c+=vec3(.88,.91,.98)*press;
    if(uiActive>0){
        vec4 g=texture(graphics,uv);
        c=c*(1.-g.a)+g.rgb;
    }
    outColor=vec4(c,1.)*weight;
}
