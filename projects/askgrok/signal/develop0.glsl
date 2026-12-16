uniform sampler2D print0;
void main(){
    vec4 h=textureLod(print0,st,.0);
    vec3 linear0=h.rgb/max(.001,h.a);
    vec3 g=2.*linear0/(.34+sqrt(.1156+2.64*linear0));
    // Dither only the sub-code aperture, leaving quiet patches clean.
    float a=fract(52.982*.999*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
    fragColor=vec4(g+.00273*a,1.);
}
