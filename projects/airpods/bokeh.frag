#version 430
in vec2 uv;
out vec4 outColor;
uniform sampler2D src;
uniform float aperture,focus,boost,silence,minimum,depthFilter;
void main(){
    vec2 p=(uv-.5)*vec2(1.7777778,1.);
    float sweep=length(p)-silence;
    float glass=exp(-abs(sweep)*53.);
    vec2 q=uv+.025*(uv-.5)*glass;
    vec4 c=textureLod(src,q,0.);
    if(depthFilter>.0){
        // Estimate the depth through the lens footprint near a hard occluder.
        // Adjacent towers can differ by twenty pixels of defocus.
        float tap=clamp(log2(aperture*.75),.18,3.98);
        float depth=textureLod(src,q,tap).a;
        float blendDepth=mix(c.a,depth,.89);
        c.a=mix(c.a,blendDepth,depthFilter);
    }
    vec3 quiet=vec3(.0012,.0014,.0022)*exp(-dot(p,p)*3.1);
    float blur=aperture*(minimum+min(1.38,abs(1.-focus/max(c.a,.001))));
    if(blur<.51){outColor=vec4(mix(quiet,c.rgb,smoothstep(-.032,.048,sweep)),1.);return;}
    vec2 h=1./vec2(textureSize(src,0));
    vec3 acc=vec3(.0);
    float v=.0;
    float lod=clamp(log2(blur*.45),0.,3.85);
    for(int i=0;i<32;i++){
        float f=float(i)+.5;
        float a=f*2.39996323;
        vec2 st=q+vec2(cos(a)*.95,sin(a)*1.12)*sqrt(f/32.)*h*blur;
        vec3 col=textureLod(src,st,lod).rgb;
        float weight=mix(1.,boost,smoothstep(.15,.83,max(col.r,max(col.b,col.g))));
        v+=weight;
        acc+=col*weight;
    }
    vec3 col=mix(c.rgb,acc/v,smoothstep(.51,1.32,blur));
    outColor=vec4(mix(quiet,col,smoothstep(-.032,.048,sweep)),1.);
}
