uniform sampler3D presence[4];
uniform vec3 occCenter[4],occExtent[4];
uniform mat4 toLocal[4];
uniform ivec4 activeObject;
uniform float contactGain;

// XYZ represent cosine-weighted diffuse, direct key and specular visibility.
// The same shape can occlude the light card but leave a reflection visible.
vec3 contact(vec3 p,vec3 n,vec3 l,vec3 r,int self){
    vec3 clear=vec3(1.);
    if(contactGain<.001)return clear;
    for(int k=0;k<4;k++){
        if(k==self||activeObject[k]==0)continue;
        mat4 lookup=toLocal[k];
        vec3 q=(lookup*vec4(p,1.)).xyz-occCenter[k];
        vec3 margin=occExtent[k]*.5-abs(q);
        float edge=min(margin.x,min(margin.y,margin.z));
        if(edge<.001)continue;
        float falloff=smoothstep(.0,.48,edge);
        vec4 pack=textureLod(presence[k],q/occExtent[k]+.5,0.);
        vec3 moment=transpose(mat3(lookup))*((pack.xyz*255.-128.)/496.);
        vec3 strength=pack.www+vec3(dot(moment,n)*2.,dot(moment,l)*3.1,dot(moment,r)*3.25);
        strength=clamp(strength,.0,1.);
        strength.y*=.19+.81*min(1.,2.*strength.x);
        clear*=max(vec3(.073),1.-strength*vec3(.69,.65,.89)*falloff*contactGain);
    }
    return clear;
}
