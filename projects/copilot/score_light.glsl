// The neighboring ink reflects at grazing incidence on the fold.
// The contact starts under the key and finishes on the violet return.
vec3 exchange(vec3 ink,float x,float y,float group,float normal){
    float sec=time*60.;
    float seat=1.003-.20*smoothstep(-7.,21.,sec)-.82*smoothstep(22.,69.,sec);
    float roll=1.-smoothstep(68.,88.,sec);
    float engage=smoothstep(18.,39.,sec)*roll;
    float tone=exp(-pow(abs((group-.41666667)*11.3),2.));
    float path=side<0. ? seat : max(.0,-seat)+.797*smoothstep(62.,84.,sec);
    float lead=side<0. ? 1.-smoothstep(67.,72.,sec) : smoothstep(57.,68.,sec);
    float d=y-path+.089*(x-.74872)*side;
    float along=bell(9.7*d);
    float halo=bell(3.2*d);
    float aa=max(.0006,fwidth(x));
    float rail=1.-smoothstep(.004,.012+aa,abs(x-.74872));
    float edge=max(rail,.43*bell(abs(x-.74872)*21.));
    float back=smoothstep(.62,.85,x);
    float slope=mix(1.,.51,smoothstep(.03,1.,abs(normal)));
    float zone=lead*tone*engage;
    float gain=slope*zone*(.21*back*halo+.64*along*edge);
    vec3 other=side<0. ? vec3(.38,.17,.89) : vec3(.16,.76,.29);
    vec3 reflected=mix(other,vec3(1.),.053+.61*rail);
    return mix(ink,reflected,gain)+.14*rail*along*zone;
}
