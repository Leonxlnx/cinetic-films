// A fixed studio with two moving elongated flags. One warm, one skylight.
vec3 environment(vec3 r,float b){
    float u=dot(r,vec3(.797,-.319,.514));
    float v=dot(r,vec3(.344,.939,.01));
    float w=dot(r,vec3(-.72,.10,.694));
    float f=b+.007;
    float a=lobe(u,-.50+.32*lamp,.113,f+.024)*smoothstep(-.86,-.18,v);
    float c=lobe(w,-.075-.12*lamp,.055,f*.44)*smoothstep(-.47,.05,v);
    float k=lobe(v,.69,.198,.04+f)*smoothstep(-.8,-.4,r.x);
    float m=lobe(v,-.72,.083,f)*smoothstep(-.91,-.45,r.z);
    float pre=lobe(v,-.14+.15*lamp,.054,f+.022)*smoothstep(.20,.87,r.x);
    float edge=lobe(u,-.30+.28*lamp,.016,f*.31)*smoothstep(-.82,.33,v);
    float card=lobe(w,.67,.092,.028+f)*smoothstep(-1.,-.37,v);
    return vec3(.022,.031,.051)+
           vec3(.37,.45,.58)*(.50+.49*r.y)*(.74+.26*r.z)+
           vec3(.46,.51,.59)*smoothstep(.40,.97,r.z)*.44+
           vec3(1.,.992,.978)*(a*.98+c*.96+k*.87+pre*.67+edge*.72)+
           vec3(.77,.85,1.)*m*.89+vec3(.99,.88,.79)*card*.62;
}
