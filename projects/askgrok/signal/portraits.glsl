// Static native profile art in a moving interface. Rays across the varnish respond to camera position.
uniform sampler2D faces;
uniform sampler2D palette;
in vec3 axes;
in vec4 cues;
in vec4 params;
in vec3 front;
vec4 fieldAt(vec2 q,float id){
    vec2 grid=vec2(mod(id,4.),floor(id*.25));
    vec2 xy=.753*q+.5;
    return textureLod(faces,(grid+clamp(xy,.002,.998))*.25,0.);
}
float maskAt(vec2 q,float id){
    return unpackD(fieldAt(q,id).rg)*.5+length(q-clamp(q,-.66,.66));
}
void main(){
    float opacity=params.x;
    float blur=params.y;
    float depth=axes.x;
    float pitch=axes.y;
    float span=params.w/max(.005,pitch);
    vec2 q=st-.5;
    if(max(abs(q.x),abs(q.y))>.855 || opacity<.0005)discard;
    float id=floor(params.z+.5);
    vec4 field=fieldAt(q,id);
    float d=unpackD(field.rg)*.5+length(q-clamp(q,-.66,.66));
    float pupil=unpackD(field.ba)*.2;
    float pitchBlur=blur/span;
    float aa=max(fwidth(d)*.82,1.19*pitchBlur);
    float aa2=max(fwidth(pupil)*.74+1.e-5,1.19*pitchBlur);
    vec3 base=texelFetch(palette,ivec2(int(id),0),0).rgb;
    float contact=ss(109.,127.,frame)*ss(214.,186.,frame);
    float alpha=ss(aa,-aa,d);
    float fill=ss(aa2,-aa2,pupil);
    float side=ss(216.,189.,frame);
    // Frosted pigment with a narrow polished edge. The native contour is the
    // terminator. All apparent depth is inside the original footprint.
    vec2 h=(gl_FragCoord.xy/size-.5)*vec2(1.,.563);
    vec3 incoming=normalize(vec3(h,-.883));
    float high=ss(.07,-.29,q.y);
    float baseLight=dot(q,vec2(.165,-.951));
    vec3 ink=base*(1.+(.102*baseLight-.047*dot(q,q))*side);
    float lamp=bell(q.y+.39-.3*q.x,.174)*bell(q.x+.12,.51);
    float glint=bell(q.x+.17*q.y+.426-.712*cues.x,.129);
    float panel=bell(h.x-h.y*.35+.672-.0287*(frame-133.),.069);
    ink+=(.048*lamp+.044*cues.y*high+.075*panel+.048*glint*cues.x)*side*(one-.5*base);
    float radius=.0326+.0136*cues.x;
    float rim=ss(-radius,.003,d);
    vec2 g=vec2(dFdx(d),dFdy(d));
    if(rim>.0&&side>.0){
        vec3 right=normalize(vec3(g,3.e-9)-front*dot(vec3(g,0.),front));
        float angle=HPI*ss(-radius,.009,d);
        vec3 n=normalize(front*cos(angle)+right*sin(angle));
        vec3 ref=reflect(incoming,n);
        float whiteBox=bell(dot(ref,vec3(.75,.44,.47))-.92,.147);
        float window=bell(dot(ref,vec3(-.57,-.77,.24))-.94,.159);
        float line=bell(ref.x+.26*ref.z+.317,.075);
        vec3 strip=vec3(.931,.982,1.)*window+vec3(1.,.939,.859)*whiteBox*.56+ice*.71*line;
        vec3 spin=ink*(.927-.049*right.y)+(.226+.233*cues.x+.142*panel)*strip;
        ink=mix(ink,spin,side*rim);
    }
    ink-=.018*airy(pupil-.004,.007)*ss(.0,-.013,d)*side*(1.-fill);
    ink=mix(ink,one,fill);
    float offset=maskAt(q+vec2(.031,-.052),id);
    float edge=maskAt(q+vec2(.007,-.021),id);
    float shadow=.102*bell(max(.0,offset),.086)+.085*bell(max(.0,edge),.021);
    shadow*=contact*ss(.256,.135,offset)*(1.-alpha);
    vec4 print=vec4(ink,1.)*alpha+vec4(.45*base+.104,1.)*shadow;
    fragColor=print*opacity;
}
