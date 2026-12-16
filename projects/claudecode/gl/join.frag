#version 330
// All transition masks are defined by a known UI coordinate in the shot.
in vec2 vPoint;
out vec4 fragColor;
uniform sampler2D uPast,uNew;
uniform sampler2D uProfile;
uniform vec4 uLine;
uniform vec4 uType;
uniform vec4 uBend;
uniform vec4 uAdvance; // centre motion and half-size change over the shutter
const vec2 size=vec2(1920.,1080.);
float footprint(float x,float edge){
    float v=clamp(.5+.5*x/edge,.0,1.);
    return 2.*edge*v*v*v*(1.-.5*v)+max(.0,x-edge);
}
float cumulative(float x,float scale){
    return sign(x)*(1.-exp2(-abs(x)*scale))/(.69314718*scale);
}
float brushed(float x,float scale,float width){
    if(width<.15)return exp2(-abs(x)*scale);
    return (cumulative(x+.5*width,scale)-cumulative(x-.5*width,scale))/width;
}
float printArea(float dist,float span,float sweep){
    if(sweep<.15 || abs(dist)>=span+sweep*.5)
        return 1.-smoothstep(-span,span,dist);
    return clamp((footprint(-dist+.5*sweep,span)-footprint(-dist-.5*sweep,span))/sweep,.0,1.);
}
void main(){
    vec2 uv=vPoint/size, from=vPoint-uLine.xy;
    if(uType.x>7.5){
        // Average a short run of separate shutter intervals in light space.
        // Keep it independent of the motion mask used by the normal edit.
        vec3 older=texture(uPast,uv).rgb;
        vec3 newer=texture(uNew,uv).rgb;
        fragColor=vec4(sqrt(mix(older*older,newer*newer,uLine.z)),1.);
        return;
    }
    vec2 normal=vec2(cos(uType.y),sin(uType.y));
    float rt=dot(from,normal);
    float crossAt=dot(from,vec2(-normal.y,normal.x));
    float k=uType.x;
    float dist=rt-uLine.z;
    float sweep=abs(dot(uAdvance.xy,normal)+uAdvance.z);
    float span=max(.45,uLine.w);
    float area=-1.;
    vec2 dir=normal;
    if(k<.5) {
        // A spreading cut runs out from the playhead.
        dist=abs(rt)-uLine.z;
        dir=normal*sign(rt);
        sweep=abs(dot(uAdvance.xy,dir)+uAdvance.z);
    }else if(k<1.5){
        dist=rt-uLine.z;
    }else if(k<2.5){
        dist=length(from)-uLine.z;
        dir=normalize(from+vec2(.0001));
    }else if(k<3.5){
        vec2 box=abs(from)-vec2(uLine.z,uBend.y)+uBend.z;
        dist=length(max(box,vec2(0.)))+min(max(box.x,box.y),0.)-uBend.z;
        vec2 face=box.x>box.y?vec2(1.,.0):vec2(.0,1.);
        if(max(box.x,box.y)>.001)face=normalize(max(vec2(.0),box));
        vec2 speed=sign(from)*uAdvance.xy+uAdvance.zw;
        sweep=abs(dot(face,speed));
        dir=sign(from)*face;
        // The intersection is exposed only when both axes have opened.
        // Integrating a single closest face would notch a fast narrow stripe.
        float corner=dist-(max(box.x,box.y)-uBend.z);
        vec2 extent=box-uBend.z+corner;
        vec2 paint=vec2(printArea(extent.x,span,abs(speed.x)),printArea(extent.y,span,abs(speed.y)));
        area=min(paint.x,paint.y);
        if(speed.x*speed.y<-.01)area=max(.0,paint.x+paint.y-1.);
    }else if(k<4.5){
        dist=abs(rt)-uLine.z-uBend.y*crossAt*crossAt*.001;
        dir=normal*sign(rt);
    }else{
        // The exact insertion stroke, vertical even before the field is wide.
        // Bleed a printed peak across the edge as its stock fills in.
        float s=abs(rt);
        vec3 front=texture(uNew,uv).rgb;
        float paper=dot(front,vec3(.27,.65,.08));
        float bare=(1.-smoothstep(.56,.94,paper))*float(abs(crossAt)<uBend.y-15.);
        float press=smoothstep(10.,162.,s);
        float depth=s-uLine.z-uBend.z*bare*press;
        if(k<5.5){
            float radius=clamp(uLine.z*.13,0.,15.);
            vec2 box=vec2(depth,abs(crossAt)-uBend.y)+radius;
            dist=length(max(box,vec2(0.)))+min(max(box.x,box.y),0.)-radius;
        }else if(k<6.5){
            float f=(crossAt+224.)/740.;
            dist=max(depth+uBend.w*press*f*f,abs(crossAt)-uBend.y);
        }else{
            float u=(vPoint.x-160.)/1600.;
            vec2 levels=textureLod(uProfile,vec2(clamp(u,.0,1.),.24),0.).rg;
            float reach=(crossAt<16.?levels.x:levels.y)*201.;
            float lag=max(.0,abs(crossAt-16.)-reach);
            float relation=(1.-exp2(-lag*.021))*.734;
            dist=max(depth+uBend.w*press*relation,abs(crossAt)-uBend.y);
        }
        dir=normal*sign(rt);
        vec2 crossDir=sign(crossAt)*vec2(-normal.y,normal.x);
        float sideSpeed=abs(dot(uAdvance.xy,dir)+uAdvance.z);
        float capSpeed=abs(dot(uAdvance.xy,crossDir)+uAdvance.w);
        sweep=dist>abs(crossAt)-uBend.y+.01 ? sideSpeed : capSpeed;
    }
    float p=area>=.0?area:printArea(dist,span,sweep);
    float lip=brushed(dist,.095,sweep);
    float shadow=brushed(dist,.015,sweep);
    float narrow=brushed(dist,.5,sweep);
    vec2 off=dir*uBend.x*shadow/size;
    vec3 last=texture(uPast,uv+off).rgb;
    vec3 next=texture(uNew,uv-off*.42).rgb;
    last*=1.-uType.z*shadow;
    next*=1.-.17*uType.z*shadow;
    vec3 col=mix(last,next,p);
    col+=uType.w*(.48*lip+.52*narrow)*vec3(1.,.73,.54);
    fragColor=vec4(col,1.);
}

