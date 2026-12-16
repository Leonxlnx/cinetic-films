float sat(float v){return clamp(v,0.,1.);}
float ease(float a,float b,float x){float v=sat((x-a)/(b-a));return v*v*(3.-2.*v);}
vec3 power(vec3 rgb){return pow(max(vec3(.0),rgb),vec3(2.2));}
vec3 spectrum(float q){
 vec3 blue=vec3(.075,.514,1.);
 vec3 violet=vec3(.47,.32,.985);
 vec3 pink=vec3(.94,.24,.653);
 vec3 red=vec3(1.,.276,.292);
 vec3 amber=vec3(1.,.599,.164);
 vec3 c=mix(blue,violet,ease(.0,.27,q));
 c=mix(c,pink,ease(.23,.59,q));
 c=mix(c,red,ease(.53,.82,q));
 c=mix(c,amber,ease(.77,1.,q));
 return power(c);
}
float bell(float x){return exp(-x*x);}
