uniform highp sampler2D capture;
uniform highp sampler2D depthAtlas;
out vec4 fragColor;
#ifndef BROWSER
uniform vec4 iris;
uniform vec4 orbit;
uniform float dusk;
uniform float integration;
#endif

const mat2 goldenStep=mat2(-.737368879,.67549029,-.67549029,-.737368879);

vec2 coords(vec2 xy){
    vec2 lo=max(vec2(.5),sheet.xy+.5);
    vec2 hi=min(size-.5,sheet.xy+sheet.zw-.5);
    return clamp(xy,lo,hi)/size;
}
vec4 readAt(vec2 xy){return texture(capture,coords(xy));}

float distanceAt(vec2 xy){
    // Invert the same homogeneous perspective as project(). Zero is the
    // target plane, positive depth means the surface is nearer to the eye.
    float p=texture(depthAtlas,coords(xy)).r;
    float depth=2.*p-1.;
    return lens.z*(1.-lens.z/(lens.z-3.5*depth));
}

float slope(float a,float b){return abs(a)<abs(b)?a:-b;}
float creases(vec2 pt,float z){
    float px=2.*lens.x/sheet.w*max(.5,1.-z/lens.z);
    const vec2 dp=vec2(1.,0.);
    vec2 gradient=vec2(slope(distanceAt(pt+dp)-z,distanceAt(pt-dp)-z),
                       slope(distanceAt(pt+dp.yx)-z,distanceAt(pt-dp.yx)-z));
    float normalScale=px*inversesqrt(sq(px)+dot(gradient,gradient));
    float dark=0.;
    #if defined(HIGH_QUALITY)
      const int count=15;
    #else
      const int count=6;
    #endif
    // Estimate a small horizon around the contact. Reject distant lids.
    vec2 direction=vec2(.78,-.6258);
    float radius=clamp(.092/px,9.,56.);
    for(int k=0;k<count;k++){
        float f=(float(k)+.4)/float(count);
        float r=2.+f*f*radius;
        direction=goldenStep*direction;
        vec2 shiftPixels=round(r*direction);
        float dz=distanceAt(pt+shiftPixels)-z;
        float range=sq(dz)+sq(r*px);
        float alt=(dz-dot(gradient,shiftPixels))*normalScale*inversesqrt(max(range,.0000001));
        dark+=sat(alt-.142)*(1.-smoothstep(.0008,.029,range));
    }
    return sat(dark/float(count));
}

vec3 toDisplay(vec3 c){
    // Preserve rose hue while keeping detail in the white rim.
    vec3 rgb=max(c,vec3(0.));
    vec3 k=max(rgb-.59,vec3(0.));
    rgb=min(rgb,vec3(.59))+.445*(vec3(1.)-exp(-2.27*k));
    return mix(12.92*rgb,1.055*pow(rgb,vec3(1./2.4))-.055,step(vec3(.0031308),rgb));
}

vec4 recordDisplay(vec3 color,float coverage){
    #ifndef BROWSER
    if(integration>0.){
        vec3 u=clamp(color,0.,1.);
        vec3 light=mix(u/12.92,pow((u+.055)/1.055,vec3(2.4)),step(vec3(.04045),u));
        return vec4(light*coverage,coverage)*integration;
    }
    #endif
    return vec4(color*coverage,coverage);
}

