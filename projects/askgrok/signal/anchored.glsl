// The revised draft has three successive scales. Carry the exact same contact from
// the highlighted subject through the button to the center of the draft in the app.
float approach(float f){return 1.-curve(1897.,1920.,f,1.77);}
float station(float f){return 2.344+1.986*approach(f);}
vec2 proposal(float f){
    float h=approach(f);
    return mix(vec2(-164.08,-4.4339),vec2(-238.61,81.412),h);
}
vec2 scopeOfEdit(float f){
    vec2 button=vec2(318.,165.+338.*148./960.);
    return button-proposal(f)/station(f);
}
