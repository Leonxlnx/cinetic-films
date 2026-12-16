#version 430
in vec2 uv;
in vec3 where,surface;
uniform sampler2DArray cases;
uniform sampler2D pulp;
uniform float clock,fx,openness,closeUp;
flat in int which;
out vec4 color;
void main(){
    if(surface.y<.001||abs(surface.x)>1.59)discard;
    vec2 q=vec2(uv.x,surface.z+.5);
    float a=surface.x;
    vec2 delta=min(q,1.-q);
    float v=delta.y;
    if(which==0){
        vec2 p=(abs(q-.5)-.5)*vec2(242.,39.);
        float r=8.*(1.-openness);
        if(length(max(vec2(0.),p+r))>r+.001)discard;
    }
    vec3 N=normalize(cross(dFdy(where),dFdx(where)));
    vec3 V=normalize(vec3(0.,0.,2740.)-where);
    if(dot(V,N)<.0)discard;
    vec3 lamp=normalize(vec3(-.72,-.74,1.16));
    float light=max(.0,dot(N,lamp));
    float gloss=pow(max(0.,dot(N,normalize(lamp+V))),17.);
    float fold=exp(-v*78.);
    vec4 fibres=texture(pulp,q*vec2(2.24,.683))-.5;
    vec3 face=texture(cases,vec3(q,float(which))).rgb;
    float seam=max(.0,.63-223.*v);
    vec3 mat=face*(.45+.568*light-.31*fold-.16*seam);
    mat+=vec3(.195,.143,.087)*gloss;
    mat+=vec3(.055,.041,.027)*(fibres.r+.38*fibres.b);
    mat=mix(mat,vec3(1.,.84,.61),exp(-abs(v-.008)*256.)*.53);
    mat=mix(mat,vec3(.13,.027,.009),seam*.85);
    float room=fx;
    vec3 finalColor=mix(face,mat,room);
    color=vec4(finalColor,1.);
}