void main(){
    vec2 point=gl_FragCoord.xy;
    vec2 uv=uvBox();
    vec4 center=readAt(point);
    float target=shift.z;
    float aperture=shift.w*sheet.w/1080.;
    bool filled=center.a>.001;
    float focal=filled?distanceAt(point):-3.;
    float radius=min(27.,sat((abs(focal-target)-.052)/1.048)*aperture);
    #ifdef HIGH_QUALITY
      if(!filled&&radius>2.&&aperture>5.){
        // A foreground blade spreads over distant foliage at a defocused
        // silhouette. Use four cheap candidates before the denser gather.
        float nearZ=-3.;
        vec2 d=vec2(.761,.343)*radius;
        for(int i=0;i<10;i++){
            nearZ=max(nearZ,distanceAt(point+d));
            d=goldenStep*d;
        }
        if(nearZ>-1.45){
            focal=nearZ;
            filled=true;
            radius=min(27.,sat((abs(focal-target)-.052)/1.048)*aperture);
        }
      }
    #endif
    vec4 fg=center;
    if(radius>.44&&filled){
        vec2 axis=vec2(.975,.222);
        #ifdef HIGH_QUALITY
        const int steps=46;
        #else
        const int steps=11;
        #endif
        vec4 sum=center;
        float weight=1.;
        for(int i=1;i<=steps;i++){
            float r=sqrt(float(i)/float(steps));
            axis=goldenStep*axis;
            vec2 tap=point+axis*r*radius;
            vec4 value=readAt(tap);
            float here=distanceAt(tap);
            float same=1.-smoothstep(.04,.27,abs(focal-here));
            float cutoff=1.-smoothstep(.26,.65,here-focal);
            float w=value.a<.0005?.82:mix(.16,1.,same)*cutoff;
            sum+=value*w;
            weight+=w;
        }
        fg=sum/weight;
    }
    vec3 lit=fg.rgb/max(fg.a,.0001);
    if(center.a>.85&&exhibit.x<.5){
        float crease=creases(point,focal);
        lit*=exp(-vec3(1.13,1.46,1.62)*crease);
    }
    float vig=1.-.137*dot(uv-.5,uv-.5);
    vec3 display=toDisplay(lit*vig);
    float grain=(h2(point)-.5)*.00396;
    display+=grain;
    if(reveal.w>.5){
        // Premultiplied RGBA for desktop compositing only.
        fragColor=recordDisplay(display,fg.a);
        return;
    }
    float carrier=1.;
    if(fg.a<.99999){
        vec3 behind=vec3(1.);
        if(reveal.z<.999){
            behind=toDisplay(pondColor(uv)*vig)+grain;
            behind=mix(behind,vec3(1.),reveal.z);
            #ifndef BROWSER
            if(develop.z>.5){
                // Aqueous ink climbing the paper from the foot of the
                // stem. A narrow, dark wet meniscus heads a broader wash.
                float u=uv.x-.5,v=uv.y;
                float coarse=.095*(fog2(uv*vec2(4.,2.)+13.)-.5);
                float vein=.046*(fog2(uv*vec2(16.,7.))-.5);
                vein+=.017*(fog2(uv*vec2(47.,21.))-.5)+.0036*(fog2(uv*88.)-.5);
                float padding=.174+.624*v+.095*abs(u)+.081*u;
                float stalk=.16*exp(-47.*sq(u-.034+.391*v))*(1.-smoothstep(.0,.439,v));
                float crest=.113*exp(-12.*sq(u+.173+.155*v));
                float capillary=.048*cos(11.*u+v*1.6)+.017*sin(17.*u+v*4.2);
                float advance=padding-stalk-crest*smoothstep(.04,.326,v)+capillary+coarse+vein;
                float age=develop.x-advance;
                float aa=max(.00095,1.05/sheet.w+.21*abs(develop.y));
                float tinted=smoothstep(-aa,aa,age);
                vec3 wash=mix(behind,vec3(.856,.912,.818),.261*exp(-1772.*sq(age-.019)));
                wash*=1.-.343*exp(-1.*sq(age/(.0038+aa)));
                behind=mix(vec3(1.),wash,tinted);
            }
            if(windowBox.x>.0001){
                float arc=abs(uv.x-.5)-windowBox.x;
                if(windowBox.y>.0){
                    float direction=sign(uv.x-.5);
                    float v=uv.y+.041*direction;
                    float a=3.12*v+windowBox.z*.36;
                    float noise=fog2(vec2(v*7.,sin(a)))+.41*fog2(vec2(v*23.,cos(a*1.59)));
                    float surge=.146*exp(-10.*sq(v-.511))+.044*(noise-.76);
                    arc-=windowBox.y*(surge+.014*sin(14.*v+direction));
                    float film=exp(-785.*abs(arc));
                    behind+=film*windowBox.y*vec3(.11,.18,.12);
                }
                float aa=max(.0004,1./sheet.z)+windowBox.w;
                carrier=1.-smoothstep(-aa,aa,arc);
                behind=mix(vec3(1.),behind,carrier);
            }
            #endif
        }
        display=mix(behind,display,fg.a);
    }
    #ifndef BROWSER
    if(dusk>.0001){
        float shade=.71*sat((.35-uv.y)/.35)*dusk;
        if(windowBox.x>.0001)shade*=mix(carrier,1.,fg.a);
        display=mix(display,vec3(4.,17.,13.)/255.,shade);
    }
    if(iris.z>.001){
        // The circular opening outruns the handle. Integrate its true
        // travel and changing contour with a separate optical shutter.
        vec2 screen=vec2(point.x,size.y-point.y)*(1080./size.y);
        float edge=length(screen-iris.xy)-iris.z;
        float limit=.028*iris.z+.5*iris.w*(abs(orbit.z)+length(orbit.xy))+8.;
        if(edge>limit){fragColor=vec4(1.);return;}
        if(edge< -limit){fragColor=vec4(display,1.);return;}
        float opacity=0.;
        float glint=0.;
        float aa=max(.81,1080./size.y)+abs(orbit.z)*iris.w*.051;
        const int slices=11;
        for(int i=0;i<slices;i++){
            float dt=((float(i)+.5)/float(slices)-.5)*iris.w;
            vec2 q=screen-iris.xy-orbit.xy*dt;
            float angle=atan(q.y,q.x);
            float f=orbit.w+dt;
            float r=(iris.z+dt*orbit.z)*(1.+.0142*cos(5.*angle+f*.102)+.0065*sin(11.*angle-f*.133));
            float d=length(q)-r;
            float cover=1.-smoothstep(-aa,aa,d);
            opacity+=cover;
            glint+=exp(-.136*sq(d+1.6))*cover;
        }
        float weight=glint/max(.0001,opacity);
        display=mix(display,vec3(.859,.946,.876),weight*.58);
        fragColor=vec4(mix(vec3(1.),display,opacity/float(slices)),1.);
        return;
    }
    #endif
    fragColor=recordDisplay(display,1.);
}
