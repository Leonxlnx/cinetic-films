uniform sampler2D previous;
uniform sampler2D registered;
vec3 bright(vec2 p){
    vec3 lavender=vec3(.959,.958,.985)-.097*vec3(.86,1.,.04)*gauss((p+vec2(256.,-356.))/vec2(739.,478.));
    lavender-=.087*vec3(.72,.99,.0)*gauss((p-vec2(631.,-182.))/vec2(810.,459.));
    lavender+=.092*gauss((p+vec2(84.,124.))/vec2(362.,301.));
    return min(lavender,one);
}
vec4 locate(float f){
    float s=clamp(4.*(f-688.),.0,191.);
    return mix(texelFetch(registered,ivec2(int(s),0),0),texelFetch(registered,ivec2(int(s)+1,0),0),fract(s));
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec2 key=locate(f).xy;
    vec2 view=p-key;
    vec3 cold=vec3(.466,.262,.959);
    vec3 former=textureLod(previous,st,.0).rgb;
    float matched=bell(f-700.5,2.526);
    float x=469.-895.*sm(699.,716.,f);
    vec2 axis=p-vec2(x,2.);
    float roll=win(699.,704.,707.,714.,f);
    vec3 sky=bright(p);
    vec3 col=mix(former,sky,ss(719.,723.,f));
    col+=.11*ice*matched*gauss(p/vec2(466.,102.));
    col+=.088*roll*gauss(axis/vec2(71.,149.))*vec3(.716,.83,.974);
    col=mix(col,vec3(.972,.971,.993)+.048*gauss(p/vec2(721.,221.)),ss(736.,765.,f));
    // Blue hour. The actual field becomes the light at the top of the campaign graphic.
    float fall=ss(787.,810.,f-3.1*cos(3.1*st.x)-7.2*st.y);
    vec3 navy=vec3(.023,.037,.089);
    navy+=vec3(.086,.048,.193)*gauss((p+vec2(290.,-412.))/vec2(729.,437.));
    navy+=vec3(.014,.081,.217)*gauss((p-vec2(265.,247.))/vec2(713.,311.));
    navy+=.082*ice*gauss((p-vec2(-532.,102.))/vec2(529.,526.));
    navy+=.16*vec3(.069,.51,.73)*gauss((p-vec2(-10.,302.))/vec2(602.,167.))*ss(810.,857.,f);
    col=mix(col,navy,fall);
    fragColor=vec4(col,1.);
}
