// Same signed caps and relief centres on both sides of the receiving plane.
// z = linear extrusion from an acoustic combination of body, transient, peak.
uniform sampler2D uWave;
uniform vec4 uMotion;  // head fraction, pressure, lift, spread
uniform vec4 uPrint;   // centre of bars, top amplitude, ink width, shoulder
uniform vec4 uPulse;   // secondary pulse centre, amplitude, width, mean bias
uniform float uTouch;
struct Column{
    float center;
    float distance;
    float detail;
    float prominence;
    float depth;
    float rad;
    vec2 h;
    float energy;
};
Column columnAt(int i){
    int n=textureSize(uWave,0).x;
    float width=1600./float(n);
    float center=160.+width*(float(i)+.5);
    float head=160.+1600.*uMotion.x;
    vec4 sound=texelFetch(uWave,ivec2(i,0),0);
    float distance=center-head;
    float pressure=uMotion.y;
    float prominence=exp2(-pow(abs(distance/uMotion.w),2.));
    float sweep=exp2(-pow(abs((center-uPulse.x)/uPulse.z),2.));
    float rise=pressure*(.09+.91*prominence)+uPulse.y*sweep;
    float z=(.18+.41*sound.z+.22*sound.w+.19*sound.r);
    float depth=max(.008,uMotion.z*rise*z+uPulse.w);
    float rad=width*uPrint.z*.5;
    float gain=uPrint.y*(1.+uTouch*uPrint.w*exp2(-pow(abs(distance/91.),2.)));
    vec2 h=gain*sound.rg;
    return Column(center,distance,sound.w,prominence,depth,rad,h,.54*gain*sound.b);
}
