// The same family of reflected studio sources appears on the actual
// metal and in the water just before we reach its surface.
float copperLobe(float v,float width){float k=v/width;return exp(-k*k);}
vec3 polishedCopper(vec3 r,float light,float edge,float band,float wear,float grit){
    float studio=copperLobe(band-.07,.084)*.48+copperLobe(band-.01,.021)*.72+copperLobe(band+.4,.39)*.77;
    studio+=copperLobe(r.y-.15*r.z-.42,.105)*.8+copperLobe(-r.x-.69,.091)*.43;
    float dull=.23+.38*max(.0,light)+.52*studio;
    vec3 surface=vec3(.82,.36,.145)*(dull+wear);
    surface+=vec3(.75,.68,.5)*pow(max(0.,studio),2.);
    surface+=vec3(.63,.35,.119)*edge;
    surface+=vec3(.31,.09,.024)*max(0.,r.z)*(.8+grit*.1);
    return surface;
}
