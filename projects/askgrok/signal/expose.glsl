uniform sampler2D negative;
uniform float gain;
void main(){
    vec3 n=textureLod(negative,st,.0).rgb;
    // The title passes are already display-referred. Integrate with a soft toe
    // so small highlights do not disappear into their paths.
    fragColor=vec4(n*(.34+.66*n)*gain,gain);
}
