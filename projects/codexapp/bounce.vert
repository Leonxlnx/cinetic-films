vec3 nT=normalize(normal);
    vec3 ray=normalize(vec3(sun()*.72,-1.));
    nT*=dot(nT,ray)<.0?1.:-1.;
    vec3 through=refract(ray,nT,.742);
    float path=max(.0,(where.z+.598)/max(.21,-through.z));
    vec2 wall=where.xy+path*through.xy;
    gl_Position=vec4(wall*.395,.0,1.);
