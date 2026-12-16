uniform sampler2D title;
float letter(vec2 p){
    vec2 tex=vec2(textureSize(title,0));
    vec2 uv=p/tex*1.615+.5;
    float d=textureLod(title,uv,0).r/1.615;
    return d;
}

