#version 430
layout(local_size_x=16,local_size_y=8) in;
layout(rgba32f,binding=0) readonly uniform image2D previous;
layout(rgba32f,binding=1) writeonly uniform image2D updated;
layout(rgba16f,binding=2) writeonly uniform image2D result;
uniform float delta,ratio,clock;
uniform int kind;
const float gravity=5.124;
vec2 velocity(vec4 cell){
    return cell.yz/max(.000413,cell.x);
}
vec3 flux(vec4 a,vec4 b,vec2 n){
    // Outward Lax-Friedrichs flux with a one-sided bed-pressure correction.
    float level=max(a.w,b.w);
    float h=max(.0,a.x+a.w-level);
    float l=max(.0,b.x+b.w-level);
    vec2 va=velocity(a),vb=velocity(b);
    float u=dot(n,va),v=dot(n,vb);
    float c=max(sqrt(gravity*h)+abs(u),sqrt(gravity*l)+abs(v));
    vec3 outflow=vec3(1.,va)*h*(u+c)+vec3(1.,vb)*l*(v-c);
    outflow.yz+=.5*gravity*(l*l-h*h+2.*a.x*a.x)*n;
    return .5*outflow;
}
vec4 readCell(ivec2 q,ivec2 dir){
    ivec2 index=q+dir;
    ivec2 size=imageSize(previous);
    if(any(lessThan(index,ivec2(0)))||any(greaterThanEqual(index,size))){
        vec4 b=imageLoad(previous,q);
        b.yz*=vec2(1.)-2.*abs(vec2(dir));
        return b;
    }
    return imageLoad(previous,index);
}
float sq(float z){return z*z;}
void main(){
    ivec2 q=ivec2(gl_GlobalInvocationID.xy);
    ivec2 size=imageSize(previous);
    if(any(greaterThanEqual(q,size)))return;
    vec4 old=imageLoad(previous,q);
    if(kind==1){
        imageStore(result,q,vec4(old.x+old.w,old.x,velocity(old)));
        return;
    }
    vec2 st=(vec2(q)+.5)/vec2(size);
    float t=clock;
    vec4 e=readCell(q,ivec2(1,0));
    vec4 w=readCell(q,ivec2(-1,0));
    vec4 s=readCell(q,ivec2(0,1));
    vec4 n=readCell(q,ivec2(0,-1));
    if(old.x+e.x+w.x+s.x+n.x<.0000001&&q.x>4&&q.y>4&&q.x<size.x-5&&q.y<size.y-5){
        imageStore(updated,q,old);
        return;
    }
    vec3 derivative=flux(old,e,vec2(1.,0.))+flux(old,w,vec2(-1.,0.))
                  +flux(old,n,vec2(0.,-1.))+flux(old,s,vec2(0.,1.));
    vec3 cell=old.xyz-ratio*derivative;
    cell.x=max(.0,cell.x);
    vec2 v=cell.yz/max(cell.x,.00073);
    v/=1.+delta*(.37+.016/pow(max(.0021,cell.x),1.27));
    float low=1.-smoothstep(.0,.076,abs(st.y-.749)-.071);
    float high=1.-smoothstep(.0,.088,abs(st.y-.238)-.072);
    float discharge=max(low,.9*high*smoothstep(.147,.336,t));
    float later=smoothstep(.37,1.22,t);
    float stage=(.17+.028*t+.106*smoothstep(1.13,1.69,t))*smoothstep(.0,.175,t);
    stage=min(stage,.321);
    float opening=mix(discharge,1.,later);
    float enter=1.-smoothstep(.0,.014,st.x);
    float water=max(.0,stage-old.w);
    float amt=enter*opening*(1.-exp(-delta*116.));
    cell.x=mix(cell.x,water,amt);
    v=mix(v,vec2(1.196,.243*sin(st.y*10.+2.73*t))*(1.-.86*later),amt);
    float north=1.-smoothstep(.0,.012,st.y);
    float south=smoothstep(.989,1.,st.y);
    float offshoot=1.-smoothstep(.009,.094,abs(st.x-.337));
    float offshoot2=1.-smoothstep(.01,.081,abs(st.x-.674));
    float tributary=north*offshoot*smoothstep(.187,.327,t);
    float inlet=south*offshoot2*smoothstep(.413,.628,t);
    float tributaryLevel=water*.969;
    float charge=max(tributary,inlet)*(1.-exp(-delta*136.));
    cell.x=mix(cell.x,tributaryLevel,charge);
    v=mix(v,vec2(.227,(north-south)*1.28)*(1.-.86*later),charge);
    float backfill=smoothstep(1.28,1.675,t);
    float rim=max(max(1.-st.y,st.y),st.x);
    float spill=backfill*smoothstep(.978,.998,rim);
    float tide=max(.0,.29*backfill-old.w);
    cell.x=mix(cell.x,tide,spill*(1.-exp(-delta*28.)));
    float settle=smoothstep(1.49,1.93,t);
    if(cell.x>.0007){
        cell.x=mix(cell.x,water,(1.-exp(-delta*2.4))*settle);
        v*=1.-settle*2.47*delta;
    }
    v*=min(1.,1.735/(length(v)+.0001));
    cell.yz=v*cell.x;
    imageStore(updated,q,vec4(cell,old.w));
}
