#version 430
in vec2 uv;
in vec3 where,local,shadow;
uniform vec3 lamp,eye;
uniform float samplesize,elements,clock;
uniform sampler2D profile,pulp,depthMap,stone;
out vec4 color;
float noise(float v){return fract(sin(72.68*v+112.13)*1252.7);}
float shade(){
    float sun=0.;
    vec2 r=vec2(.31,.251);
    float depth=shadow.z-.0021;
    for(int j=0;j<9;j++){
        float f=texture(depthMap,shadow.xy+samplesize*r*sqrt(float(j)+.5)*1.3).r;
        sun+=1.-smoothstep(.0012,.012,depth-f);
        r=mat2(-.73737,.67549,-.67549,-.73737)*r;
    }
    return sun/9.;
}
void main(){
    float k=local.x;
    float wall=local.y;
    float row=local.z;
    vec3 N=vec3(0.,1.,0.);
    vec3 V=normalize(eye-where);
    if(wall>.5){
        N=normalize(cross(dFdx(where),dFdy(where)));
        if(dot(N,V)<0.)N=-N;
    }
    vec3 sun=normalize(lamp);
    float power=max(0.,dot(N,sun));
    float specular=pow(max(0.,dot(N,normalize(sun+V))),28.);
    float direct=shade();
    vec4 fibres=texture(pulp,uv*vec2(2.89,1.614))-.5;
    vec4 clay=texture(stone,uv*vec2(1.7,1.03))-.5;
    float stain=.126*fibres.r+.085*fibres.b+.077*clay.r;
    float ply=noise(ceil(row-.09));
    float density=texture(profile,uv).r*elements;
    float lip=(fract(density)-.5);
    float light=smoothstep(.0,.912,k);
    vec3 material=mix(vec3(.402,.012,.008),vec3(.978,.144,.012),smoothstep(.03,.81,k));
    material=mix(material,vec3(1.,.492,.145),.31*smoothstep(.624,.974,k));
    material+=vec3(.098,.071,.019)*(ply-.5);
    material+=vec3(.076,.047,.021)*sin(row*.927);
    float peak=smoothstep(elements-.468,elements-.012,row);
    material=mix(material,vec3(1.,.94,.769),peak);
    material*=1.+stain;
    float warm=.23+.17*k;
    vec3 shadeColor=material*vec3(.61,.43,.32)+vec3(.14,.011,.002);
    shadeColor+=vec3(.19,.132,.096)*wall*power;
    vec3 bright=material*(.66+.48*power+.042*(ply-.5));
    float glint=where.x*.82+where.z*.41+.137*where.y-1.11*(clock-30.06);
    float beam=exp(-glint*glint*9.73);
    vec3 result=mix(shadeColor,bright,direct);
    result*=1.-(.198-.127*peak)*(1.-beam);
    float rim=fract(row+.04);
    float line=smoothstep(.64,.965,rim);
    result+=vec3(.113,.041,.009)*line*wall*direct;
    result+=vec3(.079,.111,.056)*line*wall*direct*beam;
    result+=vec3(.09,.097,.038)*beam*direct;
    result*=1.-.176*wall;
    result+=specular*vec3(.16,.095,.044)*direct;
    result+=vec3(.072,.037,.021)*lip*.83;
    result+=vec3(.062,.025,.004)*wall*(1.-direct);
    color=vec4(result,1.);
}
