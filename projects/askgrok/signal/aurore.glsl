// An editorial cut on the common circle. Two rows open a reading lane.
uniform sampler2D words;
float contour(vec2 q,float row,float h,float softness){
    float bounds=cover(sdBox(q,vec2(307.,h)),1.);
    float d=unpackD(textureLod(words,(q+vec2(352.,row))/vec2(704.,400.),.0).rg)*24.;
    float aa=.767*1080./size.y+softness;
    return ss(aa,-aa,d)*bounds;
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 ivory=vec3(.983,.981,.977);
    vec3 white=vec3(.982,.985,.99);
    float t=ss(109.,139.,f);
    vec3 base=mix(ivory,white,.48+.4*t);
    float center=gauss((p+vec2(.0,28.))/vec2(653.,483.));
    vec3 col=base-.035*(1.-center)+.022*center;
    col=mix(col,vec3(.961),ss(189.,216.,f));
    float pre=ss(124.,135.,f);
    float settle=curve(137.,157.,f,1.96);
    float second=ss(136.,151.,f);
    float cut1=ss(184.,194.,f);
    float cut2=ss(183.,191.,f);
    float breathe=1.05-.036*ss(123.,143.,f)+.008*ss(161.,182.,f);
    vec2 q=p/breathe;
    vec2 lhs=q+vec2(224.4*settle,8.666*settle);
    vec2 rhs=q-vec2(193.3+224.4*(1.-settle)+14.*(1.-second),.0);
    lhs.y+=24.*cut1-14.*(1.-pre);
    rhs.y+=24.*cut2-14.*(1.-second);
    float a=pre*(1.-cut1);
    float b=second*(1.-cut2);
    float left=contour(lhs,224.,51.,3.8*(1.-a))*a;
    float right=contour(rhs,341.,55.,4.7*(1.-b))*b;
    vec3 pigment=vec3(.055,.058,.065);
    col=mix(col,pigment,max(left,right));
    col+=.0043*(grain(gl_FragCoord.xy)-.5);
    fragColor=vec4(col,1.);
}